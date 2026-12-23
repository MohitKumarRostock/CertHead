"""Independent checks of population risk, optimality and replay from public sums."""

import json
import unittest
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import comb
from unittest.mock import patch

from certhead import Contract, PublicTree, fit_and_certify
from certhead.bounds import grid_requirement
from certhead.core import VERSION, reconstruct
from certhead.population import replay


TREE = PublicTree(1, ((0, 0.5),))


def _spec(**changes):
    options = dict(encoder_id="identity", task="two points", mode="probability",
                   train_epsilon=2, assessment_epsilon=4, input_epsilon="log(4)",
                   risk_limit="0.3", grid=5, max_leaves=2, target_grid=8)
    return Contract(**dict(options, **changes))


def _fit(spec):
    def rows(role, n):
        targets = (3/16, 13/16) if spec.mode == "regression" else (0, 1)
        return [(role + str(i), i % 2, targets[i % 2]) for i in range(n)]

    sampler = "laplace_noise" if spec.mechanism == "laplace" else "noise"
    with patch("certhead.statistics." + sampler, return_value=0) as draw:
        bundle = fit_and_certify(encoder=lambda x: [x], tree=TREE, contract=spec,
                                 train=rows("a", 40), assessment=rows("b", 60))
    return bundle, draw.call_count


def _risk(ticks, actions, targets):
    """Explicit channel expectation at two equally likely inputs, ratio 4."""
    return sum((4 if z == actions[i] else 1) * (targets[i] - F(t, 5))**2
               for i in range(2) for z, t in enumerate(ticks)) / (2 * (len(ticks) + 3))


def _decimal(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


class PopulationTests(unittest.TestCase):
    def test_population_layouts_mechanisms_and_replay(self):
        for mode, mechanism, layout in product(
                ("probability", "regression"), ("geometric", "laplace"), ("nodes", "leaves")):
            with self.subTest(mode=mode, mechanism=mechanism, layout=layout):
                spec = _spec(mode=mode, mechanism=mechanism, layout=layout)
                bundle, draws = _fit(spec)
                evidence = json.loads(json.dumps(bundle.release))
                with patch("certhead.privacy.secrets.randbelow", side_effect=AssertionError):
                    self.assertEqual(replay(evidence, spec, TREE), bundle)
                    self.assertEqual(reconstruct(evidence), bundle)
                calc = bundle.certificate["calculation"]
                central = bundle.certificates["training_privacy"]
                self.assertEqual(central["joint_epsilon"], "4")
                self.assertEqual(central["mechanism"], mechanism)
                q = 1 if mode == "probability" else (8 if mechanism == "geometric" else 2**1074)
                self.assertEqual(central["target_scale"], q)
                separate = layout == "nodes" or q != 1
                self.assertEqual(draws, (12 if layout == "nodes" else 8) + int(separate))
                self.assertEqual(evidence["assessment"]["T"] is not None, separate)
                self.assertIsNone(evidence["training"]["T"])
                self.assertEqual("refinement" in calc, not separate)
                self._check_radii(calc, central, q, layout, mechanism)

                y = (0, 1) if mode == "probability" else (F(3, 16), F(13, 16))
                rounded = (F(2, 8), F(7, 8)) if q == 8 else y
                actions = [j for lo, hi, j in bundle.model["segments"] for _ in range(lo, hi)]
                ticks = bundle.model["ticks"]
                self.assertEqual(F(calc["fitted_noisy_risk"]), _risk(ticks, actions, rounded))
                self.assertEqual(F(calc["shared_second_moment"]), sum(t*t for t in rounded) / 2)
                true_risk = _risk(ticks, actions, y)
                minimum = min(_risk(book, ids, y)
                              for k in (1, 2)
                              for book in combinations_with_replacement(range(6), k)
                              for ids in product(range(k), repeat=2))
                self.assertTrue(self._covered(bundle, true_risk, minimum))

    def _check_radii(self, calc, central, q, layout, mechanism):
        # Six singleton books and 21 pairs. For length k there are k + k**2
        # assignments over the two prunings of a two-leaf tree.
        self.assertEqual(calc["descriptions"], {
            "codebooks": 27, "tree_descriptions": 138, "catalan_upper": 138})
        d = F(1, 140)
        self.assertEqual(len(calc["failure"]), 7)
        self.assertEqual(set(map(F, calc["failure"].values())), {d})
        for role, n, eps in (("training", 40, 2), ("assessment", 60, 4)):
            p = central[role]
            t = calc[role + "_noise_radius"]
            assess = role == "assessment"
            separate = assess and (layout == "nodes" or q != 1)
            sensitivity = ((4 if layout == "nodes" else 2) + int(separate)) * q**2
            count = (6 if layout == "nodes" else 4) + int(separate)
            self.assertEqual((p["sensitivity"], p["coordinates"]), (sensitivity, count))
            if mechanism == "laplace":
                rate = F(eps, sensitivity)
                self.assertEqual(F(p["rate"]), rate)
                with localcontext() as context:
                    context.prec = 60
                    self.assertGreaterEqual(_decimal(t * rate), _decimal(count / d).ln())
            else:
                b = F(sensitivity, sensitivity + eps)
                self.assertEqual(F(p["beta"]), b)
                self.assertLessEqual(2 * count * b**(t + 1) / (1 + b), d)
            multiplier = 2 if assess and not separate else 4 + int(assess)
            self.assertEqual(F(calc[role + "_eta"]), F(multiplier * t, n * q**2))
            sigma = F(calc[role + "_sigma"])
            self.assertGreaterEqual(_decimal(2 * n * sigma**2), _decimal(276 / d).ln())
        h = F(1, 16) if q == 8 else F(0)
        self.assertEqual(F(calc["target_rounding"]), h)
        self.assertEqual(F(calc["single_risk_correction"]), 2*h - h*h)
        self.assertEqual(F(calc["training_upper_unclipped"]),
                         2 * (F(calc["training_sigma"]) + F(calc["training_eta"]) + h))

    @staticmethod
    def _covered(bundle, actual, minimum):
        risk = bundle.certificates["risk"]
        opt = bundle.certificates["optimality"]
        return (F(risk["exact_lower"]) <= actual <= F(risk["exact_upper"])
                and F(opt["family_lower"]) <= minimum <= F(opt["family_upper"])
                and actual - minimum <= F(opt["excess_upper"]))

    def test_exact_lower_bound_on_joint_coverage_for_one_bernoulli_law(self):
        # One input, binary outputs, Y ~ Bernoulli(1/4). Each possible
        # training outcome gives constant zero or one. Require the bounds
        # to hold for BOTH on the same assessment realization, regardless
        # of the unknown training data and noise. All omitted noise tails
        # are charged as failures, so no Monte Carlo tolerance is needed.
        tree = PublicTree(1, ())
        spec = _spec(mode="classification", max_leaves=1, layout="leaves",
                     train_epsilon=20, assessment_epsilon=20, input_epsilon=0)
        n, p, b = 12, F(1, 4), F(1, 11)
        masses = {z: (1-b) * b**abs(z) / (1+b) for z in (-1, 0, 1)}
        covered = F(0)
        for k in range(n + 1):
            prob = comb(n, k) * p**k * (1-p)**(n-k)
            for a, c in product(masses, repeat=2):
                ass = dict(n=n, pairs=[[n-k+a, k+c]], T=None)
                for y in (0, 1):
                    tr = dict(n=1, pairs=[[1-y, y]], T=None)
                    e = dict(version=VERSION, scope="population", tree=tree.to_dict(),
                             contract=spec.to_dict(), training=tr, assessment=ass)
                    bundle = replay(e, spec, tree)
                    self.assertEqual(bundle.model["ticks"], [y])
                    if not self._covered(bundle, p if y == 0 else 1-p, p):
                        break
                else:
                    covered += prob * masses[a] * masses[c]
        self.assertGreaterEqual(covered, spec.confidence)

    def test_distinct_fitted_and_best_risks_at_nontrivial_precision(self):
        # Training assigns pure labels. Assessment flips one quarter of
        # them at each point, so its optimum has a different decoder.
        spec = _spec(gain="0.05")
        tr = dict(n=200, pairs=[[100, 100], [100, 0], [0, 100]], T=None)
        ass = dict(n=200000, pairs=[[100000, 100000], [75000, 25000], [25000, 75000]], T=100000)
        e = dict(version=VERSION, scope="population", tree=TREE.to_dict(),
                 contract=spec.to_dict(), training=tr, assessment=ass)
        bundle = replay(e, spec, TREE)
        calc = bundle.certificate["calculation"]
        self.assertEqual(bundle.model["ticks"], [1, 4])
        self.assertEqual(calc["assessment_minimizer"]["ticks"], [2, 3])
        self.assertEqual(F(calc["fitted_noisy_risk"]), F(1, 4))
        self.assertEqual(F(calc["minimum_noisy_risk"]), F(23, 100))
        width = F(calc["assessment_eta"]) + F(calc["rho"])
        self.assertLess(width, F(1, 100))
        self.assertEqual(F(calc["family_lower_eq23"]), F(23, 100) - width)
        self.assertEqual(F(calc["fitted_upper_eq23"]), F(1, 4) + width)
        opt = bundle.certificates["optimality"]
        self.assertEqual(F(opt["excess_upper"]), F(1, 50) + 2*width)
        self.assertEqual(F(opt["summary_upper"]), F(3, 100) + 2*width)
        self.assertEqual(opt["gain_decision"], "EXCLUDED")
        self.assertTrue(self._covered(bundle, F(1, 4), F(23, 100)))

    def test_binary_leaf_refinement_uses_the_actual_catalog(self):
        bundle, _ = _fit(_spec(grid=2, catalog=[[1]], layout="leaves"))
        calc = bundle.certificate["calculation"]
        refined = calc["refinement"]
        # Constant 1/2 incurs 1/4 on all four histogram entries.
        r = F(calc["assessment_noise_radius"], 60)
        self.assertEqual(F(refined["fitted_error"]), r)
        self.assertEqual(list(map(F, refined["shifted_minima"])), [F(1, 4)-r, F(1, 4)+r])
        self.assertEqual(bundle.certificates["risk"]["exact_lower"], "1/4")
        self.assertEqual(bundle.certificates["risk"]["exact_upper"], "1/4")

    def test_grid_requirement_and_withholding(self):
        # At r=3 the ceiling argument is exactly six. Increasing r even
        # slightly must raise the output requirement when the cap allows it.
        for m, r, expected in [(10, 1, 1), (10, 3, 5), (10, F(3001, 1000), 6), (4, 4, 4)]:
            self.assertEqual(grid_requirement(m, r), expected)
        complete = [list(t) for k in (1, 2) for t in combinations_with_replacement(range(3), k)]
        for cap, catalog, eligible in [
            (1, None, False), (2, complete[:-1], False), (2, complete, True),
            (3, complete + [[1, 1, 1]], True), (2, None, True),
        ]:
            spec = _spec(grid=2, max_outputs=cap, catalog=catalog)
            bundle, _ = _fit(spec)
            opt = bundle.certificates["optimality"]
            self.assertEqual(opt["required_outputs"], 2)
            self.assertEqual(opt["grid_penalty"], "1/16" if eligible else None)
            for key in ("summary_upper", "summary_optimum_lower"):
                self.assertEqual(opt[key] is not None, eligible)
            if not eligible:
                self.assertEqual(opt["full_representation_excess_upper"],
                                 bundle.certificates["risk"]["exact_upper"])
            self.assertIsNotNone(opt["excess_upper"])
            self.assertEqual(reconstruct(json.loads(json.dumps(bundle.release))), bundle)


if __name__ == "__main__":
    unittest.main()
