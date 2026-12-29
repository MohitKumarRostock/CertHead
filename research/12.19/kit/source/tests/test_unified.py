"""Regression and negative controls for the installed assessment interface."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import certhead_unified as u
from certhead_unified.__main__ import main


class InterfaceTests(unittest.TestCase):
    def test_heads(self):
        for k,r,s in zip(("head_low","head","head_high"),("81/400","361/2000","199/1200"),(False,True,False)):
            x = u.example(k)["data"]
            y = u.assess(x)
            self.assertEqual(y["result"]["assessment_risk"],r)
            self.assertIs(y["result"]["joint_support"],s)
            self.assertIs(u.verify(x,y)["operating_permission"],False)

    def test_counts(self):
        x = u.example("tie")["data"]
        y = u.assess(x)
        self.assertEqual(y["decision"]["status"],"some_original_optima")
        self.assertEqual(y["result"]["verification"]["first_failure"],[7,8,8])
        for law in y["result"]["laws"].values():
            self.assertEqual(law["directed_checks"],960)
            self.assertEqual(len(law["table"]),32)

    def test_public_pairs(self):
        x = u.example("tie")["data"]
        rows = [[s,0,p,q] for s,row in enumerate(x["counts"])
                for count,(p,q) in zip(row,[(0,0),(1,1),(1,0),(0,1),(1,2)]) for _ in range(count)]
        z = dict(format="certhead.paired.public/1",public_artificial=True,name="tie",
                 responses=3,allowance=7,rows=rows)
        self.assertEqual(u.assess(z)["result"]["input"],x)
        z["public_artificial"]=1
        self.assertRaises(ValueError,u.assess,z)

    def test_joint(self):
        x = u.example("joint")
        for lim,status in [("4","transcript_limit_failed"),("79/19","transcript_limit_failed"),
                           ("25/6","unresolved"),("21/5","requirements_met"),("6","requirements_met")]:
            x["data"]["ratio_limit"]=lim
            y = u.assess(x)
            self.assertEqual(y["decision"]["status"],status)
            self.assertFalse(y["operating_permission"])
            a,b = y["result"]["rules"]
            self.assertEqual([a["ratio"],b["ratio"],b["no_call_error"]],["33616/5941","21/5","12483/62500"])
            self.assertEqual(y["result"]["transcript"]["rule"],"instruction_optimum" if lim=="6" else "linear")

    def test_rehash(self):
        x = u.example("tie")
        for part in ("permission","scope","table","authority","proof"):
            y = u.assess(x)
            if part=="permission":
                y["operating_permission"]=True
            elif part=="scope":
                y["scope"]["privacy"]="All outputs"
            elif part=="authority":
                y["external_replication"]=True
            elif part=="proof":
                y["result"]["verification"]["selected"][0]="0"
            else:
                y["result"]["laws"]["best_recorded_rule"]["table"][0][5]="1"
            y.pop("report_sha256")
            y["report_sha256"]=u.m.digest(y)
            self.assertRaises(ValueError,u.verify,x,y)

    def test_replay(self):
        x = u.example("orders")
        y = u.assess(x)
        self.assertEqual(y["decision"]["status"],"family_excluded")
        self.assertRaises(ValueError,u.verify,u.example("orders_swap"),y)
        self.assertRaises(ValueError,u.assess,x,cache=".")
        x["data"]["source"]="local_inference"
        self.assertRaises(ValueError,u.assess,x)

    def test_bad_input(self):
        bad = u.example("tie")
        bad["data"]["counts"][0][0]=True
        for x in (bad,dict(u.example("head"),untrusted=True),{},None,False,
                  dict(u.example("joint"),data=dict(ratio_limit="8/2",study="composition"))):
            self.assertRaises(ValueError,u.assess,x)

    def test_io(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"request"
            for v in ['{"x":0,"x":1}','[1e400]','NaN',' '*2097153]:
                p.write_text(v)
                self.assertRaises(ValueError,u.load,p)
            self.assertRaises(FileExistsError,u.save,p,{})

    def test_command_failure(self):
        for args in (["demo","head","--inference"],["demo","orders","--inference"]):
            with patch.object(sys,"argv",["certhead-unified"]+args),contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(),2)


if __name__=="__main__":
    unittest.main()
