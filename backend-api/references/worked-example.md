# worked example: a webhook receiver that survives duplicates (real run)

Load when you build or review an inbound webhook or any "process each event once" handler. Everything below was executed in a sandbox (Python 3.12.3, SQLite); outputs are real. The signing scheme follows Stripe's documented format (`t=<unix>,v1=<hex>`, signed material `{t}.{raw body}`, HMAC-SHA256, 5 minute tolerance). The idempotency lesson is database-agnostic; the lock behavior of your database will differ.

## the requirements, written first

1. Reject anything not signed with a current secret, including a tampered body.
2. Reject replays outside a time window, in both directions.
3. Accept either secret during rotation, and any `v1=` entry in the header.
4. Never crash on a malformed header or a wrong-length signature (a crash is a 500, and a 500 invites retries).
5. Verify the raw bytes, not a re-serialized body.
6. The same event delivered once, three times, or twelve times at the same instant has exactly one effect.

## the verifier

```python
def verify(secrets, header, raw: bytes, now=None, tolerance=300) -> bool:
    now = int(time.time()) if now is None else now
    t, sigs = parse_header(header or "")
    if t is None or not sigs: return False
    if abs(now - t) > tolerance: return False            # stale or too far in the future
    for secret in secrets:
        expected = sign(secret, t, raw).encode()
        for s in sigs:                                   # several v1= while rotating
            if hmac.compare_digest(expected, s.encode()):  # unequal lengths return False, no exception
                return True
    return False
```

Checked behavior: valid accepted; tampered body rejected; body re-serialized from parsed JSON rejected (the bytes differ even though the data is equal); timestamp 301 seconds old rejected; timestamp 301 seconds in the future rejected; a header carrying a wrong v1 plus a right one accepted under rotation and rejected when only the new secret is configured; `v1=abc` (wrong length), an empty header, `None`, a header with no `t` and a non-numeric `t` all rejected without an exception.

## the handler: decide once, in the database

```python
def apply_event(conn, raw):
    ev = json.loads(raw)
    with conn:                                    # one transaction
        cur = conn.execute("INSERT OR IGNORE INTO processed(event_id) VALUES (?)", (ev["id"],))
        if cur.rowcount == 0:
            return "duplicate"                    # someone else already won
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (ev["amount_cents"], ev["account"]))
    return "applied"
```

`event_id` is the table's primary key, so the database picks exactly one winner whatever the interleaving. The record that the event was handled and the effect of handling it commit together or not at all.

## the tempting version, and why tests do not catch it

```python
def apply_event_naive(conn, raw):
    ev = json.loads(raw)
    if conn.execute("SELECT 1 FROM processed_naive WHERE event_id = ?", (ev["id"],)).fetchone():
        return "duplicate"
    time.sleep(0.01)                  # widens the window between the check and the write
    with conn:
        conn.execute("INSERT INTO processed_naive(event_id) VALUES (?)", (ev["id"],))   # no unique constraint
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", ...)
    return "applied"
```

Delivered sequentially three times:

```
['applied', 'duplicate', 'duplicate']  balance = 5000       # correct: every sequential test passes
```

Delivered by 12 threads at the same moment (each with its own connection):

```
naive handler: balance=60000 (expected 5000), applied 12 of 12 deliveries
```

Twelve times the money, no error, no log line. The `time.sleep` only makes the window easy to hit in a test; real traffic hits the same window when a provider retries while the first attempt is still running. The safe handler under the same 12 simultaneous deliveries: `balance == 5000`, one `applied`, eleven `duplicate`.

## results

```
Ran 11 tests in 0.379s    OK
15 full runs of the suite: 0 failures
```

The concurrency tests are not flaky: the safe handler is correct by construction, and the counterfactual asserts that the naive version double-applies (it did on all 15 runs).

## what to take from it

| lesson | evidence |
| --- | --- |
| a sequential test passes the racy handler | `['applied', 'duplicate', 'duplicate'] balance = 5000` |
| the race is not rare under concurrent delivery | 12 of 12 applied, balance 12x |
| a unique key in the same transaction as the effect removes the race | 1 applied, 11 duplicate, balance 5000 |
| verify raw bytes, never re-serialized JSON | re-serialized body rejected |
| bad input must not throw | wrong-length and garbage headers return False |
| secret rotation needs a list of secrets and tolerates several `v1=` | rotation test |

## what this example does not cover

Real databases differ in isolation level and locking, so run the concurrency test against the database you ship (a `PRIMARY KEY` or `UNIQUE` insert under concurrency behaves the same way in Postgres and MySQL, but verify). Slow handlers should acknowledge quickly and process from a queue (reliability.md). Reconciliation against the provider's ledger is still needed, because webhooks can be lost.
