"""Local integration tests. Neither verify command emits a prediction or calls a model."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import unittest

from certhead_unified import stable

HERE = Path(__file__).resolve().parent
TIP = "aedb0b7c0546987d2086332ba49f40c1a87089b4a241fa54ec4c504e268368ed"


def read(name):
    return json.loads((HERE/"observed"/name).read_bytes())


def digest(item):
    raw = json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


class StableTask(unittest.TestCase):
    def test_original_history(self):
        public = stable.history()
        self.assertEqual(public["summary"]["counts"], {"ACTIVE":1525,"PENDING":370,"EXPIRED":36})
        self.assertTrue(all(p["passed"] == 9 for p in public["periods"]))
        self.assertEqual(public["replay_privacy_spend"], 0)
        self.assertFalse(public["operating_permission"])
        self.assertEqual(digest(public), "42c4b313a8e7d16fa4a31dd4146a9f84b5def7801aa17c6e617bdbeffc41b10d")

    def test_frozen_experiment(self):
        finding = stable.frozen()
        expected = read("summary.json")
        self.assertEqual(finding["history_id"], TIP)
        self.assertEqual({k: finding[k] for k in expected}, expected)
        self.assertEqual(digest(finding), "fd117d1793df0a8ca4524e2ebbe3514cf848c93d673483c85a237901ffdb0802")
        self.assertEqual([p["passed"] for p in finding["periods"]], [9, 8])
        self.assertEqual([p["action"] for p in finding["periods"]], ["CERTIFY", "SUSPEND"])
        self.assertFalse(finding["operating_permission"])
        self.assertEqual(finding["replay_privacy_spend"], 0)
        for p in finding["periods"]:
            c = p["certificates"]["capacity"]
            self.assertLess(F(1,20), F(c["lower"]))
            self.assertLess(F(c["upper"]), F(9,20))

    def test_direct_sdk_reconstruction(self):
        for row in (HERE/"protocol.sha256").read_text().splitlines():
            h, path = row.split("  ")
            self.assertEqual(hashlib.sha256((HERE/path).read_bytes()).hexdigest(), h)
        raw = subprocess.check_output([sys.executable, "-B", HERE/"sdk_trial.py",
                                       "replay", HERE/"observed/history.json", TIP])
        self.assertEqual(json.loads(raw), read("summary.json"))

    def test_stable_example(self):
        result = stable.assess(stable.example())
        self.assertEqual(result["training_risk"], "71/400")
        self.assertEqual(result["assessment_risk"], "361/2000")
        self.assertEqual(result["privacy_ratio"], 4)
        self.assertTrue(result["joint_support"])
        self.assertFalse(result["central_privacy_claim"])
        self.assertFalse(result["operating_permission"])

    def test_sensitivity(self):
        rows = json.loads(subprocess.check_output([sys.executable,"-B",HERE/"response.py"]))
        self.assertEqual(rows, read("response.json"))
        self.assertEqual(rows["accepted_ratios"], [4])
        for r, row in enumerate(rows["rows"], 1):
            self.assertEqual(row["response_ratio"], r)
            self.assertEqual(row["privacy_ratio"], r)
            if 2 <= r <= 10:
                self.assertEqual(F(row["assessment_risk"]), F(1,16)+F(47+3*r,100*(r+1)))

    def test_boundary_and_joint(self):
        for ratio, correct, incorrect, risk_met, privacy_met in (
            (4,7,1,True,True), (4,6,2,False,True),
            (5,8,0,True,False), (5,6,2,False,False)
        ):
            assessment = [[correct,incorrect],[0,0],[incorrect,correct],[0,0]]
            report = stable.assess(dict(stable.example(), assessment=assessment, ratio=ratio))
            if correct == 7:
                self.assertEqual(report["assessment_risk"], "1/5")
            self.assertIs(report["risk_met"], risk_met)
            self.assertIs(report["privacy_met"], privacy_met)
            self.assertIs(report["joint_support"], risk_met and privacy_met)

    def test_constant(self):
        pure = [[1,0],[0,0],[1,0],[0,0]]
        result = stable.assess(dict(stable.example(), fit=pure, assessment=pure, ratio=64))
        self.assertEqual(result["privacy_ratio"],1)
        self.assertEqual(result["assessment_risk"],"0")
        self.assertTrue(result["joint_support"])

    def test_invalid_evidence(self):
        for invalid in [dict(public_artificial=1), dict(public_artificial=False), dict(ratio=True),
                        dict(ratio=65), dict(ratio=0), dict(ratio=2.0), dict(operating_permission=True),
                        dict(fit=[[0,1]]*2), dict(assessment=[[0,0]]*4),
                        dict(fit=[[300000,1]]*4), dict(assessment=[[False,1]]*4),
                        dict(fit=[[-1,5]]*4), dict(assessment="private.csv")]:
            with self.assertRaises(ValueError):
                stable.assess(dict(stable.example(), **invalid))


if __name__ == "__main__":
    unittest.main()
