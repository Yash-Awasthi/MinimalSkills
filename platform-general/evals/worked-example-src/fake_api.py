"""A deterministic fake paid API. Faults are counter-based, so every run is identical.
- POST /v1/orders : commits the order, then the FIRST attempt for each order loses its response (HTTP 500).
                    Honors Idempotency-Key (same key + same body -> stored response; same key + different body -> 422).
- GET  /v1/usage  : every 4th GET overall answers 429 with Retry-After: 2.
- GET  /v1/slow   : sleeps 0.6 s.
Billing assumption (labelled): every request that is processed costs 1 unit, including ones whose response is lost; 429s cost 0."""
import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class State:
    def __init__(self):
        self.lock = threading.Lock(); self.orders = []; self.keys = {}; self.first_attempt_done = set()
        self.requests = 0; self.units = 0; self.gets = 0

def make_server():
    st = State()
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def send(self, code, body=None, headers=()):
            data = json.dumps(body or {}).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(data)))
            for k, v in headers: self.send_header(k, v)
            try: self.end_headers(); self.wfile.write(data)
            except BrokenPipeError: pass                                   # the client gave up (timeout); nothing to deliver
        def do_GET(self):
            with st.lock:
                st.requests += 1
                if self.path == "/v1/usage":
                    st.gets += 1
                    if st.gets % 4 == 0: return self.send(429, {"error": "rate_limited"}, [("Retry-After", "2")])
                    st.units += 1; return self.send(200, {"units": st.units})
            if self.path == "/v1/slow": time.sleep(0.6); return self.send(200, {})
            self.send(404)
        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0))); body = json.loads(raw or b"{}")
            key = self.headers.get("Idempotency-Key")
            with st.lock:
                st.requests += 1
                if "customer" not in body or "item" not in body: return self.send(400, {"error": "invalid_body"})
                if key and key in st.keys:
                    stored_raw, stored = st.keys[key]
                    return self.send(422, {"error": "key_reused_with_different_body"}) if stored_raw != raw else self.send(200, stored)
                st.units += 1
                order = {"id": f"ord_{len(st.orders) + 1}", **body}; st.orders.append(order)       # committed
                if key: st.keys[key] = (raw, order)
                ident = (body["customer"], body["item"])
                if ident not in st.first_attempt_done:                                            # the response is lost once per order
                    st.first_attempt_done.add(ident); return self.send(500, {"error": "gateway_timeout"})
                return self.send(200, order)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, st
