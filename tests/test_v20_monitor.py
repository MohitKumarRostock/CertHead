"""Synthetic monitoring in temporary ledgers with an isolated test clock."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from certhead import IdentityEncoder, PrivacyLedger, Renewal, Task
from certhead.monitor20 import commit, poll


class MonitorTests(TestCase):
    n = 9000

    def setUp(self):
        self.now = 50
        for p in (patch.object(Renewal,'_now',side_effect=lambda:self.now),
                  patch('certhead.upgrade_math.laplace_noise',return_value=0),
                  patch('certhead.operations_math.laplace_noise',return_value=0)):
            p.start()
            self.addCleanup(p.stop)
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.enc = IdentityEncoder('test-monitor')
        policy = dict(miss='3',false_alarm='1',review='1/10',capacity='9/20')
        periods = [dict(name=k,n=self.n,policy=policy) for k in ('a','b')]
        task = Task.design(self.enc,lambda:self.rows('ref'),kind='regression',name='Yield',
                           lower=0,upper=10,unit='kg',ambient=1,score_index=1,cuts=[0.5],
                           n_screen=self.n,n_train=self.n,periods=periods,ttl_seconds=50)
        self.plan = task.plan
        self.windows = [dict(name=k,opens=start,deadline=start+100,keys=self.keys(k))
                        for start,k in ((100,'a'),(200,'b'))]
        self.manifest,digest = commit(task.plan,self.windows,expected_plan=task.plan_id)
        self.track = task.start(lambda:self.rows('ref'),lambda:self.rows('s'),lambda:self.rows('t'),
                                screen_keys=self.keys('s'),train_keys=self.keys('t'),cohort='toy',
                                out=root/'track',ledger=PrivacyLedger(root/'db'),disjoint=True,
                                expected_id=task.plan_id)
        self.args = dict(expected_plan=task.plan_id,expected_manifest=digest,
                         expected_tip=self.track.status()['tip'])
        self.called = []

    def keys(self,k):
        return [k+str(i) for i in range(1000 if k=='ref' else self.n)]

    def rows(self,k):
        for i,key in enumerate(self.keys(k)):
            b = int(i%5==0)
            yield key,(i%7,b),2+6*b

    def poll(self, **overrides):
        def reader(name):
            self.called.append(name)
            return self.rows(name)
        args = dict(self.args,ready=lambda k:True,keys=self.keys,rows=reader)
        args.update(overrides)
        return poll(self.track,self.enc,self.manifest,**args)

    def test_schedule_and_expiry(self):
        self.assertEqual(self.poll(ready=lambda k:self.fail())['status'],'EARLY')
        self.now = 100
        self.assertEqual(self.poll(ready=lambda k:False)['status'],'WAITING')
        first = self.poll()
        self.assertEqual((first['status'],first['name'],first['passed']),('COMMITTED','a',9))
        with self.assertRaises(ValueError):
            self.poll()
        self.args['expected_tip'] = first['tip']
        client = self.track.client(self.enc,expected_id=first['tip'])
        self.now = 150
        self.assertEqual(self.poll()['status'],'EARLY')
        with self.assertRaises(PermissionError):
            client.message([0,1],subject='expired')
        self.now = 200
        second = self.poll()
        self.assertEqual(second['name'],'b')
        self.assertEqual(self.poll(expected_tip=second['tip'])['status'],'COMPLETE')
        self.assertEqual(self.called,['a','b'])

    def test_closing_time_and_rollback(self):
        self.now = 199
        def readiness(name):
            self.now = 200
            return True
        self.assertEqual(self.poll(ready=readiness)['status'],'MISSED')
        self.now = 150
        self.assertEqual(self.poll()['status'],'CLOCK_FAULT')
        self.now = 250
        self.assertEqual(self.poll()['status'],'MISSED')
        self.assertFalse(self.called)

    def test_manifest_and_roster_pins(self):
        invalid = deepcopy(self.windows)
        invalid[1]['opens'] = 199
        with self.assertRaises(ValueError):
            commit(self.plan,invalid,expected_plan=self.track.plan_id)
        self.now = 101
        self.assertEqual(self.poll(keys=lambda k:reversed(self.keys(k)))['status'],'INTERRUPTED')
        self.assertFalse(self.called)
        self.manifest['windows'][0]['deadline'] += 1
        with self.assertRaises(ValueError):
            self.poll()

    def test_interrupted_reader_stays_blocked(self):
        self.now = 120
        def failed(name):
            self.called.append(name)
            raise OSError('private message')
        result = self.poll(rows=failed)
        self.assertTrue(result['human_review'])
        self.assertNotIn('private message',str(result))
        self.assertEqual(self.track.status()['state'],'CHECKING')
        self.assertEqual(self.poll()['status'],'INTERRUPTED')
        self.assertEqual(self.called,['a'])
