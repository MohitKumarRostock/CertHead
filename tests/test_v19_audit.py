"""Independent lifecycle checks on fabricated integer tables only."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from math import comb, factorial
from unittest import TestCase

from certhead import audit19 as audit


S = 419 * 16000**2


def fixture():
    c = dict(leaves=2, n_train=40000, n_test=10000, n_screen=10000, gamma='1/20',
             grid=20, Q=16000, ratio='369/50', incumbent=dict(ticks=[9, 11]),
             policy=dict(miss='5', false_alarm='1', review='1/4', capacity='3/5'))
    c['calibration'] = dict(screen_coordinates=10, train_coordinates=8, test_coordinates=12,
                            radius=24*S, coverage='24/25', family_size=12831,
                            screen_sensitivity=3*S, train_sensitivity=2*S, test_sensitivity=3*S)
    public = dict(n=8, C=None, I=None, pairs=[[4*S, 0, 0, 0], [0, 0, 0, 4*S]])
    training = dict(n=40000, C=None, I=None,
                    pairs=[[0, 20000*S, -S, 0], [0, 0, 20000*S, -2*S]])
    obs = dict(n=10000, I=25*S, C=625*S, J=[0, 0],
               pairs=[[2500*S, 2500*S, 0, 0], [0, 0, 2500*S, 2500*S]])
    models = [dict(k=2, ticks=[6, 14], assignment=[0, 1]),
              dict(k=2, ticks=[9, 10], assignment=[1, 0])]
    reports = [audit._report(obs, m, [9, 11], audit._profile(c)) for m in models]
    choice = dict(index=0, eligible=[0], action='SHADOW_REVIEW')
    return c, public, training, obs, models, reports, choice


class LifecycleAudit(TestCase):
    def test_profile_for_every_supported_partition(self):
        c = fixture()[0]
        exp8 = sum(F(8**k, factorial(k)) for k in range(20))
        for L in (2, 3, 4):
            c['leaves'] = L
            c['calibration'].update(
                screen_coordinates=4*L+2, train_coordinates=4*L, test_coordinates=4*L+4,
                family_size=sum(comb(21, k) * k**L for k in range(1, 4)))
            audit._profile(c)
            self.assertGreater(1 - (4*L + 2 + 5*(4*L + 4)) / exp8, F(24, 25))
        self.assertLess(1 - (18 + 6*20) / exp8, F(24, 25))
        c['leaves'] = 5
        with self.assertRaises(ValueError):
            audit._profile(c)

    def test_screen_pinned_fractions_and_status(self):
        c, _, _, s, *_ = fixture()
        del s['J']
        gate = dict(action='PROCEED', family_size=12831,
                    baseline=dict(lower='61580801/1024000000', upper='71539199/1024000000'),
                    gain=dict(lower='28764673/838000000', upper='7010211/167600000'),
                    margin=dict(lower='266634795939/8581120000000', upper='331060978781/8581120000000'))
        self.assertEqual(audit.screen(c, s, gate)['replay_privacy_spend'], 0)
        for changed in (dict(gate, action='RETAIN'), dict(gate, family_size=12830),
                        dict(gate, gain=dict(gate['gain'], lower='0'))):
            with self.assertRaises(ValueError):
                audit.screen(c, s, changed)
        s['C'] = -24*S-1
        blank = dict(lower=None, upper=None)
        gate.update(action='INCONCLUSIVE', baseline=blank, gain=blank, margin=blank)
        self.assertTrue(audit.screen(c, s, gate)['checked'])

    def test_fixed_transcript(self):
        args = fixture()
        prior = deepcopy(args)
        self.assertEqual(audit.check(*args), dict(checked=True, candidates=2, replay_privacy_spend=0))
        self.assertEqual(prior, args)
        good, bad = args[5]
        self.assertEqual((good['passed'], bad['passed']), (9, 4))
        self.assertEqual(good['operating']['saving'],
                         dict(lower='563673/523750', upper='249777/209500'))
        self.assertEqual(good['operating']['workload'],
                         dict(lower='259961/523750', upper='263789/523750'))
        self.assertEqual(good['certificates']['risk']['upper'], '2632225401/85811200000')

    def test_reject_changes_to_uniform_profile_and_period(self):
        original = fixture()
        for path, value in (
            ((0, 'policy', 'miss'), '2'), ((0, 'policy', 'capacity'), '1/3'),
            ((0, 'calibration', 'radius'), 21*S), ((0, 'calibration', 'coverage'), '489/500'),
            ((0, 'calibration', 'test_sensitivity'), 2*S), ((0, 'ratio'), '739/100'),
            ((0, 'n_test'), 9999), ((0, 'incumbent', 'ticks'), [4, 11]),
            ((1, 'pairs', 0, 0), 0), ((2, 'pairs', 1, 2), 0),
            ((3, 'J'), [True, 0]), ((3, 'J', 0), S), ((3, 'C'), -25*S),
            ((4, 1, 'assignment'), [0, 1]), ((4, 1, 'ticks'), [8, 11]),
            ((5, 0, 'coverage'), '49/50'), ((5, 1, 'operating', 'fn', 'upper'), '0'),
            ((5, 0, 'certificates', 'capacity', 'status'), 'REJECTED'),
            ((5, 1, 'certificates', 'local', 'ratio'), '7'),
            ((5, 1, 'certificates', 'central', 'delta'), '0.0001'),
            ((5, 1, 'all_seven'), True), ((5, 0, 'action'), 'RETAIN'),
            ((5, 1, 'deployable'), True), ((6, 'eligible'), [0, 1]), ((6, 'index'), False)
        ):
            with self.subTest(path=path):
                args = deepcopy(original)
                target = args
                for part in path[:-1]:
                    target = target[part]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    audit.check(*args)

    def test_paired_cost_exhaustive_vertices(self):
        c, _, _, obs, models, *_ = fixture()
        a, b = models
        self.assertEqual(audit.paired(c, obs, a, a), dict(lower='0', upper='0'))
        self.assertEqual(audit.paired(c, obs, a, b),
                         dict(lower='-2871/1250', upper='-586641/261875'))
        # Make a third leaf to compare a two-symbol to a three-symbol head.
        c['leaves'] = 3
        c['calibration'].update(screen_coordinates=14, train_coordinates=12,
                                test_coordinates=16, family_size=37611)
        a['assignment'].append(1)
        b = dict(k=3, assignment=[1, 2, 0], ticks=[3, 9, 15])
        obs['pairs'].append([0, 0, 0, 0])
        limits = [(4952, 5048), (0, 48), (0, 48), (4952, 5048), (0, 48), (0, 48)]
        vertices = set()
        for free in range(6):
            for point in product(*limits):
                x = list(point)
                x[free] += 10000 - sum(x)
                if limits[free][0] <= x[free] <= limits[free][1]:
                    vertices.add(tuple(x))

        def expected(m, x):
            value = 0
            for i, j in enumerate(m['assignment']):
                for h, tick in enumerate(m['ticks']):
                    p = F(369 if j == h else 50, 319+50*m['k'])
                    value += p * ((x[2*i]*5 + x[2*i+1])/F(4) if tick >= 10 else 5*x[2*i+1])
            return value / 10000

        diffs = [expected(a, x)-expected(b, x) for x in vertices]
        answer = audit.paired(c, obs, a, b)
        self.assertEqual(answer, dict(lower=str(min(diffs)), upper=str(max(diffs))))
        self.assertEqual(audit.paired(c, obs, b, a),
                         dict(lower=str(-max(diffs)), upper=str(-min(diffs))))
        self.assertEqual(audit.paired(c, dict(obs, J=[149*S, -800*S]), a, b), answer)

    def test_capacity_shift_and_infeasible_release(self):
        c, public, training, obs, models, *_ = fixture()
        c['policy']['capacity'] = '1/3'
        reports = [audit._report(obs, m, [9, 11], audit._profile(c)) for m in models]
        self.assertEqual(reports[0]['passed'], 8)
        self.assertEqual(reports[0]['certificates']['capacity']['status'], 'REJECTED')
        choice = dict(index=None, eligible=[], action='RETAIN')
        self.assertTrue(audit.check(c, public, training, obs, models, reports, choice)['checked'])
        obs['C'] = -24*S - 1
        self.assertEqual(audit.paired(c, obs, *models), dict(lower=None, upper=None))
        reports = [audit._report(obs, m, [9, 11], audit._profile(c)) for m in models]
        choice['action'] = 'INCONCLUSIVE'
        self.assertEqual([r['passed'] for r in reports], [2, 2])
        self.assertTrue(audit.check(c, public, training, obs, models, reports, choice)['checked'])
