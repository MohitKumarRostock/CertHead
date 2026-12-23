"""Independent exact calculations for sections 2–5 and 7, on synthetic inputs."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from certhead import Contract, PublicTree
from certhead import bounds, core, optimizer, privacy, statistics
from certhead.deficiency import _upper_root, summary_deficiency


def _synthetic(ratio=3,catalog=None):
    # Population law H=Y Bernoulli(1/2). The invented aggregates are one
    # possible draw with no channel noise on counts. No real data accesses.
    tree=PublicTree(1,((0,0.5),))
    spec=Contract("identity","two equiprobable bits","probability",1,1,
                  f"log({ratio})","0.25",grid=4,max_leaves=2,layout="leaves",
                  max_outputs=2,catalog=catalog)
    table=dict(n=10**7,pairs=[[5*10**6,0],[0,5*10**6]],T=None)
    return dict(version=core.VERSION,scope="population",tree=tree.to_dict(),
                contract=spec.to_dict(),training=table,assessment=deepcopy(table))


def _check(record, **kwargs):
    return summary_deficiency(record,expected_id=core._digest(record),**kwargs)


class EquationAudits(TestCase):
    def test_exact_wire_law_and_risk(self):
        # Enumerate every equally likely integer draw, even for repeated scores.
        for ticks,r in product(((2,), (0,4), (1,1,4)),(F(1),F(7,3))):
            total=r.numerator+(len(ticks)-1)*r.denominator
            with patch("certhead.privacy.secrets.randbelow",side_effect=list(range(total))*len(ticks)):
                rows=[]
                for i in range(len(ticks)):
                    z=[privacy.randomize(i,len(ticks),r) for _ in range(total)]
                    row=[F(z.count(j),total) for j in range(len(ticks))]
                    rows.append(row)
                    expected=[(r if j==i else 1)/(r+len(ticks)-1) for j in range(len(ticks))]
                    self.assertEqual(row,expected)
                    mu,nu=optimizer.moments(ticks,4,r,i)
                    for y in (0,F(3,7),1):
                        mse=sum((F(ticks[j],4)-y)**2 for j in z)/total
                        self.assertEqual(mse,y*y+nu*(1-y)+(nu-2*mu)*y)
                for col in zip(*rows):
                    self.assertLessEqual(max(col),r*min(col))

    def test_entire_record_replacement(self):
        for q,layout,assessment in product((1,3),("nodes","leaves"),(True,False)):
            pars=statistics.parameters(4,q,F(1),assessment,layout)
            tables=[]
            with patch('certhead.statistics.noise',return_value=0):
                for leaf,j in product(range(4),range(q+1)):
                    release=statistics.release([(leaf,F(j,q))],leaves=4,Q=q,budget=1,
                                               assessment=assessment,layout=layout)
                    flat=[x for row in release['pairs'] for x in row]
                    if release['T'] is not None:
                        flat.append(release['T'])
                    self.assertEqual(len(flat),pars['coordinates'])
                    tables.append(flat)
            worst=max(sum(abs(x-y) for x,y in zip(a,b)) for a,b in product(tables,repeat=2))
            self.assertEqual(worst,pars['sensitivity'])
            self.assertEqual(F(pars['beta']), F(worst,worst+1))

    def test_deterministic_truth_and_gap(self):
        record=_synthetic()
        source=deepcopy(record)
        with patch("certhead.privacy.secrets.randbelow",side_effect=AssertionError):
            report=_check(record)
            certificate=core.reconstruct(record).certificate
        self.assertEqual(record,source)
        # Explicit three-to-one randomized response has posterior 1/4 or 3/4.
        self.assertEqual(F(certificate['calculation']['fitted_noisy_risk']),F(3,16))
        self.assertEqual(F(certificate['calculation']['minimum_noisy_risk']),F(3,16))
        self.assertEqual(sum(map(F,certificate['calculation']['failure'].values())),F(1,20))
        self.assertEqual(report['a_epsilon'],'1/4')
        self.assertEqual(report['summary_gap_allowance'],'1/16')
        self.assertEqual(report['grid_penalty'],'1/64')
        self.assertEqual(F(report['full_representation_excess_upper']),
                         F(report['summary_upper'])+F(1,16))
        self.assertLess(F(report['full_representation_excess_upper']),
                        F(certificate['optimality']['full_representation_excess_upper']))

    def test_all_three_terms_and_endpoints(self):
        why='The two leaves recover the binary representation exactly on this population.'
        record=_synthetic()
        zero=_check(record,reconstruction_mse_upper=0,justification=why)
        self.assertEqual(zero['summary_gap_allowance'],'0')
        self.assertEqual(zero['full_representation_excess_upper'],zero['summary_upper'])
        self.assertTrue(zero['conditional_on_public_bound'])
        root=_check(record,reconstruction_mse_upper=F(1,1024),justification=why)
        self.assertEqual(root['summary_gap_allowance'],'1/128')
        power=_check(record,reconstruction_mse_upper='1/1000000000',justification=why)
        self.assertEqual(power['summary_gap_allowance'],power['terms']['power'])
        self.assertEqual(_check(_synthetic(1))['summary_gap_allowance'],'0')
        for n,x in product((2,3),(F(0),F(1),F(1,3),F(1,10**90),F(4095,4096))):
            u=_upper_root(x,n)
            self.assertGreaterEqual(u**n,x)
            if u:
                self.assertLess((u-F(1,10**18))**n,x)

    def test_scope_and_assumption_guards(self):
        record=_synthetic()
        for scope in ('fixed_pool','fixed_holdout','fixed_sample','field'):
            with self.assertRaises(ValueError):
                _check(dict(record,scope=scope))
        with self.assertRaises(ValueError):
            _check(_synthetic(catalog=[[0,4]]))
        with self.assertRaises(ValueError):
            summary_deficiency(record,expected_id='changed')
        for v,why in [(0,None),(0,'  '),(0.0,'x'),('1/0','x'),('-1','x'),(2,'x'),(None,'x')]:
            with self.assertRaises(ValueError):
                _check(record,reconstruction_mse_upper=v,justification=why)

    def test_exact_geometric_tail(self):
        for q,p,d in product((F(1,4),F(2,3),F(99,100)),(1,17),(F(1,20),F(1,1000))):
            t=bounds.radius(q,p,d)
            self.assertLessEqual(2*p*q**(t+1)/(1+q),d)
