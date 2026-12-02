import unittest
from clients import BudgetExceeded, Client, Terminal, http, naive_create
from fake_api import make_server

ORDERS = [{"customer": f"c{i}", "item": "widget"} for i in range(5)]
fast = lambda s: None                              # tests do not really sleep; the requested delays are recorded instead

class Behavior(unittest.TestCase):
    def setUp(self): self.srv, self.st = make_server(); self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"
    def tearDown(self): self.srv.shutdown()
    def test_naive_client_creates_duplicate_orders_and_spends_double(self):
        for o in ORDERS: naive_create(self.base, o)
        print(f"\n    naive : 5 logical orders -> {len(self.st.orders)} records, {self.st.requests} requests, {self.st.units} units")
        self.assertEqual(len(self.st.orders), 10)
    def test_disciplined_client_creates_each_order_once(self):
        c = Client(self.base, max_units=50, sleep=fast)
        for o in ORDERS: c.create_order(o)
        print(f"    robust: 5 logical orders -> {len(self.st.orders)} records, {self.st.requests} requests, {self.st.units} units, retries slept {c.sleeps}")
        self.assertEqual((len(self.st.orders), self.st.units), (5, 5))
    def test_retry_after_is_honored(self):
        c = Client(self.base, max_units=50, sleep=fast)
        for _ in range(8): c.call("GET", "/v1/usage", idempotent=True)
        waits = [s for s in c.sleeps if s >= 2]
        print(f"    429s  : 8 successful GETs, delays requested {c.sleeps}")
        self.assertEqual(len(waits), 2)                       # GET 4 and GET 8 were rate limited
    def test_budget_ceiling_stops_the_run_and_reports(self):
        c = Client(self.base, max_units=6, sleep=fast); done = 0
        try:
            for i in range(20): c.create_order({"customer": f"z{i}", "item": "w"}); done += 1
        except BudgetExceeded as e: reason = str(e)
        print(f"    budget: ceiling 6 -> {done} orders completed, units spent {c.units_spent}, stopped: {reason}")
        self.assertLessEqual(self.st.units, 6)
    def test_client_errors_are_not_retried(self):
        c = Client(self.base, max_units=50, sleep=fast)
        before = self.st.requests
        with self.assertRaises(Terminal): c.call("POST", "/v1/orders", {"customer": "only"}, key="k1")
        self.assertEqual(self.st.requests - before, 1)
    def test_non_idempotent_call_without_key_is_not_blindly_retried(self):
        c = Client(self.base, max_units=50, sleep=fast)
        with self.assertRaises(Terminal): c.call("POST", "/v1/orders", {"customer": "x", "item": "y"})    # first attempt loses its response: 500
        self.assertEqual(len(self.st.orders), 1)                                                         # one record, no duplicate
    def test_same_key_with_a_different_body_is_rejected(self):
        c = Client(self.base, max_units=50, sleep=fast); c.call("POST", "/v1/orders", {"customer": "a", "item": "b"}, key="K")
        with self.assertRaises(Terminal): c.call("POST", "/v1/orders", {"customer": "a", "item": "DIFFERENT"}, key="K")
    def test_timeout_on_a_safe_call_is_retried_and_then_gives_up(self):
        c = Client(self.base, max_units=50, sleep=fast, deadline_s=30, timeout=0.2)
        with self.assertRaises(Terminal): c.call("GET", "/v1/slow", idempotent=True)
        self.assertEqual(len(c.sleeps), 3)          # waits between the 4 attempts, none after the last
    def test_dry_run_makes_no_requests(self):
        c = Client(self.base, max_units=50, dry_run=True)
        self.assertEqual(c.call("POST", "/v1/orders", ORDERS[0]), {"dry_run": True, "estimated_units": 1})
        self.assertEqual(self.st.requests, 0)

unittest.main(verbosity=1)
