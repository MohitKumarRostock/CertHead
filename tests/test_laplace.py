"""Exact branch tests for the floored Laplace mechanism and its integer sums."""

import json
import unittest
from decimal import Decimal, localcontext
from fractions import Fraction as F
from unittest.mock import patch

from certhead.privacy import _exp_coin, laplace_noise
from certhead.statistics import evaluate, parameters, release, second, solve


class TestExponentialCoin(unittest.TestCase):
    def test_stopping_masses_enclose_exponential(self):
        # Test both sides of every integer comparison through 14 successes.
        # The omitted infinite tail is bounded here only for this test.
        for x in (F(1, 7), F(5, 6), F(1)):
            a, b = x.numerator, x.denominator
            mass, tail = F(0), F(1)
            for i in range(15):
                p = F(a, b * (i + 1))
                if p < 1:
                    draws = [a - 1] * i + [a]
                    with patch("certhead.privacy.secrets.randbelow", side_effect=draws) as rng:
                        accepted = _exp_coin(x)
                    self.assertEqual([call.args[0] for call in rng.call_args_list],
                                     [b * j for j in range(1, i + 2)])
                    self.assertEqual(accepted, i % 2 == 0)
                    if accepted:
                        mass += tail * (1 - p)
                tail *= p
            with localcontext() as context:
                context.prec = 70
                exact_to_70_digits = F((-Decimal(a) / Decimal(b)).exp())
            self.assertLessEqual(mass, exact_to_70_digits)
            self.assertLessEqual(exact_to_70_digits, mass + tail)

    def test_zero_and_sum_of_parts(self):
        with patch("certhead.privacy.secrets.randbelow") as rng:
            self.assertTrue(_exp_coin(F(0)))
            rng.assert_not_called()
        with self.assertRaises(ValueError):
            _exp_coin(F(-1))
        # 5/2 = 1 + 1 + 1/2. The first two even runs each have length 2.
        two_units = [1, 1, 2] * 2
        for last, result in [([1], True), ([0, 1], False)]:
            with patch("certhead.privacy.secrets.randbelow", side_effect=two_units + last):
                self.assertEqual(_exp_coin(F(5, 2)), result)
        with patch("certhead.privacy.secrets.randbelow", side_effect=[0, 2]):
            self.assertFalse(_exp_coin(F(5, 2)))


class TestLaplace(unittest.TestCase):
    def test_sign_and_floor_at_zero(self):
        for rate in (F(1), F(3)):
            for sign in (0, 1):
                with patch("certhead.privacy.secrets.randbelow", side_effect=[0, 1, sign]):
                    self.assertEqual(laplace_noise(rate), -sign)
        for invalid in (0, F(-3, 2)):
            with self.assertRaises(ValueError):
                laplace_noise(invalid)

    def test_full_block_rejected_proposal_and_nonzero_remainder(self):
        # Rate 1/4. One complete block, then reject j=3 and accept j=2.
        draws = [0, 0, 1, 0, 1, 3, 0, 3, 2, 1]
        for sign, expected in [(0, 6), (1, -7)]:
            with patch("certhead.privacy.secrets.randbelow", side_effect=draws + [sign]) as rng:
                self.assertEqual(laplace_noise(F(1, 4)), expected)
            self.assertEqual([c.args[0] for c in rng.call_args_list],
                             [1, 2, 3, 1, 2, 4, 4, 8, 4, 2, 2])

    def test_nonintegral_inverse_rate(self):
        # Rate 2/7 leads to a block of 3 and a block rate of 6/7.
        with patch("certhead.privacy._exp_coin", side_effect=[True, False, True]) as coin:
            with patch("certhead.privacy.secrets.randbelow", side_effect=[2, 0]):
                self.assertEqual(laplace_noise(F(2, 7)), 5)
        self.assertEqual([call.args[0] for call in coin.call_args_list],
                         [F(6, 7), F(6, 7), F(4, 7)])

    def test_huge_lattice_draw(self):
        block = 5 * (2**1074)**2
        # The probability and sampled values exceed binary64 dynamic range.
        draws = [0, 0, 1, 0, 1, block - 1, block - 1, 1]
        with patch("certhead.privacy.secrets.randbelow", side_effect=draws) as rng:
            self.assertEqual(laplace_noise(F(1, block)), -2 * block)
        self.assertEqual(rng.call_count, len(draws))


class TestLaplaceRelease(unittest.TestCase):
    def test_parameters_and_binary_postprocessing(self):
        self.assertEqual(parameters(4, 4, 2, True, "nodes", mechanism="laplace"),
                         {"sensitivity": 112, "coordinates": 15, "rate": "1/56"})
        self.assertEqual(parameters(2, 1, 3, True, "leaves", mechanism="laplace"),
                         {"sensitivity": 2, "coordinates": 4, "rate": "3/2"})
        self.assertEqual(parameters(2, 1, 3, True, "leaves"),
                         parameters(2, 1, 3, True, "leaves", mechanism="geometric"))
        with self.assertRaises(ValueError):
            parameters(2, 1, 1, True, "nodes", mechanism="other")
        with patch("certhead.statistics.laplace_noise", side_effect=[0, -1, 2, 3]) as draw:
            stats = release([(0, 0), (1, 1)], leaves=2, Q=1, budget=3,
                            assessment=True, layout="leaves", mechanism="laplace")
        self.assertEqual(stats, {"n": 2, "pairs": [[1, -1], [2, 4]], "T": None})
        self.assertEqual(second(stats, Q=1, layout="leaves"), F(3, 2))
        self.assertEqual([c.args[0] for c in draw.call_args_list], [F(3, 2)] * 4)

    def test_small_lattice_with_shared_T(self):
        with patch("certhead.statistics.laplace_noise", side_effect=range(-3, 4)):
            stats = release([(1, F(3, 8))], leaves=2, Q=4, budget=2,
                            assessment=True, layout="nodes", mechanism="laplace")
        self.assertEqual(stats, {"n": 1, "pairs": [[5, 6], [-1, 0], [9, 10]], "T": 7})
        self.assertEqual(second(stats, Q=4, layout="nodes"), F(7, 16))

    def test_exact_binary64_targets_including_minimum_subnormal(self):
        Q = 2**1074
        targets = [F.from_float(y) for y in (2.0**-1074, 0.1, 0.9999999999999999, 1.0)]
        records = list(enumerate(targets))
        meta = dict(leaves=4, Q=Q, layout="nodes")
        with patch("certhead.statistics.laplace_noise", return_value=0) as draw:
            stats = release(records, **meta, budget=F(1, 2), assessment=True, mechanism="laplace")
        self.assertEqual([c.args[0] for c in draw.call_args_list], [F(1, 14 * Q**2)] * 15)
        self.assertEqual(json.loads(json.dumps(stats)), stats)
        self.assertEqual(stats["pairs"][3][1], Q)
        self.assertEqual([F(b, Q**2) for a, b in stats["pairs"][-4:]], targets)
        self.assertEqual(second(stats, Q=Q, layout="nodes"),
                         sum(y * y for y in targets) / len(targets))
        head = solve(stats, **meta, leaf_cap=3, grid=4, outputs=2, ratio=F(3))
        self.assertEqual(evaluate(stats, dict(head, grid=4, ratio="3"), **meta),
                         F(head["objective"]))


if __name__ == "__main__":
    unittest.main()
