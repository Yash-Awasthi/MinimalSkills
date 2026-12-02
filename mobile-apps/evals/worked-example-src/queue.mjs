// Offline write queue: persist first, replay in order, remove only on ack, stable idempotency key per operation.
import crypto from "node:crypto";
import fs from "node:fs";

export class OfflineQueue {
  constructor(file) { this.file = file; this.state = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : { ops: [], dead: [] }; }
  _save() { const tmp = this.file + ".tmp"; fs.writeFileSync(tmp, JSON.stringify(this.state)); fs.renameSync(tmp, this.file); }   // atomic replace
  enqueue(type, payload) {
    const op = { id: crypto.randomUUID(), key: crypto.randomUUID(), type, payload, tries: 0 };   // the key is created once and persisted with the op
    this.state.ops.push(op); this._save(); return op.id;                                         // on disk BEFORE any network call
  }
  get pending() { return this.state.ops.length; }
  get dead() { return this.state.dead; }
  async flush(send, { auth } = {}) {
    let refreshed = false;
    while (this.state.ops.length) {
      const op = this.state.ops[0];
      let res = await send(op);
      if (res.status === 401 && auth && !refreshed) { await auth.refresh(); refreshed = true; res = await send(op); }   // refresh once
      if (res.status === 401) return { paused: "auth" };                                      // ask the user to sign in; never loop
      if (res.status >= 200 && res.status < 300) { this.state.ops.shift(); this._save(); continue; }   // remove ONLY on ack
      if (res.status === 0 || res.status === 429 || res.status >= 500) { op.tries++; this._save(); return { paused: "retry" }; }   // keep order: stop at the head
      this.state.dead.push({ ...op, reason: res.status }); this.state.ops.shift(); this._save();   // terminal: dead-letter, keep going
    }
    return { paused: null };
  }
}

// --- the tempting versions, kept only so the tests can show how they fail ---------------------------------------
export class FreshKeyQueue extends OfflineQueue {          // new idempotency key on every attempt
  async flush(send) {
    while (this.state.ops.length) {
      const res = await send({ ...this.state.ops[0], key: crypto.randomUUID() });
      if (res.status >= 200 && res.status < 300) { this.state.ops.shift(); this._save(); continue; }
      return { paused: "retry" };
    }
    return { paused: null };
  }
}
export class RemoveFirstQueue extends OfflineQueue {       // "avoid double sends" by deleting before sending
  async flush(send) {
    while (this.state.ops.length) { const op = this.state.ops.shift(); this._save(); await send(op); }
    return { paused: null };
  }
}
export class SkipAheadQueue extends OfflineQueue {         // on failure, move on and drop the op
  async flush(send) {
    while (this.state.ops.length) { const op = this.state.ops.shift(); this._save(); await send(op); }
    return { paused: null };
  }
}
