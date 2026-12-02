"""Tests for page_audit.py: a validator must be validated against a known-bad and a known-good page."""
import subprocess, sys, unittest
from page_audit import audit

def run(f): return audit(f, [390, 768, 1024], None)

class AuditTool(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.bad, cls.good = run("bad.html"), run("good.html")
    def has(self, needle): return any(needle in m for m in self.bad)
    def test_good_page_is_clean(self): self.assertEqual(self.good, {})
    def test_flags_overflow_at_phone_width_only_for_the_table(self):
        msgs = [(m, w) for m, w in self.bad.items() if "horizontal overflow" in m]
        self.assertTrue(any(390 in w and "table" in m for m, w in msgs))
    def test_flags_each_defect_category(self):
        for needle in ["console error", "layout shift", "low contrast", "tap target under 24px", "no accessible name: select",
                       "no accessible name: input", "no accessible name: button", "without alt", "without reserved space",
                       "no lang", "no title", "no viewport", "no visible focus indicator"]:
            self.assertTrue(self.has(needle), needle)
    def test_contrast_numbers_match_known_values(self):      # #999 on white = 2.85:1, #aaa on white = 2.32:1
        text = " ".join(self.bad)
        self.assertIn("2.85:1", text); self.assertIn("2.32:1", text)
    def test_exit_status(self):
        code = lambda f: subprocess.run([sys.executable, "page_audit.py", f], capture_output=True).returncode
        self.assertEqual((code("good.html"), code("bad.html")), (0, 1))
unittest.main(verbosity=1)
