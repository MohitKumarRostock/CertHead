"""End-to-end checks of the fixed artificial pipeline from the locked distributions."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def invoke(*args, expected=0):
    cmd = [sys.executable, "-ISB", str(ROOT/"run.py"), "pipeline", *args]
    run = subprocess.run(cmd, capture_output=True, text=True)
    if run.returncode != expected:
        raise AssertionError(run.stderr or run.stdout)
    return json.loads(run.stdout) if not expected else run.stderr


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)/"assessment.json"
        cls.summary = invoke("--out", cls.path)
        cls.report = json.loads(cls.path.read_bytes())

    def test_repeat_and_verify(self):
        self.assertEqual(invoke(), self.summary)
        self.assertEqual(invoke("--verify", self.path), dict(self.summary, verified=True))
        self.assertEqual(self.summary["mode"], "score_replay")
        self.assertIs(self.report["operating_permission"], False)
        self.assertIs(self.report["language"]["report"]["result"]["language"]["reran_models"], False)
        before = self.path.read_bytes()
        invoke("--out", self.path, expected=2)
        self.assertEqual(self.path.read_bytes(), before)

    def test_split_and_fit(self):
        plan = self.report["design"]
        self.assertEqual(plan["fit_ids"], [f"Q{i:02d}" for i in range(1, 31, 2)])
        self.assertEqual(plan["assessment_ids"], [f"Q{i:02d}" for i in range(2, 31, 2)])
        for name, entry in self.report["variants"].items():
            x = entry["head"]["input"]["data"]
            self.assertEqual(x["fit"], [[1, 2], [2, 3], [2, 3], [0, 2]])
            self.assertEqual(x["assessment"], [[4, 2], [1, 0], [1, 2] if name=="orders" else [2, 1], [3, 2]])
            result = entry["head"]["report"]["result"]
            self.assertEqual(result["decoder"], ["1/2", "3/4"])
            self.assertEqual(result["training_risk"], "137/600")
            self.assertEqual(result["version"], "2.1.0")
            self.assertIs(result["central_privacy_claim"], False)

    def test_exact_mass_and_failures(self):
        expected = {
            "orders": ([[7,2,4,8,6], [13,8,1,17,9]], 6, 5, "-1/5", "33/100"),
            "orders_swap": ([[7,2,4,12,2], [13,8,1,18,8]], 5, 4, "-2/15", "101/300"),
        }
        for name, (counts, wrong, both, margin, mse) in expected.items():
            entry = self.report["variants"][name]
            data = entry["intervention"]["input"]
            self.assertEqual(data["allowance"], 0)
            self.assertEqual(data["counts"], counts)
            self.assertEqual(entry["summary"], dict(
                head_status="requirements_failed", intervention_status="family_excluded",
                primary_wrong=wrong, both_wrong=both, held_out=15, squared_error=mse,
                error_floor=str(Fraction(both, 15)), margin=margin, transcript_ratio=4,
                always_skip=True, joint_support=False))
            self.assertEqual(entry["summary"], self.summary["variants"][name])

    def test_observation(self):
        for item in self.report["variants"].values():
            t = item["transcript"]
            self.assertEqual(t["directed_checks"], 30720)
            self.assertEqual(t["both_masses_zero"], 25600)
            self.assertEqual(t["assigned_by_cell"], [1, 0, 0, 1])
            self.assertEqual(t["mask"], [0, 0])
            witness = t["attainment"]
            self.assertEqual(witness["instruction"], "skip")
            p, q = map(Fraction, witness["joint_probabilities"])
            self.assertEqual(p/q, 4)
            self.assertEqual(p, Fraction(4, 5)**5)

    def test_rehashed_mutation(self):
        obj = json.loads(self.path.read_bytes())
        obj["variants"]["orders"]["transcript"]["directed_checks"] -= 1
        del obj["report_sha256"]
        obj["report_sha256"] = sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        path = self.path.with_name("changed.json")
        path.write_text(json.dumps(obj), encoding="utf8")
        self.assertIn("replay differs", invoke("--verify", path, expected=2))

    def test_cache_required_for_local_mode(self):
        path = self.path.with_name("absent")
        invoke("--cache", path, expected=2)
        self.assertIn("score source", invoke("--cache", path, "--verify", self.path, expected=2))

    def test_digest_mismatch(self):
        with runpy.run_path(str(ROOT/"run.py"))["activate"]():
            from certhead_unified import pipeline as study
            pipeline = vars(study)
            u = pipeline["u"]
            load = u.load

            def changed(path):
                register = load(path)
                if path.name == "orders_swap_scores.json":
                    register["cases"][0]["primary"]["answer"] = -1
                return register

            with patch.object(u, "load", changed):
                with self.assertRaisesRegex(ValueError, "Changed scores"):
                    pipeline["registers"](None)


if __name__ == "__main__":
    unittest.main()
