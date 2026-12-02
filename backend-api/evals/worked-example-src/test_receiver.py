import json, os, tempfile, threading, time, unittest
from receiver import apply_event, apply_event_naive, connect, parse_header, sign, verify

SECRET, OLD = "whsec_new", "whsec_old"
RAW = b'{"id": "evt_1", "account": "acct_9", "amount_cents": 5000}'
NOW = 1_800_000_000

def header(secret=SECRET, t=NOW, raw=RAW, extra=()):
    return ",".join([f"t={t}", f"v1={sign(secret, t, raw)}", *extra])

class Verify(unittest.TestCase):
    def test_valid_signature_is_accepted(self):
        self.assertTrue(verify([SECRET], header(), RAW, now=NOW))
    def test_tampered_body_is_rejected(self):
        self.assertFalse(verify([SECRET], header(), RAW.replace(b"5000", b"9999"), now=NOW))
    def test_reserialized_json_is_rejected(self):          # parsed-then-dumped bytes are not the bytes that were signed
        reserialized = json.dumps(json.loads(RAW)).encode().replace(b" ", b"")
        self.assertNotEqual(reserialized, RAW)
        self.assertFalse(verify([SECRET], header(), reserialized, now=NOW))
    def test_stale_timestamp_is_rejected(self):
        self.assertFalse(verify([SECRET], header(t=NOW - 301), RAW, now=NOW))
    def test_far_future_timestamp_is_rejected(self):
        self.assertFalse(verify([SECRET], header(t=NOW + 301), RAW, now=NOW))
    def test_rotation_accepts_either_secret_and_any_v1(self):
        h = header(secret=OLD, extra=(f"v1={'0'*64}",))
        self.assertTrue(verify([SECRET, OLD], h, RAW, now=NOW))
        self.assertFalse(verify([SECRET], h, RAW, now=NOW))
    def test_wrong_length_signature_is_rejected_without_raising(self):
        self.assertFalse(verify([SECRET], f"t={NOW},v1=abc", RAW, now=NOW))
    def test_garbage_headers_are_rejected(self):
        for h in ["", "t=abc,v1=00", "v1=00", f"t={NOW}", None]:
            self.assertFalse(verify([SECRET], h, RAW, now=NOW), h)

def run_threads(fn, n=12):
    path = tempfile.mkstemp(suffix=".db")[1]
    c = connect(path); c.execute("INSERT OR REPLACE INTO accounts VALUES ('acct_9', 0)"); c.commit(); c.close()
    results, barrier = [], threading.Barrier(n)
    def worker():
        conn = connect(path); barrier.wait(); results.append(fn(conn, RAW)); conn.close()
    ts = [threading.Thread(target=worker) for _ in range(n)]
    [t.start() for t in ts]; [t.join() for t in ts]
    c = connect(path); bal = c.execute("SELECT balance FROM accounts").fetchone()[0]; c.close(); os.remove(path)
    return bal, results

class Dedupe(unittest.TestCase):
    def test_sequential_duplicate_has_one_effect(self):
        path = tempfile.mkstemp(suffix=".db")[1]; c = connect(path)
        c.execute("INSERT OR REPLACE INTO accounts VALUES ('acct_9', 0)"); c.commit()
        self.assertEqual([apply_event(c, RAW), apply_event(c, RAW), apply_event(c, RAW)], ["applied", "duplicate", "duplicate"])
        self.assertEqual(c.execute("SELECT balance FROM accounts").fetchone()[0], 5000)
    def test_concurrent_duplicates_have_one_effect(self):
        bal, results = run_threads(apply_event)
        self.assertEqual(bal, 5000); self.assertEqual(results.count("applied"), 1)
    def test_counterfactual_check_then_act_double_applies_under_concurrency(self):
        bal, results = run_threads(apply_event_naive)
        print(f"\n    naive handler: balance={bal} (expected 5000), applied {results.count('applied')} of {len(results)} deliveries")
        self.assertGreater(bal, 5000)       # documents the failure we are guarding against

if __name__ == "__main__":
    unittest.main(verbosity=2)
