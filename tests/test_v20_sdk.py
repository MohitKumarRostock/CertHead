"""Synthetic tasks and a short-lived IPv4 loopback listener only."""
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from http.client import HTTPConnection
from io import StringIO
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase
from unittest.mock import patch

from certhead import BudgetExceeded, IdentityEncoder, PrivacyLedger, Renewal
from certhead.sdk20 import Inference, Task, loopback


class SDKTests(TestCase):
    n = 14000

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = PrivacyLedger(self.root/'tmp.sqlite')
        self.encoder = IdentityEncoder('fixture-20')
        for module in ('upgrade_math','operations_math'):
            p = patch('certhead.'+module+'.laplace_noise',return_value=0)
            p.start()
            self.addCleanup(p.stop)

    def keys(self,role):
        return [role+str(i) for i in range(self.n)]

    def task(self, kind='binary', reference=None, **opts):
        p = dict(miss='3',false_alarm='1',review='1/10',capacity='9/20')
        periods = [dict(name='first',n=self.n,policy=p),
                   dict(name='next',n=self.n,policy=dict(p,capacity='1/10'))]
        ref = reference or self.rows('ref',kind)
        return Task.design(self.encoder,ref,name='demo',kind=kind,ambient=1,
                           score_index=1,cuts=[0.5],n_screen=self.n,n_train=self.n,
                           periods=periods, ttl_seconds=3600, **opts)

    def rows(self, role, kind='binary'):
        def emit():
            for i in range(1000 if role=='ref' else self.n):
                b = int(i%5==0)
                yield role+str(i), (i%7,b), b if kind=='binary' else 2+6*b
        return emit

    def activate(self,kind='binary'):
        task = self.task(kind, **(dict(lower=0,upper=10,unit='kg') if kind=='regression' else {}))
        args = dict(screen_keys=self.keys('s'),train_keys=self.keys('t'),ledger=self.db,
                    cohort='example',out=self.root/'track',expected_id=task.plan_id,disjoint=True)
        track = task.start(self.rows('ref',kind),self.rows('s',kind),self.rows('t',kind),**args)
        self.assertIsInstance(track,Renewal)
        with self.assertRaises(PermissionError):
            task.inference(track,expected_id=track.status()['tip'])
        first = task.observe(track,self.rows('first',kind),keys=self.keys('first'),
                             name='first',expected_id=track.status()['tip'])
        self.assertEqual(first['passed'],9)
        return task, track, task.inference(track,expected_id=first['event_id'])

    def test_invalid_labels_settings_and_pins(self):
        with self.assertRaises(ValueError):
            self.task('regression')
        with self.assertRaises(ValueError):
            self.task('binary',lower=0)
        for bad in (-1,0.5,2,True,'0.001'):
            with self.assertRaises(ValueError):
                self.task(reference=lambda: iter([('malformed',[2,1],bad)]))
        t = self.task()
        copied = t.plan
        copied['design']['task_kind'] = 'regression'
        self.assertEqual(t.plan['design']['task_kind'],'binary')
        with self.assertRaises(ValueError):
            Task(self.encoder,copied,expected_id=t.plan_id)
        restored = Task(self.encoder,t.plan,expected_id=t.plan_id)
        self.assertEqual(restored.plan_id,t.plan_id)
        with self.assertRaises(ValueError):
            Task(IdentityEncoder('other'),t.plan,expected_id=t.plan_id)

    def test_regression_query_and_expiry(self):
        _,track,api = self.activate('regression')
        msg = api.message([0,1],subject='one')
        self.assertEqual(api.decoder.threshold,5)
        self.assertEqual(api.decoder.decode(msg),api.decode(msg))
        with self.assertRaises(BudgetExceeded):
            api.message([0,1],subject='one')
        with patch.object(Renewal,'_now',return_value=track.status()['expires']):
            with self.assertRaises(PermissionError):
                api.message([0,1],subject='two')
            with self.assertRaises(PermissionError):
                api.decode(msg)
        self.assertEqual(self.db.status()['queries']['subjects'],1)

    def test_binary_suspension_and_stale_tip(self):
        task,track,api = self.activate()
        d = api.decoder
        self.assertEqual(d.threshold,Fraction(1,2))
        for value in d.scores:
            self.assertTrue(0 <= value <= 1)
        with self.assertRaises(ValueError):
            task.observe(track,lambda: self.fail('stale read'),name='next',
                         keys=self.keys('next'),expected_id='stale')
        event = task.observe(track,self.rows('next'),name='next',
                             keys=self.keys('next'),expected_id=track.status()['tip'])
        self.assertEqual(event['state'],'SUSPENDED')
        with self.assertRaises(PermissionError):
            api.message([0,1],subject='suspended')
        with self.assertRaises(PermissionError):
            Inference(track,self.encoder,expected_id=event['event_id'])

    def test_invalid_protected_label_does_not_activate(self):
        task,track,api = self.activate()
        with self.assertRaises(ValueError):
            task.observe(track,lambda: iter([('next0',[0,1],'0.9')]),
                         name='next',keys=self.keys('next'),expected_id=track.status()['tip'])
        self.assertEqual(track.status()['state'],'CHECKING')
        with self.assertRaises(PermissionError):
            api.message([0,1],subject='blocked')

    def test_loopback_only_single_private_symbol(self):
        _,track,api = self.activate()
        token = token_hex(32)
        with self.assertRaises(ValueError):
            loopback(api,token='short')
        with self.assertRaises(TypeError):
            loopback(api,token=token,host='0.0.0.0')
        output = StringIO()
        with loopback(api,token=token) as srv, redirect_stderr(output), redirect_stdout(output):
            self.assertEqual(srv.server_address[0],'127.0.0.1')
            t = Thread(target=srv.serve_forever,kwargs=dict(poll_interval=0.03),daemon=True)
            t.start()
            def send(body=b'{"subject":"private-id","input":[2,1]}', *, path='/message', method='POST', headers=None):
                conn = HTTPConnection('127.0.0.1',srv.server_port,timeout=5)
                try:
                    h = {'Authorization':'Bearer '+token,'Content-Type':'application/json'}
                    h.update(headers or {})
                    conn.request(method,path,body,headers=h)
                    res = conn.getresponse()
                    self.assertEqual(res.getheader('Cache-Control'),'no-store')
                    return res.status,res.read()
                finally:
                    conn.close()
            try:
                for kwargs in (dict(method='GET'),dict(path='/message?x=private'),
                               dict(headers={'Origin':'https://example.test'}),
                               dict(headers={'Authorization':'Bearer wrong'}),
                               dict(headers={'Host':'wrong'}),
                               dict(headers={'Content-Type':'text/plain'}),
                               dict(headers={'X-Forwarded-For':'127.0.0.1'}),
                               dict(body=b'{"subject":"s","subject":"s","input":[2,1]}'),
                               dict(body=b'{"subject":"s","input":[NaN]}'),
                               dict(body=b'{"subject":"s","input":["2",1]}')):
                    self.assertEqual(send(**kwargs),(403,b''))
                self.assertEqual(self.db.status()['queries']['reservations'],0)
                status,body = send()
                self.assertEqual(status,200)
                self.assertIn(body,(b'0',b'1'))
                self.assertEqual(api.decode(json.loads(body)).flag,body==b'1')
                self.assertEqual(send(),(403,b''))
                with patch.object(Renewal,'_now',return_value=track.status()['expires']):
                    self.assertEqual(send(b'{"subject":"new","input":[2,1]}'),(403,b''))
                self.assertEqual(self.db.status()['queries']['reservations'],1)
            finally:
                srv.shutdown()
                t.join(timeout=3)
        self.assertEqual(output.getvalue(),'')
