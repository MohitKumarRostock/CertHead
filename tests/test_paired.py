"""Check the paired dynamic programs against enumeration and the released study."""

import json
import unittest
from fractions import Fraction as F
from itertools import combinations_with_replacement, product

from certhead.paired import paired_bounds, paired_rules, validate_anchor
from examples.covertype import PUBLIC, replay


def _prunings(start, end):
    yield [(start, end)]
    if end - start > 1:
        mid = (start + end) // 2
        for left in _prunings(start, mid):
            for right in _prunings(mid, end):
                yield left + right


def _models(d, cap, grid, outputs):
    for k in range(1, outputs + 1):
        for ticks in combinations_with_replacement(range(grid + 1), k):
            for pruning in _prunings(0, d):
                if len(pruning) <= cap:
                    for actions in product(range(k), repeat=len(pruning)):
                        yield {"ticks": ticks,
                               "segments": [(a, b, j) for (a, b), j in zip(pruning, actions)]}


def _losses(model, grid, ratio):
    # Sum the losses of all possible randomized messages directly.
    book = model["ticks"]
    return [
        sum((ratio if j == z else 1) * (F(t, grid) - y)**2 for z, t in enumerate(book))
        / (ratio + len(book) - 1)
        for a, b, j in model["segments"] for _ in range(a, b) for y in (0, 1)
    ]


def _interval(model, args):
    counts, n, width, _, grid, _, ratio, anchor = args
    x = _losses(anchor, grid, ratio)
    y = _losses(model, grid, ratio)
    changes = [a - b for a, b in zip(x, y)]
    center = sum(h * z for h, z in zip(changes, (c for row in counts for c in row))) / n
    radius = width * sum(abs(z) for z in changes) / n
    return center - radius, center + radius


class TestPaired(unittest.TestCase):
    def test_enumeration_and_attaining_models(self):
        cases = [
            (((5, 1), (2, -1), (0, 4), (1, 2)), 16, F(3, 4), 3, 2, 2, F(7, 3),
             {"ticks": [0, 2], "segments": [[0, 2, 1], [2, 3, 0], [3, 4, 1]]}),
            (((3, 1), (2, 1)), 7, F(1, 3), 2, 3, 3, F(1),
             {"ticks": [1, 1, 3], "segments": [[0, 2, 0]]}),
            (((3, 7), (7, 3)), 20, 0, 2, 2, 3, F(3),
             {"ticks": [1], "segments": [[0, 2, 0]]}),
            (((-9, 15),), 3, 1, 1, 2, 2, F(5, 4),
             {"ticks": [0], "segments": [[0, 1, 0]]}),
        ]
        for args in cases:
            counts, _, _, cap, grid, outputs, _, _ = args
            with self.subTest(counts=counts):
                result = paired_bounds(*args)
                self.assertEqual(result, json.loads(json.dumps(result)))
                models = _models(len(counts), cap, grid, outputs)
                endpoints = [_interval(m, args) for m in models]
                for i, side in enumerate(("lower", "upper")):
                    expected = max(row[i] for row in endpoints)
                    witness = result[side + "_witness"]
                    validate_anchor(witness, len(counts), cap, grid, outputs)
                    self.assertEqual(_interval(witness, args)[i], expected)
                    self.assertEqual(result[side], str(min(F(1), max(F(0), expected))))

    def test_published_table_6(self):
        # The selected assessment sample and the full pool have different
        # simultaneous events. Both use the same retained noisy release.
        for pool, lo, hi, finite, paired, separate in [
            (False, "0.22561958", "0.22878758", "0", "0.0025", "0.005668"),
            (True, "0.20916358", "0.24524358", "0.00353608", "0.00603608", "0.03858"),
        ]:
            with self.subTest(full_pool=pool):
                row = replay(pool)
                self.assertEqual(row["risk_lower"], str(F(lo)))
                self.assertEqual(row["risk_upper"], str(F(hi)))
                self.assertEqual(row["separate_upper"], str(F(separate)))
                rules = row["rules"]
                self.assertEqual(rules["public"]["lower"], "0")
                self.assertEqual(rules["public"]["upper"], str(F(finite)))
                self.assertEqual(rules["assessment"], rules["public"])
                for field in ("ticks", "segments"):
                    self.assertEqual(rules["fit"][field], PUBLIC[field])
                self.assertEqual(rules["rule0"], rules["rule2"])
                self.assertEqual(rules["rule2"], {"anchor": "public", "upper": str(F(paired)),
                                                   "train": False})

    def test_equality_means_train_and_assessment_can_avoid_training(self):
        anchor = {"ticks": [0], "segments": [[0, 1, 0]]}
        r = paired_rules(((0, 10),), 10, 0, 1, 1, 1, F(1), anchor, F(1))
        self.assertEqual(r["rule0"], {"anchor": "public", "upper": "1", "train": True})
        self.assertEqual(r["rule2"], {"anchor": "assessment", "upper": "0", "train": False})
        r = paired_rules(((0, 10),), 10, 0, 1, 1, 1, F(1), anchor, F(1, 4), F(1, 4))
        self.assertTrue(r["rule2"]["train"])
        self.assertEqual(r["rule2"]["upper"], "1/4")

    def test_clipping_before_anchor_tie(self):
        anchor = {"ticks": [0], "segments": [[0, 1, 0]]}
        r = paired_rules(((0, 10),), 10, 11, 1, 1, 1, F(1), anchor, F(1, 2))
        self.assertEqual(r["public"]["upper"], "1")
        self.assertEqual(r["assessment"]["upper"], "1")
        self.assertEqual(r["rule2"]["anchor"], "public")
        self.assertTrue(r["rule2"]["train"])

    def test_invalid_anchor(self):
        invalid = [
            None, {}, {"ticks": [0]}, {"ticks": [0], "segments": []},
            *({"ticks": ticks, "segments": [[0, 4, 0]]}
              for ticks in ([], [2, 1], [-1], [True], [4], [0, 1, 2])),
            *({"ticks": [0, 1], "segments": segs} for segs in (
                [[0, 4, 2]], [[0, 4, -1]], [[0, 4, True]], [[0, 2, 1]],
                [[0, 3, 0], [3, 4, 1]], [[0, 1, 0], [1, 3, 1], [3, 4, 0]],
                [[0, 2, 0], [1, 4, 1]], [[0, 2, 0], [3, 4, 0]], [[0, 0, 0]],
                [[0, 1, 0], [1, 2, 0], [2, 3, 0], [3, 4, 0]], [[0, 4]],
            )),
        ]
        for model in invalid:
            with self.subTest(model=model), self.assertRaises(ValueError):
                validate_anchor(model, 4, 3, 3, 2)

    def test_invalid_inputs(self):
        args = [((1, 0),), 1, 0, 1, 1, 1, F(1), {"ticks": [0], "segments": [[0, 1, 0]]}]
        for index, bad in [(0, []), (0, ((0, 1),) * 3), (0, [[1.5, 0]]),
                           (0, [[1]]), (1, 0), (2, -1), (2, 0.5), (3, 0),
                           (4, 0), (5, False), (6, F(9, 10))]:
            case = args[:]
            case[index] = bad
            with self.subTest(case=case), self.assertRaises(ValueError):
                paired_bounds(*case)
        for gamma, allowance in [(0, 0), (-1, 0), (1, -1)]:
            with self.assertRaises(ValueError):
                paired_rules(*args, gamma, allowance)


if __name__ == "__main__":
    unittest.main()
