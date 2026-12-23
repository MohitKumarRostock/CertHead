"""Regression tests against the one released field history. No live authority."""
from copy import deepcopy
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from certhead.review20 import verify,viewer,asset,summarize,_journal,ROOT
from certhead.core import _digest
from certhead.audit20 import check
PIN='3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29'

class BorneReplay(TestCase):
    @classmethod
    def setUpClass(cls):
        with patch('certhead.review20.Archive',side_effect=AssertionError),patch(
              'certhead.operations_math.emit',side_effect=AssertionError):
            cls.d=verify(expected_id=PIN)
        cls.t=cls.d['history']
        cls.spec=cls.d['protocol']['spec']
        cls.log=cls.d['receipts']
    def test_design(self):
        d=self.d
        self.assertEqual(_digest({k:v for k,v in d.items() if k!='evidence_id'}),PIN)
        self.assertFalse(d['deployable'])
        self.assertEqual(d['replay_privacy_spend'],0)
        self.assertEqual(d['summary']['profile'],'24/25')
        self.assertEqual(d['summary']['assessed'],258392)
        self.assertEqual(d['summary']['reports'],60)
        self.assertEqual(d['summary']['held_over_passes'],4)
        self.assertEqual([v['action'] for v in self.t['events']],['CERTIFY','RENEW','REPLACE','RENEW','RENEW'])
        self.assertEqual(self.t['events'][1]['pending'],0)
        for v in self.t['events']:
            self.assertEqual(v['reports'][6]['passed'],9)
            for r in v['reports']:
                k=r['certificates']
                self.assertEqual(len(k),9)
                self.assertEqual([k[a]['upper'] for a in ('central','local')],['1','2'])
                self.assertEqual([k[a]['delta'] for a in ('central','local')],['0','0'])
    def test_gap(self):
        m=self.d['summary']
        self.assertEqual(m['counts'],dict(ACTIVE=1525,PENDING=370,EXPIRED=36))
        self.assertEqual(m['journal_entries'],3461)
        self.assertEqual(m['post_initial'],1561)
        self.assertEqual(m['flags'],377)
        a,b=self.log['decisions'][1:3]
        self.assertEqual(b['decided']-a['expires'],9*86400)
        for r in self.log['requests']:
            if r['state']=='ACTIVE':
                self.assertEqual(r['joined']-r['at'],172800)
            else:
                self.assertIsNone(r['symbol'])
                self.assertIsNone(r['joined'])
    def test_bad_receipt(self):
        bad=deepcopy(self.log)
        q=next(x for x in bad['requests'] if x['state']=='ACTIVE')
        q['joined']=q['at']-1
        with self.assertRaises(ValueError):check(self.t,self.spec,bad)
        q['joined']=q['at']+172800
        q['symbol']=(q['symbol']+1)%3
        with self.assertRaises(ValueError):_journal(self.spec,bad,(ROOT/'journal.txt').read_text())
    def test_historical_display(self):
        served=viewer(self.d,standalone=False)
        offline=viewer(self.d)
        self.assertNotIn('__BORNE_JSON__',offline)
        self.assertIn(PIN,offline)
        for k in ('js','css'):
            self.assertIn(asset(k).decode(),offline)
            self.assertIn('/borne20.'+k,served)
