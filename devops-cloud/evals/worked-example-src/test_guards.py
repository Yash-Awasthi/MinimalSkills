import json, subprocess, sys, unittest
from plan_guard import classify, review
from manifest_check import check
import yaml

class Plan(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(classify(["delete", "create"]), "replace")
        self.assertEqual(classify(["create", "delete"]), "replace")        # create_before_destroy ordering
        self.assertEqual(classify(["no-op"]), "none")
    def test_db_replace_blocks(self):
        plan = json.load(open("plan_db_replace.json")); _, blocks, _ = review(plan)
        self.assertEqual(len(blocks), 1); self.assertIn("aws_db_instance.main", blocks[0])
    def test_benign_is_clean(self):
        _, b, w = review(json.load(open("plan_benign.json"))); self.assertEqual((b, w), ([], []))
    def test_exit_codes(self):
        code = lambda f: subprocess.run([sys.executable, "plan_guard.py", f], capture_output=True).returncode
        self.assertEqual([code("plan_benign.json"), code("plan_risky_iam_sg.json"), code("plan_db_replace.json")], [0, 1, 2])

class Manifest(unittest.TestCase):
    def test_good_manifest_only_has_the_pdb_reminder(self):
        f = check(yaml.safe_load(open("deploy_good.yaml"))); self.assertEqual(len(f), 1); self.assertIn("PodDisruptionBudget", f[0])
    def test_sloppy_manifest_is_flagged(self):
        f = " | ".join(check(yaml.safe_load(open("deploy_sloppy.yaml"))))
        for needle in ["unpinned", "no memory request", "no cpu request", "runAsNonRoot", "readOnlyRootFilesystem", "share a path", "initialDelaySeconds"]:
            self.assertIn(needle, f)

unittest.main(verbosity=1)
