"""Synthetic tests for persistent renewal, input reservations and fail-closed reads."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from certhead.adapters import IdentityEncoder
from certhead.core import _digest
from certhead.ledger import BudgetExceeded, PrivacyLedger
from certhead.operations18 import design_operations
from certhead.renewal19 import Renewal, schedule, verify_renewal


def keys(role, n=5000):
    return tuple(f'guard-{role}-{i}' for i in range(n))


def rows(ids):
    # An uninformative incumbent and an informative binary score.
    for i, key in enumerate(ids):
        yield key, ((i // 2) % 2, i % 2), (25, 75)[i % 2]


class RenewalGuards(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'authority.sqlite'
        self.out = Path(tmp.name) / 'trial'
        self.ledger = PrivacyLedger(self.path)
        self.encoder = IdentityEncoder('guard-synthetic-19')
        self.now = 1000
        # No protected rows participate. Pin the simulated clock and perturbations.
        for stub in (patch('certhead.renewal19._now', side_effect=lambda: self.now),
                     patch('certhead.operations_math.laplace_noise', return_value=0),
                     patch('certhead.upgrade_math.laplace_noise', return_value=0)):
            stub.start()
            self.addCleanup(stub.stop)
        self.ref, self.screen, self.train = keys('ref', 120), keys('s', 2000), keys('t', 256)
        policy = dict(miss='3', false_alarm='1', review='1/10', capacity='3/5')
        design = design_operations(self.encoder, lambda: rows(self.ref), name='Artificial',
                                   unit='kg', lower=0, upper=100, ambient=1, score_index=1,
                                   cuts=[0.5], policy=policy, n_screen=len(self.screen),
                                   n_train=len(self.train), n_test=5000)
        periods = [dict(name=k, n=5000, policy=policy) for k in ('a', 'b')]
        self.plan = schedule(design, periods, ttl_seconds=10)
        self.pin = _digest(self.plan)
        self.track = Renewal.start(
            self.encoder, self.plan, lambda: rows(self.screen), lambda: rows(self.train),
            reference_keys=self.ref, screen_keys=self.screen, train_keys=self.train,
            ledger=self.ledger, cohort='guard-run', out=self.out,
            expected_id=self.pin, disjoint=True)
        self.assertEqual(self.track.status()['state'], 'PENDING')

    def resume(self):
        return Renewal.resume(out=self.out, ledger=PrivacyLedger(self.path, create=False),
                              plan_id=self.pin)

    def observe(self, role, track=None):
        ids = keys(role)
        event = (track or self.track).observe(self.encoder, lambda: rows(ids), name=role, keys=ids)
        self.assertEqual(event['state'], 'ACTIVE')
        return event['event_id']

    def test_resumed_authority_invalidates_every_earlier_client(self):
        with self.assertRaises(PermissionError):
            self.track.client(self.encoder, expected_id=self.track.status()['tip'])
        first = self.observe('a')
        client = self.track.client(self.encoder, expected_id=first)
        self.assertIn(client.message((0, 1), subject='example-1'), (0, 1))
        resumed = self.resume()
        self.assertEqual(resumed.status()['tip'], first)
        second = self.observe('b', resumed)
        self.assertNotEqual(first, second)
        self.assertEqual(self.track.status()['tip'], second)
        with self.assertRaises(PermissionError):
            client.message((0, 1), subject='stale')
        self.assertIsNone(self.ledger.balance('query', 'stale'))
        with self.assertRaises(PermissionError):
            self.track.client(self.encoder, expected_id=first)
        latest = self.resume().client(self.encoder, expected_id=second)
        with self.assertRaises(BudgetExceeded):
            latest.message((0, 1), subject='example-1')
        self.assertIn(latest.message((1, 1), subject='example-2'), (0, 1))
        self.assertEqual(self.ledger.status()['queries']['reservations'], 2)
        self.assertEqual(self.ledger.status()['training']['reservations'], 1)
        with self.assertRaises(PermissionError):
            self.track.observe(self.encoder, self.fail, name='c', keys=keys('c'))

    def test_expiry_before_and_during_a_message(self):
        first = self.observe('a')
        client = self.track.client(self.encoder, expected_id=first)
        self.now = 1009
        self.assertEqual(self.resume().status()['state'], 'ACTIVE')

        def expire(*args):
            self.now = 1010
            return 1

        # The reservation is final even if the authorization expires mid-draw.
        with patch('certhead.operations18.randomize', side_effect=expire), \
                self.assertRaises(PermissionError):
            client.message((0, 1), subject='interrupted')
        self.assertEqual(self.ledger.balance('query', 'interrupted')['remaining'], '1')
        resumed = self.resume()
        self.assertEqual(resumed.status()['state'], 'EXPIRED')
        with self.assertRaises(PermissionError):
            resumed.client(self.encoder, expected_id=first)
        with self.assertRaises(PermissionError):
            client.message((0, 1), subject='too-late')
        self.assertIsNone(self.ledger.balance('query', 'too-late'))
        # An expired prediction window does not consume the next assessment.
        second = self.observe('b', resumed)
        self.assertEqual(self.resume().status()['expires'], 1020)
        self.assertIn(resumed.client(self.encoder, expected_id=second).message(
            (0, 1), subject='fresh'), (0, 1))

    def test_advance_during_message_blocks_release_after_reservation(self):
        first = self.observe('a')
        old = self.track.client(self.encoder, expected_id=first)
        other = self.resume()

        def advance(*args):
            self.observe('b', other)
            return 1

        with patch('certhead.operations18.randomize', side_effect=advance), \
                self.assertRaises(PermissionError):
            old.message((0, 1), subject='advanced')
        self.assertEqual(self.ledger.status()['queries']['reservations'], 1)
        self.assertEqual(self.resume().status()['batch'], 2)

    def test_preflight_refuses_overlaps_and_out_of_order_without_reading(self):
        ids = keys('a')
        with self.assertRaises(ValueError):
            self.track.observe(self.encoder, self.fail, name='b', keys=keys('b'))
        with self.assertRaises(ValueError):
            self.track.observe(self.encoder, self.fail, name='a', keys=(ids[1],) + ids[1:])
        for group in (self.ref, self.screen, self.train):
            with self.assertRaises(BudgetExceeded):
                self.track.observe(self.encoder, self.fail, name='a', keys=ids[:-1] + group[:1])
        self.assertFalse((self.out/'period-01').exists())
        self.observe('a')
        with self.assertRaises(BudgetExceeded):
            self.resume().observe(self.encoder, self.fail, name='b', keys=ids)
        self.assertEqual(self.track.status()['state'], 'ACTIVE')
        self.observe('b')

    def test_read_interruption_freezes_authority_and_old_client(self):
        first = self.observe('a')
        old = self.track.client(self.encoder, expected_id=first)
        ids = keys('b')

        def truncated():
            self.assertEqual(self.track.status()['state'], 'CHECKING')
            with self.assertRaises(PermissionError):
                old.message((0, 1), subject='mid-read')
            return rows(ids[:2])

        with self.assertRaises(ValueError):
            self.track.observe(self.encoder, truncated, name='b', keys=ids)
        self.assertTrue((self.out/'period-02'/'started.json').exists())
        self.assertFalse((self.out/'period-02'/'assessment.json').exists())
        self.assertEqual(self.track.status()['state'], 'CHECKING')
        with self.assertRaises(PermissionError):
            old.message((0, 1), subject='after-interruption')
        with self.assertRaises(PermissionError):
            self.resume()
        with self.assertRaises(PermissionError):
            self.track.observe(self.encoder, self.fail, name='b', keys=ids)
        self.assertEqual(self.ledger.status()['queries']['reservations'], 0)

    def test_wrong_measurement_order_after_open_blocks_retry(self):
        ids = keys('a')
        with self.assertRaisesRegex(ValueError, 'registered order'):
            self.track.observe(self.encoder, lambda: rows(ids[::-1]), name='a', keys=ids)
        self.assertEqual(self.track.status()['state'], 'CHECKING')
        with self.assertRaises(PermissionError):
            self.resume()

    def test_tampering_detected_on_warm_and_cold_history_and_export(self):
        first = self.observe('a')
        portable = self.out.parent/'portable.json'
        self.track.export(portable, expected_id=first)
        verified = verify_renewal(portable, expected_id=first)
        self.assertEqual(verified['tip'], first)
        with self.assertRaises(ValueError):
            verify_renewal(portable, expected_id='0'*64)
        event_path = self.out/'period-01'/'event.json'
        event = json.loads(event_path.read_text())
        event['reports'][1]['certificates']['central']['limit'] = '2'
        event_path.write_text(json.dumps(event))
        for check in (self.track.history, self.resume,
                      lambda: self.track.client(self.encoder, expected_id=first)):
            with self.assertRaises(ValueError):
                check()
        verified['events'][0]['action'] = 'RENEW'
        portable.write_text(json.dumps(verified))
        with self.assertRaises(ValueError):
            verify_renewal(portable, expected_id=first)
