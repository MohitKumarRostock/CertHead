"""Check receipt semantics, earlier reports, exact types and refusal to infer authority."""
from copy import deepcopy
import tempfile
from pathlib import Path
import unittest

import certhead_unified as u
from certhead_unified import evidence as e, pipeline


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chain=pipeline.calculate()
        cls.files=e.read_records(e.DATA/"evidence")

    def test_release(self):
        self.assertEqual(u.__version__,"0.1.0rc2")
        receipt=e.compare(self.files,self.chain)
        self.assertEqual(receipt["records_checked"],7)
        self.assertFalse(receipt["ran_models"])
        self.assertTrue(receipt["verified"])
        self.assertFalse(receipt["operating_permission"])

    def test_changed_language_records(self):
        changes=[
            ("receipt/verified",False), ("receipt/verified",1), ("receipt/status","requirements_met"),
            ("receipt/input_sha256",self.chain["language"]["report"]["input_sha256"]),
            ("receipt/mode","score_replay"), ("request/data/study","orders_swap"),
            ("verified-local/verified",False), ("summary/operating_permission",True),
            ("verified-local/mode","score_replay"),
            ("pipeline-local/language/input/data/source","score_replay"),
            ("report/result/language/reran_models",False), ("report/external_replication",True),
            ("pipeline/variants/orders/summary/both_wrong",4),
            ("pipeline-local/variants/orders_swap/summary/both_wrong",5),
            ("receipt/report_sha256","0"*64), ("verified-local/operating_permission",0),
            ("report/result/language/environment/system","other"),
            ("pipeline/variants/orders/transcript/ratio",4.0)]
        for route,value in changes:
            with self.subTest(route=route):
                changed=deepcopy(self.files)
                path=route.split("/")
                parent=changed
                for part in path[:-1]:
                    parent=parent[part]
                parent[path[-1]]=value
                if path[0] in ("report","pipeline","pipeline-local"):
                    e.seal(changed[path[0]])
                self.assertRaises(ValueError,e.compare,changed,self.chain)

    def test_new_and_previous(self):
        x=u.example("head")
        now=u.assess(x)
        old=e.as_release(now,e.OLD)
        self.assertEqual(old["report_sha256"],u.load(e.DATA/"index.json")["examples"]["head"])
        for report in [now,old]:
            r=u.verify(x,report)
            self.assertEqual(u.verify(x,report,receipt=r),r)
            self.assertRaises(ValueError,u.verify,x,report,receipt=dict(r,verified=1))
            self.assertRaises(ValueError,u.verify,x,report,receipt=dict(r,extraneous=True))
        self.assertRaises(ValueError,u.verify,x,old,receipt=u.verify(x,now))
        old["versions"]["certhead-unified"]="0.9.9"
        self.assertRaises(ValueError,u.verify,x,e.seal(old))

    def test_different_versions(self):
        mixed=deepcopy(self.files)
        mixed["receipt"]=e.expected_records(self.chain,e.OLD)["receipt"]
        self.assertRaises(ValueError,e.compare,mixed,self.chain)

    def test_incomplete(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertRaises(FileNotFoundError,u.audit,d)
            u.save(Path(d)/"request.json",self.files["request"])
            self.assertRaises(FileNotFoundError,u.audit,d)

    def test_summary_help(self):
        with self.assertRaisesRegex(ValueError,"--summary"):
            u.verify(u.example("tie"),{"status":"family_excluded"})

    def test_screen_api(self):
        x=u.example("tie")["data"]
        self.assertEqual(u.screen(x),u.screen(x))
        self.assertNotIn(u.screen(x)["status"],["requirements_met","all_original_optima"])


if __name__=="__main__":
    unittest.main()
