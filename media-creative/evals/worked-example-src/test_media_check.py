import json, struct, subprocess, sys, unittest
from media_check import check, moov_before_mdat, top_level_boxes

def box(typ, payload=b""): return struct.pack(">I4s", 8 + len(payload), typ) + payload
SPEC = json.load(open("spec.json"))
def failures(f): return {name for name, ok, _, _ in check(f, SPEC) if not ok}

class Boxes(unittest.TestCase):                                   # synthetic bytes: the layouts a real encoder may or may not produce
    def test_moov_first_is_detected(self): self.assertTrue(moov_before_mdat(box(b"ftyp", b"isom") + box(b"moov", b"x" * 20) + box(b"mdat", b"y" * 50)))
    def test_moov_last_is_detected(self):  self.assertFalse(moov_before_mdat(box(b"ftyp", b"isom") + box(b"mdat", b"y" * 50) + box(b"moov", b"x" * 20)))
    def test_missing_moov_is_a_failure(self): self.assertFalse(moov_before_mdat(box(b"ftyp") + box(b"mdat", b"y")))
    def test_64bit_box_size(self):
        big = struct.pack(">I4sQ", 1, b"mdat", 16 + 10) + b"z" * 10
        self.assertEqual(top_level_boxes(box(b"ftyp") + big + box(b"moov")), ["ftyp", "mdat", "moov"])

class Files(unittest.TestCase):
    def test_good_file_passes_every_check(self): self.assertEqual(failures("good.mp4"), set())
    def test_bad_file_fails_exactly_the_planted_defects(self):
        self.assertEqual(failures("bad.mp4"), {"pixel format", "color tags", "frame rate", "constant frame rate", "integrated loudness", "true peak"})
    def test_exit_status(self):
        code = lambda f: subprocess.run([sys.executable, "media_check.py", f, "spec.json"], capture_output=True).returncode
        self.assertEqual((code("good.mp4"), code("bad.mp4")), (0, 1))
unittest.main(verbosity=1)
