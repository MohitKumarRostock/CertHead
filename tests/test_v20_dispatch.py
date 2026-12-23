from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from copy import deepcopy
from certhead import IdentityEncoder, PrivacyLedger, Task
from certhead.dispatch20 import VirtualClock, dispatch, journal,validate
from certhead.borne20 import Archive,Wind,_roster
from certhead.core import _digest

class Fake:
    n=7000
    def __init__(self):
        self.spec=dict(windows=[dict(name='first',start=10,end=20,delay=2),
                                dict(name='next',start=20,end=30,delay=6)],
                 requests=[10,21,22,23,31,32,35,36,42],label_delay=4,finish=46)
        self.log=[]
        self.t=10
    def set_time(self,t):
        assert self.t<=t
        self.t=t
    def keys(self,r):
        return [r+str(i) for i in range(self.n if r!='ref' else 160)]
    def rows(self,role):
        if role in ('first','next'):
            assert self.t==dict(first=22,next=36)[role]
        for i,k in enumerate(self.keys(role)):
            y=int(i%5==0)
            yield k,(i%7,y),y
    def subject(self,t):
        return 'query'+str(t)
    def features(self,t):
        assert t==self.t
        return [1,0]
    def label(self,t):
        assert self.t==t+4
        assert any(x=='request' and r['symbol'] is not None and r['at']==t for x,r in self.log)
        return 1

class TestDispatch(TestCase):
    def test_dispatch(self):
        a=Fake()
        enc=IdentityEncoder('fake20')
        p=dict(miss=5,false_alarm=1,review='1/10',capacity='9/20')
        periods=[dict(name=v['name'],n=a.n,policy=p) for v in a.spec['windows']]
        task=Task.design(enc,lambda:a.rows('ref'),kind='binary',name='Test',ambient=1,score_index=1,
                         cuts=[.5],n_screen=a.n,n_train=a.n,periods=periods,ttl_seconds=10)
        clock=VirtualClock(10)
        with TemporaryDirectory() as tmp,patch('certhead.upgrade_math.laplace_noise',return_value=0),patch('certhead.operations_math.laplace_noise',return_value=0):
            ledger=PrivacyLedger(Path(tmp)/'fake.db')
            t=clock.authority.start(enc,task.plan,lambda:a.rows('s'),lambda:a.rows('t'),
                    reference_keys=a.keys('ref'),screen_keys=a.keys('s'),train_keys=a.keys('t'),
                    ledger=ledger,cohort='fake',out=Path(tmp)/'track',expected_id=task.plan_id,disjoint=True)
            report={}
            log,out,lat=dispatch(t,enc,a,clock,lambda k,r:a.log.append([k,r]),expected_schedule=_digest(a.spec),private_metrics=report)
            self.assertEqual(out['passed'],[9,9])
            self.assertEqual(out['counts'],dict(PENDING=2,ACTIVE=5,EXPIRED=2))
            self.assertEqual(out['joined'],report['n'])
            self.assertEqual(lat['n'],5)
            self.assertEqual(ledger.status()['queries']['reservations'],5)
            self.assertEqual(list(journal(a.spec,log)),a.log)
            with self.assertRaises(PermissionError):
                dispatch(t,enc,a,clock,None,expected_schedule=_digest(a.spec))
    def test_seal(self):
        source=object.__new__(Archive)
        source.spec={'label_delay':4}
        source._drawn=set()
        source._joined=set()
        source._now=11
        source._data={'k':(b'40',b'5',b'120')}
        source._service={11:'k'}
        self.assertEqual(source.features(11),(40,5))
        with self.assertRaises(PermissionError):source.features(11)
        with self.assertRaises(PermissionError):source.label(11)
        with self.assertRaises(PermissionError):next(source.rows('P1'))
        source.set_time(15)
        self.assertEqual(source.label(11),'120')
        with self.assertRaises(PermissionError):source.label(11)
        with self.assertRaises(ValueError):source.set_time(12)
        with self.assertRaises(ValueError):Wind()([1,float('nan')])
    def test_roster(self):
        row=b'R80711,2014-01-01T02:00:00+02:00,1,2,3,4,5,6,7\n'
        hdr=b'Wind_turbine_name,Date_time,Ba_avg,P_avg,Ws_avg,Va_avg,Ot_avg,Ya_avg,Wa_avg\n'
        v,c=_roster(iter([hdr,row,row]))
        self.assertEqual(c['ambiguous'],2)
        self.assertEqual(list(v.values()),[None])
    def test_schedule_errors(self):
        a=Fake()
        for change in (dict(finish=41),dict(requests=[20,20]),dict(label_delay=0)):
            with self.assertRaises(ValueError):validate({'periods':a.spec['windows']},dict(a.spec,**change))
