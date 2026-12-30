"""The candidate API must keep observation, proof and decision distinct."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from certhead import joint as j

ROOT = Path(__file__).resolve().parent


class TestInterface(unittest.TestCase):
    def test_historical_comparison(self):
        request, terms, record, receipt = (j.load(ROOT/("prior-"+k+".json"))
            for k in ("request", "terms", "record", "receipt"))
        self.assertEqual(j.verify_prior(request,terms,record),receipt)
        with self.assertRaises(ValueError):
            j.verify_prior(request,dict(terms,max_factor="4"),record)
        record["inventory"]["modules"] = 13
        with self.assertRaises(ValueError):
            j.verify_prior(request,terms,record)

    def test_compatibility(self):
        c = j.example("census")
        for mode in ("joint", "separate", "marginal"):
            self.assertEqual(j.from_census(c,mode),j.example(mode))
        for form in ("paired", "signal", "sample"):
            with self.assertRaises(ValueError):
                j.from_census(dict(c,data=dict(c["data"],form=form)),"joint")
        with self.assertRaises(ValueError):
            j.from_census(dict(c,data=dict(c["data"],public=False)),"joint")

    def test_fitted_scores(self):
        c = j.aggregate.demo()
        c["data"]["decoder"] = {"fit":[[88,4],[0,12]]}
        self.assertEqual(j.from_census(c,"joint")["ticks"],[0,1])
        c["data"]["decoder"] = {"fit":[[4,4],[4,4]]}
        with self.assertRaises(ValueError):
            j.from_census(c,"joint")

    def test_joint_status(self):
        for label, terms, result in [("tighter","terms","supported"),
                ("tighter","supplier","excluded"), ("separate","terms","unresolved")]:
            a,b = map(j.example,(label,terms))
            proof = j.issue(a,b)
            receipt = j.verify(a,b,proof)
            self.assertEqual(receipt["status"],result)
            self.assertTrue(receipt["verified"])
            self.assertFalse(receipt["operating_permission"])
            self.assertEqual(receipt["robust_supported"],result=="supported")

    def test_cli_exit_status(self):
        def run(case,terms,code):
            proc=subprocess.run([sys.executable,"-IB","-m","certhead","joint","issue",
                ROOT/"examples"/(case+".json"),ROOT/"examples"/(terms+".json"),"--require-supported"],
                capture_output=True)
            self.assertEqual(proc.returncode,code,proc.stderr)
            return json.loads(proc.stdout)["status"]
        self.assertEqual(run("tighter","terms",0),"supported")
        self.assertEqual(run("tighter","supplier",3),"excluded")
        self.assertEqual(run("separate","terms",3),"unresolved")

    def test_separate_environment(self):
        from certhead.joint import research
        with self.assertRaises(ValueError):
            research.census(sys.executable,"access")

if __name__=="__main__":
    unittest.main()
