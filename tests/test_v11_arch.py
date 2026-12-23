"""Architectural audit. Only hypothetical aggregate inputs, exact sums and public constants."""
from fractions import Fraction as F
from itertools import combinations,product
from unittest import TestCase
from unittest.mock import patch
from certhead.dual import _choose, _mode
from certhead.industrial import RATIO
from certhead.operating_search import EXAMPLE, OperatingRequirements, preflight
from certhead.operating_tail import calibrate
from certhead.privacy import randomize
from certhead.tree import PublicTree

Q=F(50,419)


def direct_loss(lo,hi,mask):
    """Numerators of channel-integrated squared errors, denominator 41900."""
    result=[]
    for cell,y in product(range(2),(0,10)):
        high_count=(369 if mask>>cell&1 else 50)
        result.append((419-high_count)*(lo-y)**2+high_count*(hi-y)**2)
    return result


def signed_region():
    # In the test fixture both empty cells can only be adjusted up.
    # Enumerate every count consistent with n, t, both error-mass limits and contrast.
    for a,b,c in product(range(-11,12),range(12),range(12)):
        d=-(a+b+c)
        if abs(d)>11 or abs(a+c-b-d)>17:
            continue
        if any(max(s*i,0)+max(s*j,0)>14 for i,j in ((a,c),(b,d)) for s in (1,-1)):
            continue
        yield 9000+a,b,c,1000+d


class TestArchitecture(TestCase):
    def test_every_binary_draw_and_rate_contract(self):
        # Exhaust the uniform sample space, without spending a real query.
        self.assertEqual(RATIO,F(369,50))
        for i,n in [(0,50),(1,369)]:
            with patch('certhead.privacy.secrets.randbelow',side_effect=range(419)) as uniform:
                self.assertEqual(sum(randomize(i,2,RATIO) for _ in range(419)),n)
                self.assertTrue(all(c.args==(419,) for c in uniform.call_args_list))
        self.assertEqual(Q+(1-2*Q)*F(7,10),F(2733,4190))
        self.assertEqual(Q+(1-2*Q)/5,F(569,2095))
        self.assertEqual((F(7,10)-Q)/(1-2*Q),F(2433,3190))
        self.assertEqual((F(1,5)-Q)/(1-2*Q),F(169,1595))

    def test_unchanged_wafer_decoder_contradiction(self):
        # Independently compare (0,.9) against (0,.7) at the same randomized bit.
        # Perfect routing minimizes both errors' difference conditional on each label.
        scores=[F(v,41900) for v in direct_loss(0,9,2)]
        competitor=[F(v,41900) for v in direct_loss(0,7,2)]
        diffs=[s-c for s,c in zip(scores,competitor)]
        a,b=(min(scores[y::2]) for y in (0,1))
        g,h=(min(diffs[y::2]) for y in (0,1))
        self.assertLess(a,b)
        self.assertGreater(g,h)
        p=(F(1,10)-a)/(b-a)
        self.assertEqual(p,F(140,1319))
        self.assertEqual((1-p)*g+p*h,F(73656,2763305))
        self.assertGreater((1-p)*g+p*h,F(1,100))

    def test_configured_ratio_is_not_the_whole_budget(self):
        target=OperatingRequirements('.1','.01',1,'log(10)','.90','.10')
        test=preflight(target)
        self.assertEqual(F(test['channel_ratio']),RATIO)
        self.assertFalse(test['compatible'])
        # A channel with likelihood ratio 10 would permit these rates under perfect routing.
        self.assertGreaterEqual(F(10,11),target.recall)
        self.assertLessEqual(F(1,11),target.false_alarm)

    def test_constructive_remote_witness(self):
        def counts():
            return dict(n=10000,pairs=[[9000,0],[0,1000]],T=None)
        e=dict(training=counts(),assessment=counts(),central='1',encoder_id='fictional',
               source=None,use='evaluation',tree=PublicTree(1,((0,.5),)).to_dict(),
               plan=dict(signals=[dict(name='one')]))
        cal=calibrate(2,1,'.95')
        self.assertEqual([cal[k] for k in ('radius','mass','contrast')],[11,14,17])
        heads=_choose(e['training'],EXAMPLE)
        _,r,_,_=_mode(e,'remote',heads['remote'],cal,EXAMPLE)
        self.assertEqual((r['ticks'],r['mask'],r['heads']),([0,5],2,231))
        self.assertEqual(set(r['checks']),{'risk','excess','central','local','recall','false_alarm'})
        self.assertEqual(set(r['checks'].values()),{'CERTIFIED'})
        self.assertFalse(r['deployable'])
        self.assertEqual(r['reporting']['recall'],r['operating']['recall'])
        self.assertEqual(r['reporting']['false_alarm'],r['operating']['false_alarm'])
        # Exhaust the integral region and the full competitor family independently.
        family=[direct_loss(j,j,0) for j in range(11)]
        family.extend(direct_loss(lo,hi,m) for lo,hi in combinations(range(11),2)
                      for m in range(4))
        anchor=direct_loss(0,5,2)
        denom=41900*10000
        risk=excess=alarm=F(0)
        recall=F(1)
        for a,b,c,d in signed_region():
            loss=lambda u,v,w,z:a*u+b*v+c*w+d*z
            here=loss(*anchor)
            risk=max(risk,F(here,denom))
            excess=max(excess,F(here-min(loss(*row) for row in family),denom))
            recall=min(recall,F(50*b+369*d,419*(b+d)))
            alarm=max(alarm,F(50*a+369*c,419*(a+c)))
        self.assertEqual([risk,excess,recall,alarm],list(map(F,[r['risk'][1],r['excess'][1],
            r['operating']['recall'][0],r['operating']['false_alarm'][1]])))
