"""No private datasets. Fault injection here is limited to deterministic unit tests."""
import json
import math
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from certhead import Client, Contract, PublicTree, Server, fit_and_certify, verify
from certhead.core import _loss_info
from certhead.bounds import sampling, radius
from certhead.statistics import release, parameters
from certhead.privacy import beta, fixed, noise, randomize, rr_ratio


TREE = PublicTree(1, ((0,0.5),))
def enc(x):
    return (x,)
def fit(**options):
    kw = dict(encoder_id="unit-v1",task="item",mode="probability",train_epsilon=1,
              assessment_epsilon="0.5",input_epsilon=2,risk_limit="0.2",max_leaves=2,
              grid=5,max_outputs=2)
    kw.update(options)
    return fit_and_certify(encoder=enc, tree=TREE, contract=Contract(**kw),
             train=[(str(i),i%2,i%2) for i in range(120)],
             assessment=[("a"+str(i),i%2,i%2) for i in range(120)])


class MechanicalTests(unittest.TestCase):
    def test_rr_all_events_via_singletons(self):
        for r in (F(1),F(5,3),F(4)):
            for k in range(1,5):
                rows = []
                for j in range(k):
                    bins=[0]*k
                    for n in range(r.numerator+(k-1)*r.denominator):
                        with patch("certhead.privacy.secrets.randbelow",return_value=n):
                            bins[randomize(j,k,r)]+=1
                    self.assertEqual(bins,[r.numerator if z==j else r.denominator for z in range(k)])
                    rows.append(bins)
                for col in zip(*rows):
                    self.assertLessEqual(max(col), r*min(col))

    def test_pure_privacy_numerical_edges(self):
        for eps in (0,F(1,10**14), F(1,10), 1,2,10,20):
            self.assertGreaterEqual(rr_ratio(eps),1)
            self.assertLessEqual(math.log(float(rr_ratio(eps))),float(eps)+1e-14)
        for sens in (2,32,64):
            for eps in (F(1,100),1,20):
                self.assertLessEqual(-sens*math.log(float(beta(sens,eps))),float(eps))

    def test_geometric_draws(self):
        with patch("certhead.privacy.secrets.randbelow",side_effect=[0,1,2,2]):
            self.assertEqual(noise(F(2,3)),2)
        with patch("certhead.privacy.secrets.randbelow",side_effect=[2,0,2]):
            self.assertEqual(noise(F(2,3)),-1)

    def test_vector_sensitivities(self):
        for Q in (1,32):
            for layout in ("nodes","leaves"):
                for assess in (True,False):
                    lim=parameters(2,Q,1,assess,layout)["sensitivity"]
                    cases=[]
                    with patch("certhead.statistics.noise",return_value=0):
                        for leaf in range(2):
                            for j in range(2*Q+1):
                                records=[(0,F(1,64)),(1,1),(leaf,F(j,2*Q))]
                                v=release(records,leaves=2,Q=Q,layout=layout,budget=1,assessment=assess)
                                cases.append([c for row in v['pairs'] for c in row]+[v["T"] or 0])
                    self.assertEqual(max(sum(abs(a-b) for a,b in zip(left,right))
                                  for left in cases for right in cases),lim)

    def test_tail_radii(self):
        for confidence in (F(1,2),F(19,20),F("0.999999")):
            d=(1-confidence)/7
            for n in (1,2000,1000000):
                for eps in (F("0.01"),1,20):
                    b=beta(32,eps)
                    t=radius(b,13,d)
                    self.assertLessEqual(2*13*b**(t+1)/(1+b),d)
                    error=float(sampling(n,2,d))
                    self.assertLessEqual(2*math.exp(-2*n*error*error),float(d)*(1+1e-13))
        self.assertEqual(fixed(F(1,3)),"0.3333333334")
        self.assertEqual(fixed(F(1,3),up=False),"0.3333333333")

    def test_expected_losses(self):
        model=dict(ticks=[1,6],grid=10,segments=[[0,1,0],[1,2,1]],ratio="4",mode="regression")
        table,low,high=_loss_info(model)
        for y in [F(i,20) for i in range(21)]:
            for j,(m,v) in enumerate(table):
                expected=sum((4 if z==j else 1)*(F(t,10)-y)**2 for z,t in enumerate([1,6]))/5
                self.assertEqual(expected,y*y-2*m*y+v)
                self.assertTrue(low <= expected <= high)


class IntegrationTests(unittest.TestCase):
    def test_saved_bundle_and_tampering(self):
        b=fit(task="<script>x</script>")
        self.assertEqual(b.certificate["joint_epsilon"],"1")
        with TemporaryDirectory() as folder:
            p=Path(folder)/"run"
            b.save(p)
            self.assertEqual(verify(p),b)
            self.assertNotIn("<script>",(p/"certificate.html").read_text())
            for name in ("risk.json","training_privacy.json","input_privacy.json","optimality.json","certificate.json","server.json","model.json","client.json","evidence.json","certificate.html"):
                path=p/name
                orig=path.read_text()
                if name.endswith("html"):
                    altered=orig+"#"
                else:
                    record=json.loads(orig)
                    if name=="evidence.json":
                        record["assessment"]["pairs"][0][0]+=10**6
                    else:
                        record["grid"]=-1
                    altered=json.dumps(record)
                path.write_text(altered)
                with self.assertRaises(ValueError):
                    verify(p)
                path.write_text(orig)
            with self.assertRaises(FileExistsError):
                b.save(p)

    def test_role_separation(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/"run"
            b=fit()
            b.save(p)
            c=Client.load(p/"client.json",enc,encoder_id="unit-v1")
            s=Server.load(p/"server.json")
            self.assertEqual(c.model_id,s.model_id)
            self.assertEqual(set(json.loads((p/"server.json").read_text())),{"model_id","ticks","grid"})
            self.assertNotIn('"a119"',canonical_values(b.release))
            for x in (0,1):
                z=c.privatize(x)
                self.assertIs(type(z),int)
                self.assertTrue(0 <= s.decode(z) <= 1)
            for wrong in (-1,True,0.0,len(s.ticks),[1,2]):
                with self.assertRaises(ValueError):
                    s.decode(wrong)
            with self.assertRaises(ValueError):
                b.client(enc,encoder_id="unknown")

    def test_zero_privacy_budget_and_constant_loss(self):
        with patch("certhead.statistics.noise",return_value=0):
            b=fit(grid=2,input_epsilon=0,risk_limit="0.25")
            self.assertEqual(b.model["ticks"],[1])
            self.assertEqual(b.certificate["risk"]["upper"],"0.2500000000")
            self.assertEqual(b.certificate["risk"]["lower"],"0.2500000000")
            self.assertEqual(b.certificate["decision"],"MEETS_LIMIT")
            self.assertEqual(fit(grid=2,input_epsilon=0,risk_limit="0.24").certificate["decision"],"ABOVE_LIMIT")
            self.assertEqual(fit(mode="classification",risk_limit=".15").certificate["decision"],"INCONCLUSIVE")

    def test_assessment_does_not_fit(self):
        spec=Contract("enc","item","probability",1,1,2,"0.2",max_leaves=2)
        def run(y):
            return fit_and_certify(encoder=enc,tree=TREE,train=[("0",0,0),("1",1,1)],
                         assessment=[("2",0,y)],contract=spec)
        with patch("certhead.statistics.noise",return_value=0):
            self.assertEqual(run(0).model,run(1).model)
            self.assertNotEqual(run(0).release["assessment"],run(1).release["assessment"])

    def test_rejected_inputs(self):
        for kwargs in ({"input_epsilon":-1},{"assessment_epsilon":0},{"confidence":1},
                       {"mode":"bad"},{"risk_limit":2},{"max_leaves":3}):
            with self.assertRaises(ValueError):
                fit(**kwargs)
        s=Contract("v1","item","probability",1,1,1,1,max_leaves=2)
        for assessment in ([],[("train",0,0)],[("test",0,1.01)],[("test",0,.5)],[("test",0,float("nan"))]):
            with self.assertRaises(ValueError):
                fit_and_certify(encoder=enc,tree=TREE,train=[("train",0,1)],assessment=assessment,contract=s)


def canonical_values(record):
    return json.dumps(record,sort_keys=True)


if __name__=="__main__":
    unittest.main()
