"""Compare the optimizer with explicit prediction and exhaustive enumeration."""

import unittest
from fractions import Fraction
from itertools import combinations_with_replacement, product

from certhead.optimizer import moments, optimize


def _prunings(start, end):
    yield [(start, end)]
    if end - start > 1:
        mid = (start + end) // 2
        for left in _prunings(start, mid):
            for right in _prunings(mid, end):
                yield left + right


def _direct_loss(ticks, grid, ratio, j, y):
    """Sum over the realized outputs explicitly, without using moments."""
    return sum((ratio if j == z else 1) * (Fraction(t, grid) - y) ** 2
               for z, t in enumerate(ticks)) / (ratio + len(ticks) - 1)


def _exhaustive(counts, cap, grid, outputs, ratio):
    best = None
    for k in range(1, outputs + 1):
        for ticks in combinations_with_replacement(range(grid + 1), k):
            loss = [[_direct_loss(ticks, grid, ratio, j, y) for y in (0, 1)]
                    for j in range(k)]
            for spans in _prunings(0, len(counts)):
                if len(spans) > cap:
                    continue
                for indices in product(range(k), repeat=len(spans)):
                    cost = sum(counts[i][y] * loss[j][y]
                               for (lo, hi), j in zip(spans, indices)
                               for i in range(lo, hi) for y in (0, 1))
                    key = (cost, len(spans), k, ticks)
                    if best is None or key < best:
                        best = key
    return best


class TestOptimizer(unittest.TestCase):
    def test_exhaustive(self):
        cases = [
            (((10, 0), (0, 10), (0, 10), (10, 0)), 3, 4, 3, Fraction(9)),
            (((-5, 8), (4, -3), (7, 0), (1, 3)), 4, 2, 3, Fraction(5, 2)),
            (((1, 0), (4, -3), (7, 7), (-8, 3)), 2, 3, 2, Fraction(7, 3)),
            (((3, 4), (2, 1)), 1, 3, 3, Fraction(1)),
            (((2, 1),), 5, 4, 3, Fraction(4)),
        ]
        for counts, cap, grid, outputs, ratio in cases:
            with self.subTest(counts=counts, cap=cap):
                args = counts, cap, grid, outputs, ratio
                fit = optimize(*args)
                self.assertEqual(set(fit), {"ticks", "segments", "objective"})
                ticks, segments = fit["ticks"], fit["segments"]
                self.assertIsInstance(fit["objective"], str)
                self.assertEqual((Fraction(fit["objective"]), len(segments),
                                  len(ticks), tuple(ticks)), _exhaustive(*args))
                self.assertIn([(lo, hi) for lo, hi, _ in segments],
                              list(_prunings(0, len(counts))))
                for _, _, j in segments:
                    self.assertIn(j, range(len(ticks)))
                actual = sum(counts[i][y] * _direct_loss(ticks, grid, ratio, j, y)
                             for lo, hi, j in segments for i in range(lo, hi)
                             for y in (0, 1))
                self.assertEqual(fit["objective"], str(actual))

    def test_signed_counts_no_clipping(self):
        self.assertEqual(
            optimize(((-4, 0), (0, -4)), 2, 1, 2, Fraction(3)),
            {"ticks": [0, 1], "segments": [[0, 1, 1], [1, 2, 0]], "objective": "-6"},
        )

    def test_ties_and_input_independent_response(self):
        self.assertEqual(
            optimize(((0, 0),) * 8, 8, 2, 3, Fraction(4)),
            {"ticks": [0], "segments": [[0, 8, 0]], "objective": "0"},
        )
        self.assertEqual(
            optimize(((7, 0), (0, 7)), 2, 2, 3, Fraction(1)),
            {"ticks": [1], "segments": [[0, 2, 0]], "objective": "7/2"},
        )

    def test_exact_with_huge_counts(self):
        n = 10**24
        fit = optimize(((n, n + 1),), 1, 1, 1, Fraction(7, 2))
        self.assertEqual(fit["ticks"], [1])
        self.assertEqual(fit["objective"], str(n))

    def test_moments(self):
        self.assertEqual(moments([2], 3, Fraction(5, 3), 0),
                         (Fraction(2, 3), Fraction(4, 9)))
        # Index 1 receives weight 5. The other entries receive weight 2 each.
        self.assertEqual(moments([0, 1, 1], 2, Fraction(5, 2), 1),
                         (Fraction(7, 18), Fraction(7, 36)))
        for j in range(3):
            mean, second = moments([0, 1, 3], 3, Fraction(1), j)
            self.assertIsInstance(mean, Fraction)
            self.assertIsInstance(second, Fraction)
            self.assertEqual((mean, second), (Fraction(4, 9), Fraction(10, 27)))

    def test_bad_inputs(self):
        for counts in [(), ((1, 0),) * 3, ((3,),), ((0, 1.2),)]:
            with self.assertRaises(ValueError):
                optimize(counts, 2, 2, 2, Fraction(2))
        for args in [(0, 1, 1, 1), (1, 0, 1, 1), (1, 1, 0, 1),
                     (1, 1, 1, Fraction(1, 2))]:
            with self.assertRaises(ValueError):
                optimize(((1, 2),), *args)
        for ticks, j in [([], 0), ([0, 1], -1), ([1], 1), ([3], 0)]:
            with self.assertRaises(ValueError):
                moments(ticks, 2, Fraction(3), j)


if __name__ == "__main__":
    unittest.main()
