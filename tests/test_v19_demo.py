"""Regression fixture for the complete synthetic replacement walkthrough."""
from pathlib import Path
from fractions import Fraction as F
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from certhead import operations_math, upgrade_math
from certhead.ledger import PrivacyLedger
from examples.renewal19_demo import demonstrate


class RenewalWalkthrough(TestCase):
    def test_propose_confirm_suspend_and_recover(self):
        # Zero perturbations make this artificial fixture deterministic.
        # The runnable demo itself always uses normal privacy mechanisms.
        with TemporaryDirectory() as directory, \
                patch.object(operations_math, 'laplace_noise', return_value=0), \
                patch.object(upgrade_math, 'laplace_noise', return_value=0):
            root = Path(directory)
            log = []
            replay = demonstrate(root, log.append)
            events = replay['events']
            self.assertEqual([e['action'] for e in events],
                             ['CERTIFY', 'RENEW', 'REPLACE', 'SUSPEND', 'RECERTIFY'])
            self.assertEqual(events[0]['focus'], 0)
            self.assertEqual(events[1]['pending'], 6)
            self.assertEqual(events[1]['focus'], 0)
            self.assertEqual(events[2]['focus'], 6)
            self.assertIsNone(events[2]['pending'])
            for i in (1, 2):
                change = next(x for x in events[i]['comparisons'] if x['index'] == 6)
                self.assertTrue(change['positive'])
                self.assertGreater(F(change['gain']['lower']), F(1, 1000))
            self.assertEqual(events[3]['reports'][6]['certificates']['capacity']['status'],
                             'REJECTED')
            self.assertEqual(events[4]['focus'], 6)
            for i in (0, 1, 2, 4):
                e = events[i]
                self.assertEqual(e['state'], 'ACTIVE')
                self.assertEqual(e['reports'][e['focus']]['passed'], 9)
            self.assertTrue(any('original authorization' in line for line in log))
            self.assertTrue(any('blocked' in line for line in log))
            ledger = PrivacyLedger(root/'synthetic.sqlite', create=False)
            self.assertEqual(ledger.status()['queries']['reservations'], 1)
