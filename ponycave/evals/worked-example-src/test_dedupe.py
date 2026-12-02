"""Same six tests against both implementations. Usage: python3 test_dedupe.py [module ...]   (default: verbose_dedupe lazy_dedupe)"""
import importlib, sys, unittest

MODS = [a for a in sys.argv[1:] if not a.startswith("-")] or ["verbose_dedupe", "lazy_dedupe"]
sys.argv = sys.argv[:1]

class Cases:
    def test_order_preserved_first_wins(self):
        self.assertEqual(self.fn(["b@x.io", "a@x.io", "B@X.io"]), ["b@x.io", "a@x.io"])
    def test_case_insensitive(self):
        self.assertEqual(self.fn(["A@x.io", "a@X.IO"]), ["A@x.io"])
    def test_strips_whitespace(self):
        self.assertEqual(self.fn([" a@x.io ", "a@x.io"]), ["a@x.io"])
    def test_skips_empty(self):
        self.assertEqual(self.fn(["", "  ", "a@x.io"]), ["a@x.io"])
    def test_empty_input(self):
        self.assertEqual(self.fn([]), [])
    def test_accepts_generator(self):
        self.assertEqual(self.fn(x for x in ["a@x.io", "A@x.io"]), ["a@x.io"])

for m in MODS:
    fn = importlib.import_module(m).dedupe_emails
    globals()["Test_" + m] = type("Test_" + m, (Cases, unittest.TestCase), {"fn": staticmethod(fn)})

if __name__ == "__main__":
    unittest.main(verbosity=1)
