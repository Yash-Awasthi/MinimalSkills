# worked example: an offline write queue that survives the app being killed (real run)

Load when you build offline support, a sync layer or any "save now, send later" path in a mobile app. The queue below is plain JavaScript (the same logic ports to React Native storage, SQLite or a native queue) and was run with Node 22's built-in test runner against an in-memory fake backend with injectable faults. Honest limits: this tests the queue's algorithm; it does not run on a device, does not exercise real storage corruption, backgrounding, OS process kills or real networks. Sources are in `evals/worked-example-src/`.

## the design in six rules

1. Persist the operation **before** any network call.
2. Create the idempotency key **once** at enqueue time and store it with the operation.
3. Replay **in order**; stop at the first retryable failure (head of line), so an update never overtakes the create it depends on.
4. Remove an operation **only when the server acknowledges it**.
5. A terminal error (4xx other than 401) goes to a dead-letter list the UI can show; the queue keeps going.
6. On 401, refresh once; if it still fails, pause for sign-in. Never loop.

```js
async flush(send, { auth } = {}) {
  let refreshed = false;
  while (this.state.ops.length) {
    const op = this.state.ops[0];
    let res = await send(op);
    if (res.status === 401 && auth && !refreshed) { await auth.refresh(); refreshed = true; res = await send(op); }
    if (res.status === 401) return { paused: "auth" };
    if (res.status >= 200 && res.status < 300) { this.state.ops.shift(); this._save(); continue; }   // remove ONLY on ack
    if (res.status === 0 || res.status === 429 || res.status >= 500) { op.tries++; this._save(); return { paused: "retry" }; }
    this.state.dead.push({ ...op, reason: res.status }); this.state.ops.shift(); this._save();       // terminal: dead-letter, continue
  }
  return { paused: null };
}
```

## results

```
ok  an operation is on disk before any network call and survives an app restart
ok  app killed after the server committed but before the ack
      robust:    committed 1, pending 0, requests 2
      fresh-key: committed 2, pending 0, requests 2
ok  delete-before-send loses the write when the process dies mid-send
      remove-first: pending after crash 0 (write lost)  |  robust: pending after crash 1
ok  order is preserved: a failed create blocks its dependent update
      robust:     requests while down 1, final item {"id":"a","name":"A2"}
      skip-ahead: requests while down 2, final item null
ok  a terminal error is dead-lettered and the queue keeps going
      dead 1 (reason 400), pending 0, requests 2
ok  token expiry: refresh once; if refresh does not help, pause after exactly two sends
      refresh did not help: paused 'auth', sends 2, pending 1
6 tests, 6 pass
```

## what each tempting version costs

| tempting version | what happens | measured |
| --- | --- | --- |
| a new idempotency key on every attempt | the server committed the write, the ack was lost, the retry looks new, so the record exists twice | 2 records instead of 1 |
| remove the operation first "to avoid double sends" | the process dies mid-send and the write is gone, silently | pending 0, nothing on the server |
| on failure, drop the operation and continue | the create fails, the dependent update 404s, both are dropped | final item missing |
| retry 401 forever | battery drain and a locked-out account, with the user never asked to sign in | the robust queue stops after exactly 2 sends and reports `paused: auth` |

The crash case is the quiet one. "Killed after the server committed but before the ack" is not exotic on a phone: the OS reclaims the process, the connection drops in a tunnel, the user force-quits. The stable key is what turns the replay into a no-op on the server. It only works if the server honors keys, so the endpoint must be idempotent (backend-api).

## what to test on a device, because this does not

Real process kills (swipe the app away mid-sync), airplane mode toggled mid-request, a token that expires while backgrounded, low-power mode and background execution limits, storage nearly full, a very large queue after days offline, an upgrade from the previous app version with a queue on disk, and conflict resolution when two devices edited the same record. Version the queue file's schema so an old queue loads after an app update.

## not covered

Conflict resolution (this example has none: ops are creates and updates keyed by a client id), merge policies, queue size limits and expiry, encryption of queued personal data, and sync of server-originated changes down to the device.
