"""Durable expiry under simulated clocks, on isolated synthetic cohorts only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from certhead import Renewal, renewal_schedule, verify_renewal
from certhead.adapters import IdentityEncoder
from certhead.core import _digest
from certhead.ledger import BudgetExceeded, PrivacyLedger
from certhead.operations18 import design_operations
from certhead.renewal19 import Renewal as Legacy


def keys(role, n=5000):
    return tuple(f'clock-test-{role}-{i}' for i in range(n))


def rows(ids):
    for i, key in enumerate(ids):
        yield key, ((i // 2) % 2, i % 2), (25, 75)[i % 2]


class DurableClock(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'isolated.sqlite'
        self.out = Path(tmp.name)/'trial'
        self.ledger = PrivacyLedger(self.path)
        self.encoder = IdentityEncoder('artificial-clock')
        self.now = 1000

        class Virtual(Renewal):
            @staticmethod
            def _now():
                return self.now

        self.cls = Virtual
        for stub in (patch('certhead.operations_math.laplace_noise', return_value=0),
                     patch('certhead.upgrade_math.laplace_noise', return_value=0)):
            stub.start()
            self.addCleanup(stub.stop)
        ref, screen, train = keys('ref', 120), keys('s', 2000), keys('t', 256)
        policy = dict(miss='3', false_alarm='1', review='1/10', capacity='3/5')
        design = design_operations(self.encoder, lambda: rows(ref), name='Artificial',
                                   unit='kg', lower=0, upper=100, ambient=1, score_index=1,
                                   cuts=[0.5], policy=policy, n_screen=len(screen),
                                   n_train=len(train), n_test=5000)
        periods = [dict(name=k, n=5000, policy=policy) for k in ('a', 'b', 'c')]
        plan = renewal_schedule(design, periods, ttl_seconds=10)
        self.pin = _digest(plan)
        self.track = Virtual.start(
            self.encoder, plan, lambda: rows(screen), lambda: rows(train),
            reference_keys=ref, screen_keys=screen, train_keys=train,
            ledger=self.ledger, cohort='clock-test', out=self.out,
            expected_id=self.pin, disjoint=True)
        self.assertEqual(self.track.status()['state'], 'PENDING')
        self.assertEqual(self.track.status()['high_water'], 1000)
        self.first = self.observe(self.track, 'a')
        self.old = self.track.client(self.encoder, expected_id=self.first)

    def observe(self, track, name):
        roster = keys(name)
        return track.observe(self.encoder, lambda: rows(roster), name=name, keys=roster)['event_id']

    def resume(self, cls=None):
        return (cls or self.cls).resume(out=self.out, ledger=PrivacyLedger(self.path, create=False),
                                        plan_id=self.pin)

    def blocked(self):
        with self.assertRaises(PermissionError):
            self.old.message((0, 1), subject='denied')
        with self.assertRaises(PermissionError):
            self.resume().client(self.encoder, expected_id=self.first)
        self.assertIsNone(self.ledger.balance('query', 'denied'))

    def test_exact_expiry_then_backward_jump_and_fresh_pass(self):
        self.now = 1009
        self.assertEqual(self.track.status()['state'], 'ACTIVE')
        self.now = 1010
        self.blocked()
        self.now = 1005
        restarted = self.resume()
        a = restarted.status()
        self.assertEqual((a['state'], a['expiry_reason'], a['high_water']),
                         ('EXPIRED', 'TTL', 1010))
        self.blocked()
        self.assertEqual(self.resume(Legacy).status()['state'], 'EXPIRED')
        # Reading evidence is allowed, even though live inference is disabled.
        path = self.out.parent/'snapshot.json'
        restarted.export(path, expected_id=self.first)
        self.assertEqual(verify_renewal(path, expected_id=self.first)['events'][0]['state'], 'ACTIVE')
        with self.assertRaises(PermissionError):
            restarted.observe(self.encoder, self.fail, name='b', keys=keys('b'))
        self.assertFalse((self.out/'period-02').exists())
        self.now = 1010
        self.blocked()
        second = self.observe(restarted, 'b')
        a = self.resume().status()
        self.assertEqual((a['state'], a['expiry_reason'], a['issued'], a['expires']),
                         ('ACTIVE', None, 1010, 1020))
        self.blocked()
        self.assertIn(self.track.client(self.encoder, expected_id=second).message(
            (1, 0), subject='new'), (0, 1))
        self.assertEqual(self.ledger.status()['training']['reservations'], 1)

    def test_rollback_inside_valid_interval_persists_across_open_handles(self):
        self.now = 1008
        self.assertEqual(self.resume().status()['high_water'], 1008)
        self.now = 1007
        with self.assertRaises(PermissionError):
            self.old.message((1, 0), subject='denied')
        self.now = 1009
        self.assertEqual(self.resume().status()['expiry_reason'], 'ROLLBACK')
        self.blocked()
        self.assertEqual(self.track.status()['high_water'], 1009)

    def test_mid_draw_rollback_consumes_charge_but_withholds_message(self):
        self.now = 1004
        def roll_back(*args):
            self.now = 1003
            return 0
        with patch('certhead.operations18.randomize', side_effect=roll_back), \
                self.assertRaises(PermissionError):
            self.old.message((0, 0), subject='in-flight')
        self.assertEqual(self.ledger.status()['queries']['reservations'], 1)
        self.now = 1006
        self.blocked()

    def test_intervening_clock_fault_during_assessment(self):
        ids = keys('b')
        observer = self.resume()
        self.now = 1004
        def read():
            self.now = 1002
            status = observer.status()
            self.assertEqual((status['state'], status['expiry_reason']), ('CHECKING', 'ROLLBACK'))
            self.now = 1006
            return rows(ids)
        event = self.track.observe(self.encoder, read, name='b', keys=ids)
        self.assertEqual(event['passed'], 9)
        self.assertEqual(self.resume().status()['state'], 'EXPIRED')
        with self.assertRaises(PermissionError):
            self.track.client(self.encoder, expected_id=event['event_id'])
        third = self.observe(observer, 'c')
        self.assertEqual(self.resume().status()['tip'], third)
        self.assertEqual(self.track.status()['state'], 'ACTIVE')

    def test_rejected_roster_does_not_undo_expiration(self):
        bad = keys('b')[:-1] + keys('a')[:1]
        with patch.object(self.cls, '_now', side_effect=[1009, 1010]), \
                self.assertRaises(BudgetExceeded):
            self.track.observe(self.encoder, self.fail, name='b', keys=bad)
        self.now = 1009
        self.assertEqual(self.resume().status()['expiry_reason'], 'TTL')
        self.blocked()
        self.now = 1011
        self.observe(self.track, 'b')

    def test_missing_legacy_clock_denies_inherited_authorization(self):
        # Simulate the only metadata absent on a pre-patch ACTIVE ledger.
        with self.ledger._transaction(write=True) as db:
            db.execute('DROP TABLE ch191_clocks')
        self.assertEqual(self.resume().status()['expiry_reason'], 'UNTRACKED')
        self.blocked()
        self.observe(self.track, 'b')
        self.assertEqual(self.resume().status()['state'], 'ACTIVE')
