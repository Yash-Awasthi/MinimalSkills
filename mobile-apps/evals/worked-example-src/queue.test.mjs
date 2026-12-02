import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { FreshKeyQueue, OfflineQueue, RemoveFirstQueue, SkipAheadQueue } from "./queue.mjs";
import { makeServer } from "./server.mjs";

const tmp = () => path.join(fs.mkdtempSync(path.join(os.tmpdir(), "q-")), "queue.json");
const say = (m) => console.log("    " + m);

test("an operation is on disk before any network call and survives an app restart", () => {
  const f = tmp(); new OfflineQueue(f).enqueue("create", { id: "a", name: "A" });
  assert.equal(new OfflineQueue(f).pending, 1);                       // a brand-new process sees it
});

test("app killed after the server committed but before the ack: stable key gives one record, fresh keys give two", async () => {
  for (const [label, Q] of [["robust", OfflineQueue], ["fresh-key", FreshKeyQueue]]) {
    const f = tmp(), srv = makeServer(); const q = new Q(f); q.enqueue("create", { id: "a", name: "A" });
    srv.dropAckOnce = true; await q.flush(srv.send);                  // committed server-side, ack lost, op stays queued
    const restarted = new Q(f); await restarted.flush(srv.send);      // "app restart", replay
    say(`${label}: committed ${srv.committed}, pending ${restarted.pending}, requests ${srv.requests}`);
    if (Q === OfflineQueue) assert.equal(srv.committed, 1); else assert.equal(srv.committed, 2);
  }
});

test("delete-before-send loses the write when the process dies mid-send; persist-then-remove-on-ack does not", async () => {
  const bad = new RemoveFirstQueue(tmp()); bad.enqueue("create", { id: "a", name: "A" });
  await assert.rejects(bad.flush(async () => { throw new Error("process killed"); }));
  const good = new OfflineQueue(tmp()); good.enqueue("create", { id: "a", name: "A" });
  await assert.rejects(good.flush(async () => { throw new Error("process killed"); }));
  say(`remove-first: pending after crash ${bad.pending} (write lost)  |  robust: pending after crash ${good.pending}`);
  assert.equal(bad.pending, 0); assert.equal(good.pending, 1);
});

test("order is preserved: a failed create blocks its dependent update (head-of-line), skip-ahead loses both", async () => {
  for (const [label, Q] of [["robust", OfflineQueue], ["skip-ahead", SkipAheadQueue]]) {
    const f = tmp(), srv = makeServer(); const q = new Q(f);
    q.enqueue("create", { id: "a", name: "A" }); q.enqueue("update", { id: "a", name: "A2" });
    srv.down = true; await q.flush(srv.send);
    const requestsWhileDown = srv.requests; srv.down = false;
    await new Q(f).flush(srv.send);
    say(`${label}: requests while down ${requestsWhileDown}, final item ${JSON.stringify(srv.items.a ?? null)}`);
    if (Q === OfflineQueue) { assert.equal(requestsWhileDown, 1); assert.deepEqual(srv.items.a, { id: "a", name: "A2" }); }
    else assert.equal(srv.items.a, undefined);
  }
});

test("a terminal error is dead-lettered and the queue keeps going, with no retry loop", async () => {
  const srv = makeServer(), q = new OfflineQueue(tmp());
  q.enqueue("create", { id: "bad", name: "" }); q.enqueue("create", { id: "ok", name: "OK" });
  const r = await q.flush(srv.send);
  say(`dead ${q.dead.length} (reason ${q.dead[0].reason}), pending ${q.pending}, requests ${srv.requests}`);
  assert.deepEqual([r.paused, q.dead.length, q.pending, srv.requests], [null, 1, 0, 2]);
});

test("token expiry: refresh once and succeed; if refresh does not help, pause for sign-in after exactly two sends", async () => {
  const srv = makeServer(), q = new OfflineQueue(tmp()); q.enqueue("create", { id: "a", name: "A" });
  srv.tokenExpired = true;
  const good = await q.flush(srv.send, { auth: { refresh: async () => { srv.tokenExpired = false; } } });
  assert.equal(good.paused, null); assert.equal(srv.committed, 1);

  const srv2 = makeServer(), q2 = new OfflineQueue(tmp()); q2.enqueue("create", { id: "b", name: "B" }); srv2.tokenExpired = true;
  const bad = await q2.flush(srv2.send, { auth: { refresh: async () => {} } });                 // refresh "succeeds" but the token is still rejected
  say(`refresh did not help: paused '${bad.paused}', sends ${srv2.requests}, pending ${q2.pending}`);
  assert.deepEqual([bad.paused, srv2.requests, q2.pending], ["auth", 2, 1]);
});
