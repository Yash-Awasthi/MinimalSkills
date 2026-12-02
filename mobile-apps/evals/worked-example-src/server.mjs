// In-memory fake backend with idempotency keys and injectable faults.
export function makeServer() {
  const s = { items: {}, keys: new Map(), committed: 0, requests: 0, dropAckOnce: false, down: false, tokenExpired: false };
  s.send = async (op) => {
    s.requests++;
    if (s.tokenExpired) return { status: 401 };
    if (s.down) return { status: 503 };
    if (s.keys.has(op.key)) return s.keys.get(op.key);                       // replay: answered from the stored response, no second effect
    let res;
    if (op.type === "create") {
      if (!op.payload.name) return { status: 400 };                          // terminal: invalid
      s.items[op.payload.id] = { id: op.payload.id, name: op.payload.name }; s.committed++; res = { status: 201 };
    } else if (op.type === "update") {
      if (!s.items[op.payload.id]) return { status: 404 };                   // update-before-create fails
      s.items[op.payload.id].name = op.payload.name; s.committed++; res = { status: 200 };
    } else return { status: 400 };
    s.keys.set(op.key, res);
    if (s.dropAckOnce) { s.dropAckOnce = false; return { status: 0 }; }     // committed, but the response never reaches the client
    return res;
  };
  return s;
}
