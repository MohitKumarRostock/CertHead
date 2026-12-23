"""Synthetic tests of the 1.8 arithmetic verifier, without accessing any cohort."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from unittest import TestCase

from certhead import cost_audit18 as audit

S = 419 * 16000**2
POLICY = dict(miss=F(5), false_alarm=F(1), review=F(1, 4), capacity=F(3, 5))


def fixture():
    c = dict(leaves=2, n_train=40000, n_test=10000, n_screen=5000, gamma='1/20',
             grid=20, Q=16000, ratio='369/50', incumbent=dict(ticks=[9, 11]),
             policy={key: str(x) for key, x in POLICY.items()})
    c['calibration'] = dict(screen_coordinates=10, train_coordinates=8, test_coordinates=12,
                            radius=21*S, coverage='489/500', family_size=12831,
                            screen_sensitivity=3*S, train_sensitivity=2*S, test_sensitivity=3*S)
    public = dict(n=8, C=None, I=None, pairs=[[4*S, 0, 0, 0], [0, 0, 0, 4*S]])
    private = dict(n=40000, C=None, I=None,
                   pairs=[[0, 20000*S, -S, 0], [0, 0, 20000*S, -2*S]])
    obs = dict(n=10000, I=25*S, C=625*S, J=[0, 0],
               pairs=[[2500*S, 2500*S, 0, 0], [0, 0, 2500*S, 2500*S]])
    models = [dict(k=2, ticks=[6, 14], assignment=[0, 1]),
              dict(k=2, ticks=[9, 10], assignment=[1, 0])]
    reports = [audit._report(obs, m, [9, 11], POLICY, F(1, 20), F(489, 500))
               for m in models]
    reports[0]['all_seven'], reports[1]['all_seven'] = True, False
    choice = dict(index=0, eligible=[0], action='SHADOW_REVIEW')
    return c, public, private, obs, models, reports, choice


class CostAudit(TestCase):
    def test_replay_and_immutable_inputs(self):
        args = fixture()
        saved = deepcopy(args)
        self.assertEqual(audit.check(*args), dict(checked=True, candidates=2,
                                                 replay_privacy_spend=0))
        self.assertEqual(saved, args)
        good, bad = args[5]
        self.assertEqual((good['passed'], bad['passed']), (9, 4))
        self.assertEqual(good['operating']['saving'],
                         dict(lower='1135959/1047500', upper='1987689/1676000'))
        self.assertEqual(good['operating']['workload'],
                         dict(lower='1040801/2095000', upper='1054199/2095000'))
        self.assertEqual(bad['certificates']['cost_saving']['status'], 'REJECTED')
        self.assertEqual(good['certificates']['risk']['upper'], '12933418077/429056000000')
        self.assertEqual(good['coverage'], '489/500')

    def test_arithmetic_changes_and_incomplete_candidate_lists(self):
        for path, value in (
            ((0, 'policy', 'miss'), '10/2'), ((0, 'policy', 'capacity'), '1/3'),
            ((0, 'calibration', 'test_coordinates'), 10),
            ((0, 'calibration', 'test_sensitivity'), 2*S),
            ((1, 'pairs', 0, 0), 0), ((2, 'pairs', 1, 2), 0),
            ((3, 'J'), [True, 0]), ((3, 'J', 0), S), ((3, 'C'), -22*S),
            ((4, 1, 'assignment'), [0, 1]), ((4, 1, 'ticks'), [8, 11]),
            ((5, 0, 'coverage'), '49/50'), ((5, 1, 'operating', 'fn', 'upper'), '0'),
            ((5, 1, 'certificates', 'cost_saving', 'status'), 'CERTIFIED'),
            ((5, 0, 'certificates', 'local', 'ratio'), '7'),
            ((5, 1, 'certificates', 'excess', 'limit'), '1'),
            ((5, 1, 'all_seven'), True), ((5, 0, 'action'), 'RETAIN'),
            ((5, 1, 'deployable'), True), ((6, 'eligible'), [0, 1]),
            ((6, 'index'), False), ((6, 'action'), 'RETAIN')
        ):
            with self.subTest(path=path):
                args = fixture()
                target = args
                for part in path[:-1]:
                    target = target[part]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    audit.check(*args)
        args = fixture()
        args[4].pop()
        args[5].pop()
        with self.assertRaises(ValueError):
            audit.check(*args)

    def test_training_mixture_ties_and_surjections(self):
        _, public, private, _, models, _, _ = fixture()
        private['pairs'][0][2] = -20000*S
        self.assertEqual(list(audit._candidates(public, private)), models)
        for leaves, count in [(2, 2), (3, 12), (4, 50)]:
            # A 6.5 tick mean makes 6 and 7 equally good for a low output.
            same = dict(n=20*leaves, pairs=[[7*S, 13*S, 0, 0]]*leaves)
            found = list(audit._candidates(same, same))
            self.assertEqual(len(found), count)
            routes = [(m['k'], tuple(m['assignment'])) for m in found]
            self.assertEqual(routes, sorted(set(routes)))
            for m in found:
                self.assertEqual(set(m['assignment']), set(range(m['k'])))
                self.assertEqual(m['ticks'], [6, 10] if m['k'] == 2 else [6, 7, 10])

    def test_dual_extrema_against_exhaustive_enumeration(self):
        bounds = [(0, 2), (1, 3), (2, 2), (0, 4)]
        points = list(product(*(range(a, b+1) for a, b in bounds)))
        for weights in product((F(-7, 4), F(0), F(1, 9)), repeat=4):
            for total in range(3, 12):
                vals = [sum(w * z for w, z in zip(weights, x)) for x in points
                        if sum(x) == total]
                self.assertEqual(audit._range(weights, bounds, total), (min(vals), max(vals)))

    def test_joint_cost_bounds_against_all_vertices(self):
        # Bounds in units of S after grouping the synthetic pairs by stratum.
        _, _, _, obs, models, *_ = fixture()
        limits = [(4958, 5042), (0, 42), (0, 42), (4958, 5042)]
        vertices = set()
        for free in range(4):
            for point in product(*limits):
                x = list(point)
                x[free] += 10000 - sum(x)
                if limits[free][0] <= x[free] <= limits[free][1]:
                    vertices.add(tuple(x))
        obs['J'] = [200*S, -150*S]
        models.append(dict(k=3, ticks=[4, 8, 14], assignment=[1, 2]))
        for model, ticks in product(models, ([9, 10], [10, 12], [5, 9], [12, 8])):
            found = audit._operating(obs, model, ticks, POLICY)
            values = {key: [] for key in found}
            for x, j0, j1 in product(vertices, (179, 221), (-171, -129)):
                p = [sum(F(369 if idx == r else 50, 319 + model['k']*50)
                         for r, t in enumerate(model['ticks']) if t >= 10)
                     for idx in model['assignment']]
                fn = sum(x[2*i+1]*(1-rate) for i, rate in enumerate(p))
                fp = sum(x[2*i]*rate for i, rate in enumerate(p))
                work = sum((x[2*i+1]+x[2*i])*rate for i, rate in enumerate(p))
                cost = 5*fn + fp + work/4
                base = F(0)
                for b, j in enumerate((j0, j1)):
                    n = x[b] + x[b+2]
                    if (ticks[0] >= 10) == (ticks[1] >= 10):
                        reviews = F(n if ticks[0] >= 10 else 0)
                    else:
                        flagged = F(n+8*j, 2)
                        reviews = (369*flagged + 50*(n-flagged))/419
                    base += (5*(n-reviews) if b else reviews) + reviews/4
                for key, val in dict(fn=fn, fp=fp, workload=work, cost=cost,
                                     incumbent=base, saving=base-cost).items():
                    values[key].append(val/10000)
            self.assertEqual(found, {k: (min(v), max(v)) for k, v in values.items()})
            self.assertGreaterEqual(found['saving'][0], found['incumbent'][0]-found['cost'][1])

    def test_invalid_region_and_missing_strata(self):
        _, _, _, obs, models, *_ = fixture()
        for edit in (dict(C=-22*S), dict(C=2522*S), dict(pairs=[[0]*4]*2),
                     dict(pairs=[[2000*S]*4]*2), dict(pairs=[[-22*S, S, S, S], [0]*4])):
            r = audit._report(dict(obs, **edit), models[0], [9, 11], POLICY, F(1, 20), F(489, 500))
            self.assertTrue(all(x == dict(lower=None, upper=None) for x in r['operating'].values()))
            self.assertEqual(r['passed'], 2)
            self.assertEqual(audit._choose([r])['action'], 'INCONCLUSIVE')
        obs.update(pairs=[[5000*S, 5000*S, 0, 0], [0]*4])
        r = audit._report(obs, models[0], [9, 11], POLICY, F(1, 20), F(489, 500))
        self.assertEqual(r['certificates']['recall']['status'], 'INCONCLUSIVE')
        self.assertIsNotNone(r['operating']['fn']['upper'])

    def test_equality_decisions_and_tie_breaks(self):
        self.assertEqual(audit._decision((-1, 0), 0, True), 'REJECTED')
        self.assertEqual(audit._decision((0, 1), 0, True), 'INCONCLUSIVE')
        self.assertEqual(audit._decision((1, 1), 1), 'CERTIFIED')
        self.assertEqual(audit._decision((1, 2), 1), 'INCONCLUSIVE')
        self.assertEqual(audit._decision((2, 2), 1), 'REJECTED')
        good, bad = fixture()[5]
        self.assertEqual(audit._choose([bad])['action'], 'RETAIN')
        alt = deepcopy(good)
        alt['certificates']['risk']['upper'] = '1/1000'
        self.assertEqual(audit._choose([bad, good, alt, alt]),
                         dict(index=2, eligible=[1, 2, 3], action='SHADOW_REVIEW'))
        alt['operating']['cost']['upper'] = '1'
        self.assertEqual(audit._choose([bad, good, alt])['index'], 1)
