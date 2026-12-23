"""Exact CertHead 1.7 fixtures. No plant data, ledgers or new releases."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from unittest import TestCase

from certhead import upgrade_audit as a

Q = 16000
S = 419*Q**2


def example():
    """Balanced targets 1/4 and 3/4 with equal incumbent assignment in both groups."""
    c = dict(leaves=2,n_train=10000,n_test=10000,n_screen=10000,
             gamma='1/20',grid=20,Q=Q,ratio='369/50',incumbent=dict(ticks=[9,11]))
    pairs = [[2500*S,2500*S,0,0],[0,0,2500*S,2500*S]]
    tr = dict(n=10000,pairs=pairs,I=None,C=None)
    te = dict(n=10000,pairs=deepcopy(pairs),I=25*S,C=625*S)
    screen = deepcopy(te)
    gate = dict(action='PROCEED',family_size=12831,
                gain=dict(lower='29209417/838000000',upper='6944619/167600000'),
                margin=dict(lower='271188974499/8581120000000',
                            upper='327702668381/8581120000000'),
                baseline=dict(lower='62195201/1024000000',upper='70924799/1024000000'))
    model = dict(ticks=[6,14],assignment=[0,1],k=2,shortfall='0',reduced='-151400/419')
    endpoints = dict(risk=('10110415779/429056000000','12933418077/429056000000','1/10'),
                     excess=('0','1/16000','1/100'),central=('0','1','1'),local=('0','2','2'),
                     recall=('915801/1047500','369/419','7/10'),
                     false_alarm=('50/419','131699/1047500','1/5'),
                     improvement=('879718912/1748087693','17778224640/26059789219','1/20'))
    certs = {k:dict(lower=lo,upper=hi,limit=t,status='CERTIFIED')
             for k,(lo,hi,t) in endpoints.items()}
    certs['central']['delta']='0'
    certs['local'].update(delta='0',ratio='369/50')
    report = dict(certificates=certs,coverage='49/50',deployable=False,action='SHADOW_REVIEW',
                  all_seven=True,passed=7,**{k:deepcopy(gate[k]) for k in ('gain','baseline','margin')})
    return c,screen,gate,tr,model,te,report


class UpgradeReplay(TestCase):
    def test_complete_trial(self):
        row = example()
        original = deepcopy(row)
        self.assertEqual(a.check(*row),dict(checked=True,enumerated=12831,
                                             replay_privacy_spend=0,deployable=False))
        self.assertEqual(row,original)
        # True expected risk integrates the channel rather than decoding its mean.
        risk = F(369*1+50*81,419*400)
        base = F(26,400)
        r = row[-1]
        for value,interval in ((risk,r['certificates']['risk']),(base,r['baseline']),
                               (base-risk,r['gain']),(base*F(19,20)-risk,r['margin']),
                               (1-risk/base,r['certificates']['improvement'])):
            self.assertLessEqual(F(interval['lower']),value)
            self.assertGreaterEqual(F(interval['upper']),value)

    def test_nonpositive_screen_blocks_fitting(self):
        row = example()
        c,screen,gate = row[:3]
        screen['C'] = -22*S
        missing = dict(lower=None,upper=None)
        gate.update(action='INCONCLUSIVE',baseline=missing,gain=missing,margin=missing)
        self.assertTrue(a.check(*row[:3])['checked'])
        with self.assertRaises(ValueError):
            a.check(*row)
        # A strong incumbent can separate the two groups where this summary cannot.
        c['incumbent']['ticks'] = [6,14]
        screen.update(C=625*S,I=-(151400*S//419),pairs=[[1250*S]*4 for _ in range(2)])
        out = a._limits(screen,F(1,20))
        self.assertLess(out['margin'][1],0)
        self.assertEqual(a._decision(out),'RETAIN')
        self.assertLess(out['improvement'][1],0)

    def test_tampering(self):
        for i,key,value in ((0,'ratio','8'),(0,'gamma','1/10'),(0,'incumbent',dict(ticks=[1,20])),
                            (1,'n',True),(2,'action','RETAIN'),(2,'family_size',10),
                            (3,'I',0),(4,'ticks',[7,14]),(4,'assignment',[1,0]),
                            (5,'C',0),(6,'passed',6),(6,'action','RETAIN'),
                            (6,'coverage','1'),(6,'deployable',True)):
            with self.subTest(key=key):
                row = example()
                row[i][key] = value
                with self.assertRaises(ValueError):
                    a.check(*row)
        for key,field,value in (('improvement','limit','0'),('local','ratio','8'),
                                ('recall','status','REJECTED'),('risk','upper','0')):
            row = example()
            row[-1]['certificates'][key][field]=value
            with self.assertRaises(ValueError):
                a.check(*row)
        with self.assertRaises(ValueError):
            a.check(*example()[:4])

    def test_independent_box_vs_full_assignment_product(self):
        # Compare all 111,111 descriptions to independent leaf-wise maximization.
        box = tuple(tuple((i*5+j,i*9+j*2+2) for j in range(4)) for i in range(4))
        w = tuple(a._channel((4,9,12)))
        anchor = (w[2],w[1],w[0],w[0])
        expected = a._maximum(box,anchor)
        seen = 0
        lows,highs = [],[]
        for ticks,weights in a._books():
            supports = []
            for fixed,limits in zip(anchor,box):
                supports.append([])
                for other in weights:
                    vals = [sum((x-y)*s for x,y,s in zip(fixed,other,v))
                            for v in product(*limits)]
                    supports[-1].append((min(vals),max(vals)))
            for description in product(*supports):
                seen += 1
                lows.append(sum(p[0] for p in description))
                highs.append(sum(p[1] for p in description))
        self.assertEqual(seen,111111)
        self.assertEqual((max(lows),max(highs)),expected)

    def test_ternary_and_activity(self):
        tr = dict(n=12000,C=None,I=None,pairs=[
            [3200*S,800*S,0,0],[800*S,3200*S,0,0],[0,0,1600*S,2400*S]])
        model,_ = a._training(tr)
        self.assertEqual(model['ticks'],[4,8,14])
        self.assertEqual(model['assignment'],[0,1,2])
        inactive = deepcopy(tr)
        inactive['pairs'] = [[-S,-S,0,0] for _ in range(3)]
        fallback,_ = a._training(inactive)
        self.assertEqual(fallback['k'],2)
        box = [((1,4),(1,5),(0,1),(0,3))]*3
        self.assertIsNone(a._rates(box,(0,1,2),3,1))
        self.assertIsNotNone(a._rates(box,(0,1,2),3,0))

    def test_quantization_and_expected_message_loss(self):
        # Check signed risk coefficients against explicit draws on both strata.
        for ticks in ((0,),(4,14),(1,8,19)):
            for i,weights in enumerate(a._channel(ticks)):
                for j in (0,1,7999,8000,15009,Q):
                    for b in ((0,1) if j==8000 else (int(j>8000),)):
                        z = F(j,Q)-F(1,2)
                        frac = 2*F(j,Q)-b
                        proxy = z*z + ((1-frac)*weights[2*b]+frac*weights[2*b+1])/a._D
                        actual = sum(F(369 if h==i else 50,319+50*len(ticks))*
                                     (F(j,Q)-F(t,20))**2 for h,t in enumerate(ticks))
                        self.assertEqual(proxy,actual)
        for j in (0,7999,8000,15999):
            y = F(2*j+1,2*Q)
            for delta in (1,-1):
                rounded = y+F(delta,2*Q)
                for t,b in product((F(0),F(1,4),F(1)),repeat=2):
                    e = (y-t)**2-(rounded-t)**2
                    f = (y-b)**2-(rounded-b)**2
                    self.assertLessEqual(abs(e),a._SINGLE)
                    self.assertLessEqual(abs(e-f),a._DIFF)
                    self.assertLessEqual(abs(e-F(19,20)*f),a._DIFF+a._SINGLE/20)

    def test_zero_threshold_and_sign_rule(self):
        # The signed paired margin is the policy test. A separate ratio interval
        # can straddle the limit because it relaxes the shared incumbent.
        v = dict(margin=(F(0),F(1,10)),baseline=(F(1,100),F(1,4)))
        x = (F(1,50),F(1,2))
        self.assertEqual(a._verdict('improvement',x,F(1,20),v),'CERTIFIED')
        v['baseline']=(0,F(1,4))
        self.assertEqual(a._decision(v),'INCONCLUSIVE')
        v['margin']=(-1,0)
        self.assertEqual(a._decision(v),'INCONCLUSIVE')
        self.assertEqual(a._verdict('risk',(F(1,10),F(1,10)),F(1,10),{}),'CERTIFIED')
        self.assertEqual(a._verdict('false_alarm',None,F(1,5),{}),'INCONCLUSIVE')
