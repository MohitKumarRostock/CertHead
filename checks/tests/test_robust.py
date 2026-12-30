"""Offline regression and refusal checks. Python 3.12 or 3.13. Apache-2.0."""
import sys,unittest,json,tempfile,subprocess
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
from certhead.joint import robust as r
from certhead.joint.radius import radius
from certhead.joint.bridge import make
from certhead.joint.linear import check,maximize
def read(n):return r.load(HERE/'examples'/(n+'.json'))
class Qualification(unittest.TestCase):
    def setUp(self):
        self.q,self.t=read('tighter'),read('terms')
    def test_joint(self):
        d=r.calculate(read('joint'),self.t)
        self.assertEqual(d['minima']['primary']['margin'],'29109114767/838860800000000')
        self.assertEqual(d['status'],'supported')
    def test_uncertain(self):
        d=r.calculate(read('separate'),self.t)
        self.assertEqual(d['minima']['primary']['margin'],'-19351744041/167772160000000')
        self.assertEqual(d['status'],'unresolved')
        self.assertGreater(F(d['joint_slack']['margin']),0)
    def test_robust(self):
        result=r.calculate(self.q,self.t)
        self.assertTrue(result['robust_supported'])
        self.assertEqual(result['disclosure']['factor'],'17/8')
        self.assertTrue(all(result[k] is False for k in r.FLAGS))
        self.assertEqual(r.calculate(read('marginal'),self.t)['status'],'unresolved')
    def test_fixed_failure(self):
        d=r.calculate(dict(self.q,ticks=[0,4]),self.t)
        self.assertEqual(d['status'],'excluded')
        self.assertIsNone(d['joint_slack'])
    def test_strict(self):
        old=r.calculate(self.q,self.t)
        h=F(self.t['per_request'])+F(old['minima']['primary']['margin'])
        at=r.calculate(self.q,dict(self.t,per_request=str(h)))
        self.assertEqual(at['minima']['primary']['margin'],'0')
        self.assertFalse(at['robust_supported'])
        pre=r.calculate(self.q,dict(self.t,per_request=str(h-F(1,10**12))))
        self.assertTrue(pre['robust_supported'])
    def test_privacy(self):
        for obs in ['instruction_and_score','instruction_and_selected_report','all_reports_and_instruction']:
            a=r.calculate(self.q,dict(self.t,observer=obs))
            self.assertEqual(a['disclosure']['factor'],'4')
            self.assertEqual(a['status'],'excluded')
            self.assertEqual(a['qualifying'],'all')
    def test_timing(self):
        t=read('supplier')
        self.assertEqual(r.calculate(self.q,t)['disclosure']['factor'],'infinity')
        d=dict(self.q,timing=dict(kind='pointwise',low='19/20',high='1'))
        a=r.calculate(d,dict(t,max_factor='80/19'))
        self.assertEqual(a['disclosure']['factor'],'80/19')
        self.assertTrue(a['privacy_met'])
        self.assertTrue(a['robust_supported'])
    def test_retention(self):
        d=dict(self.q,timing=dict(kind='pointwise',low='1/2',high='1'))
        t=read('supplier')
        self.assertEqual(r.privacy(r.parse(d,t))['factor'],'103752/9197')
        d['schedule']='blocks'
        self.assertEqual(r.privacy(r.parse(d,t))['factor'],'105696/9683')
    def test_audit(self):
        t=read('audit')
        a=r.calculate(self.q,t)
        self.assertEqual(a['disclosure']['maximum_fidelity'],'23/39')
        self.assertEqual(a['disclosure']['factor'],'3')
        self.assertTrue(a['robust_supported'])
        self.assertFalse(r.calculate(self.q,dict(t,fidelity='3/5'))['privacy_met'])
        self.assertIsNone(r.privacy(r.parse(self.q,dict(t,max_factor='2')))['maximum_fidelity'])
    def test_radius(self):
        d=read('marginal')
        for g in d['groups']:g['st']=['0','1/51']
        edge=radius(d,self.t)
        self.assertEqual(edge['state'],'bounded')
        self.assertFalse(edge['inclusive'])
        cap=F(edge['limit'])
        req=read('census')
        req['data']['parameters']['common_max']='1/51'
        for h,status in [(cap,'unresolved'),(cap-F(1,10**12),'supported')]:
            q=make(req,'bounded',str(h))
            self.assertEqual(r.calculate(q,self.t)['status'],status)
    def test_incompatible(self):
        self.q['groups'][0]['ws']=['1','1']
        with self.assertRaisesRegex(ValueError,'Incompatible'):r.calculate(self.q,self.t)
    def test_changed_agreement(self):
        d=r.calculate(self.q,self.t)
        for k,v in [('max_factor','3'),('per_call','0'),('per_request','0'),('observer','instruction_and_score')]:
            with self.assertRaises(ValueError):r.verify(self.q,dict(self.t,**{k:v}),d)
        with self.assertRaises(ValueError):r.verify(read('joint'),self.t,d)
    def test_no_optimization(self):
        d=r.calculate(self.q,self.t)
        with patch('certhead.joint.linear.maximize',side_effect=AssertionError('Solver invoked')):
            self.assertTrue(r.verify(self.q,self.t,d)['verified'])
    def test_wrong_record(self):
        a=r.calculate(self.q,self.t)
        for k in ['scope','dual','primal','privacy','flag','law','extra','proof']:
            d=deepcopy(a)
            z=d['minima']['primary']
            if k=='scope':d['operating_permission']=True
            if k=='dual':z['proof']['dual']={}
            if k=='primal':z['proof']['primal'][8]='1'
            if k=='privacy':d['disclosure']['factor']='1'
            if k=='flag':d['privacy_met']=1
            if k=='law':z['tables'][0][0]='0'
            if k=='extra':d['ok']=True
            if k=='proof':del z['proof']
            del d['record_sha256']
            d['record_sha256']=r.key(d)
            with self.assertRaises(ValueError):r.verify(self.q,self.t,d)
    def test_schema(self):
        for k,v in [('miss','2/16'),('ticks',[False,2]),('schedule','free'),('timing',{'kind':'pooled','delay':'3'})]:
            with self.assertRaises(ValueError):r.calculate(dict(self.q,**{k:v}),self.t)
        for k,v in [('per_call','-1'),('max_factor','0'),('observer','raw'),('fidelity','1')]:
            with self.assertRaises(ValueError):r.calculate(self.q,dict(self.t,**{k:v}))
        with self.assertRaises(ValueError):make(dict(read('census'),bad=True),'joint')
        with self.assertRaises(ValueError):make(read('census'),'bounded')
    def test_json(self):
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'file'
            for raw in [b'{"a":1,"a":2}',b'[NaN]',b'0.123',b' '*(2**20)+b'1']:
                f.write_bytes(raw)
                with self.assertRaises(ValueError):r.load(f)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'record.json'
            def run(mode,*extras):
                return subprocess.run([sys.executable,'-IB','-m','certhead','joint',mode,HERE/'examples/tighter.json',
                               HERE/'examples/terms.json',*extras],capture_output=True,cwd=td)
            self.assertEqual(run('issue','--out',out).returncode,0)
            first=out.read_bytes()
            self.assertEqual(run('issue','--out',out).returncode,2)
            self.assertEqual(first,out.read_bytes())
            self.assertTrue(json.loads(run('verify',out).stdout)['verified'])
    def test_exact_reentry(self):
        req=read('census')
        req['data']['parameters']['miss']='1234567891/10000000000'
        req['data']['delay']='1/30'
        q=make(req,'marginal')
        d=radius(q,self.t)['limit']
        self.assertGreater(len(d),120)
        at=make(req,'bounded',d)
        record=r.calculate(at,self.t)
        self.assertTrue(r.verify(at,self.t,record)['verified'])
        self.assertFalse(record['robust_supported'])
        q['schedule']='blocks'
        q['timing']['delay']='1/1000000000000'
        t=read('audit')
        f=r.privacy(r.parse(q,t))['maximum_fidelity']
        self.assertGreater(len(f),120)
        t['fidelity']=f
        v=r.calculate(q,t)
        self.assertTrue(r.verify(q,t,v)['privacy_met'])
    def test_lp(self):
        self.assertIsNone(maximize([[1],[-1]],[0,-1],[1]))
        x,y=maximize([[1,1],[1,0],[0,1]],[1,1,1],[1,1])
        self.assertEqual(check([[1,1],[1,0],[0,1]],[1,1,1],[1,1],x,y),1)
        with self.assertRaises(ValueError):check([[1]],[1],[1],[0],[1])
if __name__=='__main__':unittest.main()
