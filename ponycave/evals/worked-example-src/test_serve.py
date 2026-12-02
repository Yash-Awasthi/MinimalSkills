import tempfile, unittest
from pathlib import Path
from serve_file import read_safe, read_unsafe

class T(unittest.TestCase):
    def setUp(self):
        root = Path(tempfile.mkdtemp()); (root / "public").mkdir()
        (root / "public" / "a.txt").write_text("ok"); (root / "secret.txt").write_text("TOP SECRET")
        self.base = root / "public"
    def test_legit_read_works_in_both(self):
        self.assertEqual(read_unsafe(self.base, "a.txt"), "ok"); self.assertEqual(read_safe(self.base, "a.txt"), "ok")
    def test_unsafe_version_leaks_a_file_outside_the_base(self):
        self.assertEqual(read_unsafe(self.base, "../secret.txt"), "TOP SECRET")
    def test_safe_version_blocks_traversal(self):
        with self.assertRaises(PermissionError): read_safe(self.base, "../secret.txt")
    def test_safe_version_blocks_absolute_path_escape(self):
        with self.assertRaises(PermissionError): read_safe(self.base, str(self.base.parent / "secret.txt"))
unittest.main(verbosity=2)
