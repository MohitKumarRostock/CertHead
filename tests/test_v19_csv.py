"""Temporary, synthetic-only checks for the renewal command line."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from certhead import renewal_csv as app
from certhead.ledger import PrivacyLedger


def call(*args):
    output = StringIO()
    with redirect_stdout(output), redirect_stderr(StringIO()):
        app.main([str(x) for x in args])
    return json.loads(output.getvalue())


class RenewalCSV(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root/'toy'
        self.design = self.root/'directory'
        self.track = self.root/'track'
        self.ledger = self.root/'ledger.sqlite'

    def test_names_and_symlinks(self):
        for names in [('p1','P1'),('train',),('..',),('a.csv',),('x/y',),
                      ('x\\y',),('/outside',),('COM1',),('CON',),('x:y',)]:
            with self.assertRaises(ValueError):
                app._names([dict(name=x) for x in names])
        app._names([dict(name='A-2026_01')])
        src = self.root/'a.csv'
        src.touch()
        try:
            (self.root/'b.csv').symlink_to(src)
        except OSError:
            self.skipTest('Local symlinks unavailable')
        with self.assertRaises(ValueError):
            app._input(self.root, 'b', '.csv')

    def test_reserved_encoders(self):
        for name in ('metropt3-current-v1-abc', 'wind-t1-same-time-test'):
            with self.assertRaises(ValueError):
                app._encoder(dict(encoder_id=name))

    @patch('certhead.upgrade_math.laplace_noise', return_value=0)
    @patch('certhead.operations_math.laplace_noise', return_value=0)
    def test_lifecycle(self, *_):
        call('demo', self.data)
        # Design needs no protected files and start needs no period observations.
        periods = self.root/'cohorts'
        periods.mkdir()
        for path in self.data.glob('p*.*'):
            path.rename(periods/path.name)
        plan = call('design',self.data/'config.json','--data',self.data,'--out',self.design)['plan_id']
        auth = PrivacyLedger(self.ledger)
        opts = ('--ledger',self.ledger,'--id',plan)
        start = call('start',self.design,*opts,'--out',self.track,'--data',self.data,
                     '--cohort','fake','--disjoint')
        self.assertEqual(start['state'],'PENDING')
        self.assertEqual(start['next_period'],'p1')
        self.assertEqual(auth.status()['training']['reservations'],1)
        tip = start['tip']
        def live(cmd,*args):
            return call(cmd,self.track,*opts,'--tip',tip,*args)
        msg = ('message','--request',self.data/'request.json')
        with self.assertRaises(SystemExit):
            live(*msg)
        with self.assertRaises(SystemExit):
            live('observe','--name','p2','--data',periods)
        with self.assertRaises(SystemExit):
            live('observe','--name','../p1','--data',periods)
        self.assertEqual(live('status')['state'],'PENDING')
        for i, action in enumerate(('CERTIFY','RENEW','SUSPEND','RECERTIFY','RENEW'),1):
            prev = tip
            event = live('observe','--name',f'p{i}','--data',periods)
            tip = event['tip']
            self.assertNotEqual(tip,prev)
            self.assertEqual(event['action'],action)
            self.assertFalse(event['deployable'])
            if i==1:
                with self.assertRaises(SystemExit):
                    call('observe',self.track,*opts,'--tip',prev,'--data',periods,'--name','p2')
                bit = live(*msg)
                answer = live('decode','--index',bit)
                self.assertEqual(answer['unit'],'kg')
                self.assertEqual(answer['review'],bit==1)
                with self.assertRaises(SystemExit):
                    live(*msg)
            if i==3:
                self.assertEqual(event['certificates']['capacity']['status'],'REJECTED')
                with self.assertRaises(SystemExit):
                    live('decode','--index',0)
        self.assertTrue(event['complete'])
        self.assertEqual(event['passed'],9)
        self.assertEqual(auth.status()['queries']['reservations'],1)
        snapshot = self.root/'history.json'
        live('export','--out',snapshot)
        archived = call('verify',snapshot,'--id',plan,'--tip',tip)
        self.assertIsNone(archived['state'])
        self.assertEqual(archived['recorded_state'],'ACTIVE')
        with self.assertRaises(SystemExit):
            call('verify',snapshot,'--id','0'*64,'--tip',tip)
        with self.assertRaises(SystemExit):
            live('observe','--name','p5','--data',periods)
        with patch('certhead.renewal19._now',return_value=event['expires']):
            self.assertEqual(live('status')['state'],'EXPIRED')
            with self.assertRaises(SystemExit):
                live('decode','--index',0)
