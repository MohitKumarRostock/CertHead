"""Black-box and replay tests on generated artificial counts only."""
import importlib.metadata as metadata
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from fractions import Fraction as F
from copy import deepcopy
from certhead.joint import aggregate as c


class TestAggregate(unittest.TestCase):
    def test_distribution(self):
        self.assertEqual(metadata.version("certhead-ai"), "2.2.0")
        self.assertFalse(metadata.requires("certhead-ai"))
        p = Path(c.__file__).parents[2]/"optimizer.py"
        self.assertEqual(sha256(p.read_bytes()).hexdigest(),
                         "489c7b92473ccd535d1d2ff1dd246b78b858510d87cafe8a23140513bd70bde0")

    def test_replay(self):
        request = c.demo()
        r = c.assess(request, per_call="1/100")
        receipt = c.verify(request, r, per_call="1/100")
        self.assertTrue(receipt["verified"])
        for flag in ("operating_permission", "external_replication", "field_validation",
                     "release_authorized", "commercial_clearance"):
            for x in (r, r["cost"], r["disclosure"], receipt):
                self.assertIs(x[flag], False)
        with self.assertRaises(ValueError):
            c.verify(request, r)
        for key in ("disclosure", "cost", "decision", "frontier", "projection", "result",
                    "operating_permission", "report_sha256"):
            mutant = deepcopy(r)
            mutant[key] = 0
            with self.assertRaises(ValueError):
                c.verify(request, mutant, per_call="1/100")
        request["data"]["delay"] = "0"
        with self.assertRaises(ValueError):
            c.verify(request, r, per_call="1/100")

    def test_joint_conditions(self):
        request = c.demo()
        r = c.assess(request)
        self.assertEqual(r["decision"]["status"], "supported")
        self.assertEqual(r["cost"]["qualifying"], "all")
        bound = r["cost"]["points"]["high"]["request_limit"]
        at_limit = c.assess(request, per_request=bound)
        self.assertEqual(at_limit["decision"], r["decision"])
        self.assertEqual(at_limit["cost"]["qualifying"], "none")
        self.assertEqual(min(map(F, at_limit["cost"]["points"]["high"]["signed_savings"].values())), 0)
        self.assertEqual(c.assess(request,per_request=str(F(bound)/2))["cost"]["qualifying"], "all")

    def test_decoder(self):
        req = c.demo()
        req["data"]["decoder"] = {"fit":[[88, 4], [0, 12]]}
        decoder = c.assess(req)["result"]["decoder"]
        self.assertEqual(decoder["ticks"], [0, 1])
        self.assertEqual(decoder["objective"], "251/20")
        self.assertEqual(decoder["origin"], "embedded certhead-ai 2.1.0 optimizer")

    def test_forms_and_schedules(self):
        for schedule in ("expected", "blocks"):
            for form in ("census", "sample", "paired", "signal"):
                req = c.demo()
                d = req["data"]
                if form == "sample":
                    d["counts"] = [[n, n, k] for n,k in d["counts"]]
                if form == "paired":
                    d["counts"] = [[n-k, k, 0, 0] for n,k in d["counts"]]
                if form == "signal":
                    d["parameters"] = {}
                    d["counts"] = [[[n-k, 0, 0, 0], [0, 1, k-1, 0]] for n,k in d["counts"]]
                d.update(form=form,schedule=schedule)
                r = c.assess(req)
                f = r["disclosure"]["laws"]
                self.assertEqual(f["instruction_given_reports"]["factor"], "4")
                self.assertEqual(f["all_reports_and_instruction"]["factor"], "4")
                self.assertLessEqual(F(f["instruction_only"]["factor"]), 4)
                self.assertEqual(r["disclosure"]["positions"], 5 if schedule=="expected" else 10)
                self.assertEqual(r["projection"] is None, form in ("paired", "signal"))
                if form == "census":
                    bounds = r["result"]["bounds"]
                if form in ("paired", "sample"):
                    self.assertEqual(r["result"]["bounds"], bounds)

    def test_insufficient_information(self):
        req = c.demo()
        d = req["data"]
        d.update(form="sample", counts=[[n,0,0] for n,k in d["counts"]])
        r = c.assess(req)
        self.assertEqual(r["decision"]["status"], "unresolved")
        self.assertEqual(r["projection"]["status"], "some")

    def test_input_limits(self):
        for change in (dict(public=False),dict(public=1),dict(raw_text=""),dict(source="score_replay"),
                       dict(source="local_inference"),dict(form="register"),dict(delay="0/1"),
                       dict(delay=0.2),dict(counts=[[5,10],[3,1]]), dict(counts=[[5,True],[8,4]]),
                       dict(parameters={"miss":"3/4","common_max":"0"}),dict(schedule="adhoc"),
                       dict(decoder=dict(ticks=[2,1])),dict(decoder=dict(ticks=[0,2],fit=[]))):
            req = c.demo()
            req["data"].update(change)
            with self.assertRaises(ValueError):
                c.assess(req)
        for changes in (dict(kind="service"), dict(format="certhead.unified.request/1")):
            with self.assertRaises(ValueError):
                c.assess(dict(c.demo(),**changes))
        for h in ("-1", "0.01", "01", "1/0", 1, "1"*130):
            with self.assertRaises(ValueError):
                c.assess(c.demo(),per_request=h)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as t:
            def call(*args, ok=True):
                p = subprocess.run([sys.executable,"-IB","-m","certhead","joint","aggregate",*args],
                                   cwd=t,capture_output=True,text=True)
                self.assertEqual(p.returncode,0 if ok else 2, p.stderr)
                return p.stdout
            call("demo","--out","in.json")
            call("demo","--out","in.json",ok=False)
            call("assess","in.json","--out","r.json","--per-call","1/50")
            call("verify","in.json","r.json",ok=False)
            self.assertTrue(json.loads(call("verify","in.json","r.json","--per-call","1/50"))["verified"])
            for invalid in ('{"f":0,"f":1}', '{"f":0.5}', " "*(1048577)):
                (Path(t)/"bad.json").write_text(invalid,encoding="utf-8")
                call("assess","bad.json",ok=False)


if __name__ == "__main__":
    unittest.main()
