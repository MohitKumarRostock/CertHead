import json
import unittest
from dataclasses import replace
from fractions import Fraction as F
from unittest.mock import patch

from certhead import Contract, PublicTree
from certhead.bounds import release_radius
from certhead.planning import plan_public
from certhead.statistics import parameters


def encode(x):
    return (x,)


class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.rows = [(f"public-key-{i}", i % 2, i % 2) for i in range(20)]
        self.spec = Contract("identity", "signal", "classification", 1, 2, "log(4)", ".5",
                             max_leaves=2, max_outputs=2, layout="leaves", gain=".01")

    def test_design_only_and_expected_randomized_loss(self):
        with patch("certhead.statistics.release", side_effect=AssertionError), \
             patch("certhead.core.randomize", side_effect=AssertionError):
            spec, tree, record = plan_public(encode, iter(self.rows), self.spec, depths=[1])
        self.assertEqual((record["n_design"], record["n_validation"]), (16, 4))
        self.assertEqual(tree, PublicTree(1, ((0, .5),)))
        self.assertEqual(spec, self.spec)
        self.assertEqual(record["selected"]["validation_loss"], "1/5")
        self.assertEqual(len(record["candidates"]), 1)
        self.assertEqual(record["skipped"][0]["max_leaves"], 4)
        self.assertEqual(record, json.loads(json.dumps(record)))
        self.assertNotIn("public-key-", json.dumps(record))
        # Move all zeros in validation to the right and all ones to the left.
        # Neither the design threshold nor the provisional head may change.
        different = [(x if i % 5 else 100 - 200*x, y)
                     for i, (_, x, y) in enumerate(self.rows)]
        _, tree2, record2 = plan_public(encode, different, self.spec, depths=[1])
        self.assertEqual(tree, tree2)
        self.assertEqual(record2["selected"]["validation_loss"], "4/5")

    def test_penalty_matches_release_design(self):
        spec = self.spec
        _, _, record = plan_public(encode, self.rows, spec, depths=[1])
        row = record["selected"]
        d = (1 - spec.confidence) / 7
        t = release_radius(parameters(2, 1, spec.train_epsilon, False, "leaves"), d)
        a = release_radius(parameters(2, 1, spec.assessment_epsilon, True, "leaves"), d)
        penalty = F(2*4*t + 2*a, 1000)
        self.assertEqual(F(row["noise_penalty"]), penalty)
        self.assertEqual(F(row["score"]), F(1, 5) + penalty)
        _, _, more = plan_public(encode, self.rows, spec, depths=[1], expected_n=2000)
        self.assertEqual(F(more["selected"]["noise_penalty"]), penalty / 2)

    def test_deterministic_sorting_and_ties(self):
        values = [4, "3/2", 1, F(3, 2)]
        a = plan_public(encode, self.rows, self.spec, ratios=values, depths=[2, 1, 2])
        b = plan_public(encode, self.rows, self.spec, ratios=reversed(values), depths=[1, 2])
        self.assertEqual(a, b)
        self.assertEqual(a[0].ratio, 4)
        self.assertEqual(len(a[2]["candidates"]), 9)
        self.assertTrue(any(not r["summary_supported"] for r in a[2]["candidates"]))
        zeros = [(i, 0) for i in range(10)]
        spec, tree, _ = plan_public(encode, zeros, self.spec, ratios=values)
        self.assertEqual(spec, replace(self.spec, input_epsilon="log(1)"))
        self.assertEqual(tree.depth, 1)

    def test_public_probability_and_numeric_epsilon(self):
        spec = replace(self.spec, mode="probability", grid=5, input_epsilon=2)
        chosen, _, record = plan_public(encode, self.rows, spec, depths=[1], grids=[5, 10])
        self.assertEqual(chosen, replace(spec, grid=record["selected"]["grid"]))
        self.assertEqual(F(record["selected"]["ratio"]), spec.ratio)
        self.assertEqual(len(record["candidates"]), 2)
        self.assertLess(F(record["selected"]["validation_loss"]), F(1, 4))

    def test_regression_and_opt_in_alternatives(self):
        spec = replace(self.spec, mode="regression", grid=4, target_grid=4)
        pairs = [(i, .25 if i % 5 else .5) for i in range(10)]
        _, _, record = plan_public(encode, pairs, spec, depths=[1], leaf_caps=[2], grids=[4],
                                   mechanisms=["laplace", "geometric"], layouts=["nodes", "leaves"])
        self.assertEqual(len(record["candidates"]), 4)
        for row in record["candidates"]:
            self.assertEqual(row["validation_loss"], "1/16")
            self.assertGreater(F(row["noise_penalty"]), 0)
        self.assertEqual(F(record["selected"]["score"]),
                         min(F(r["score"]) for r in record["candidates"]))

    def test_holdout_requires_binary_leaf_configuration(self):
        nodes = replace(self.spec, layout="nodes")
        with self.assertRaisesRegex(ValueError, "binary"):
            plan_public(encode, self.rows, nodes, scope="fixed_holdout")
        with self.assertRaisesRegex(ValueError, "binary"):
            plan_public(encode, self.rows, replace(self.spec, mode="regression"), scope="fixed_holdout")
        chosen, _, rec = plan_public(encode, self.rows, nodes, scope="fixed_holdout",
                                     layouts=["leaves"])
        self.assertEqual(chosen.layout, "leaves")
        self.assertEqual(F(rec["noise_failure_per_role"]), (1 - self.spec.confidence) / 2)

    def test_options_and_catalog_failures(self):
        restricted = replace(self.spec, catalog=[[0]])
        with self.assertRaisesRegex(ValueError, "catalog"):
            plan_public(encode, None, restricted)
        for kw in (dict(depths=[0]), dict(leaf_caps=[0]), dict(grids=[]), dict(layouts=["bad"]),
                   dict(ratios=[5]), dict(ratios=[0]), dict(ratios=[1.5]), dict(expected_n=False),
                   dict(expected_n=0), dict(scope="fixed_pool"), dict(depths=[True])):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                plan_public(encode, self.rows, self.spec, **kw)

    def test_invalid_public_examples(self):
        for rows in ([], [(0, 1)], {(1, 1), (0, 0)}, [(0, .5), (1, 1)], [("a", 0, 0), (1, 1)],
                     [("a", 0, 0), ("a", 1, 1)], [(float("inf"), 0), (1, 1)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                plan_public(encode, rows, self.spec)
        with self.assertRaises(ValueError):
            plan_public(lambda x: (x,) * (x + 1), self.rows, self.spec)
