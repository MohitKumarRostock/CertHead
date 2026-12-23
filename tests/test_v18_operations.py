"""Synthetic operational trials with isolated temporary privacy authorities."""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from certhead import operations18 as trial
from certhead.adapters import IdentityEncoder
from certhead.core import _digest
from certhead.ledger import BudgetExceeded, PrivacyLedger


class OperationsTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.encoder = IdentityEncoder('synthetic-operations')
        sizes = dict(reference=120, screen=2000, train=256, test=5000)
        cls.keys = {r: tuple(f'{r}-{j}' for j in range(n)) for r, n in sizes.items()}

    @classmethod
    def rows(cls, role):
        # Balanced events, an uninformative ambient prefix and a useful score.
        for j, key in enumerate(cls.keys[role]):
            yield key, ((j//2) % 2, j % 2), 25 + 50*(j % 2)

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root/'run'
        self.ledger = PrivacyLedger(self.root/'synthetic.sqlite')
        self.plan = trial.design_operations(
            self.encoder, lambda: self.rows('reference'), name='Synthetic', unit='kWh',
            lower=0, upper=100, ambient=1, score_index=1, cuts=[0.5],
            policy=dict(miss=3, false_alarm=1, review='1/10', capacity='2/5'),
            **{'n_'+k: len(self.keys[k]) for k in ('screen', 'train', 'test')})
        self.params = {k+'_keys': v for k, v in self.keys.items()}
        self.params.update(ledger=self.ledger, disjoint=True, cohort='synthetic',
                           out=self.out, expected_id=_digest(self.plan))
        for module in (trial.um, trial.ops):
            noise = patch.object(module, 'laplace_noise', return_value=0)
            noise.start()
            self.addCleanup(noise.stop)

    def run_trial(self, screen, training, assessment, **overrides):
        return trial.run_operations(self.encoder, self.plan, screen, training, assessment,
                                    **dict(self.params, **overrides))

    def test_halt_and_refuse_screen_reuse(self):
        def neutral():
            return ((key, (0, 0), 50) for key in self.keys['screen'])
        result = self.run_trial(neutral, self.fail, self.fail)
        self.assertEqual(result.gate['action'], 'INCONCLUSIVE')
        self.assertEqual(result.report['assessed'], 0)
        self.assertIsNone(result.model)
        for item in ('training', 'models', 'lock', 'assessment_started', 'assessment'):
            self.assertFalse((self.out/(item+'.json')).exists())
        self.assertEqual(self.ledger.balance('training', 'synthetic')['spent'], '1')
        with self.assertRaisesRegex(ValueError, 'Cohort already registered'):
            self.run_trial(self.fail, self.fail, self.fail, out=self.root/'retry')
        with self.assertRaises(BudgetExceeded):
            self.run_trial(self.fail, self.fail, self.fail, cohort='other', out=self.root/'other')
        self.assertEqual(self.ledger.status()['training']['reservations'], 1)

    def test_refuse_invalid_rosters_and_design_before_spend(self):
        mixed = self.keys['test'][:-1] + self.keys['train'][:1]
        for change in (dict(test_keys=mixed), dict(disjoint=False), dict(expected_id='wrong')):
            with self.subTest(field=next(iter(change))), self.assertRaises(ValueError):
                self.run_trial(self.fail, self.fail, self.fail, **change)
        self.plan['requirements']['capacity'] = '1'
        with self.assertRaisesRegex(ValueError, 'registered profile'):
            self.run_trial(self.fail, self.fail, self.fail, expected_id=_digest(self.plan))
        self.assertFalse(self.out.exists())
        self.assertEqual(self.ledger.status()['training']['reservations'], 0)

    def test_conflicting_prior_record_prevents_fitting(self):
        with self.assertRaises(BudgetExceeded):
            self.run_trial(lambda: self.rows('screen'), self.fail, self.fail,
                           prior_keys=self.keys['test'][:1])
        self.assertTrue((self.out/'gate.json').is_file())
        self.assertFalse((self.out/'training.json').exists())

    def test_capacity_failure_withholds_client_and_binds_candidates(self):
        calls = []

        def open_role(role):
            calls.append(role)
            if role == 'test':
                lock = json.loads((self.out/'lock.json').read_text())
                marker = json.loads((self.out/'assessment_started.json').read_text())
                self.assertEqual(marker, dict(lock_id=lock['lock_id']))
                self.assertTrue((self.out/'models.json').is_file())
            return self.rows(role)

        result = self.run_trial(*(lambda r=r: open_role(r) for r in ('screen', 'train', 'test')))
        self.assertEqual(calls, ['screen', 'train', 'test'])
        self.assertEqual(result.choice, dict(index=None, eligible=[], action='RETAIN'))
        self.assertIsNone(result.model)
        self.assertFalse(result.report['all_nine'])
        self.assertTrue(any(r['passed'] == 8 for r in result.reports))
        for report in result.reports:
            self.assertEqual(report['certificates']['capacity']['status'], 'REJECTED')
        release_id = result.report['release_id']
        with self.assertRaises(PermissionError):
            result.client(self.encoder, ledger=self.ledger, expected_id=release_id)
        changed = deepcopy(result)
        changed.models[0]['ticks'][0] += 1
        with self.assertRaisesRegex(ValueError, 'candidate fits'):
            changed.verify(release_id)
        (self.out/'assessment_started.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'pre-read marker'):
            trial.verify_operations(self.out, expected_id=release_id)
