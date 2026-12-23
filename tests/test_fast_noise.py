"""Check exact probability masses and deterministic branches of the sampler."""

import unittest
from fractions import Fraction as F
from unittest.mock import patch

from certhead.privacy import _power_coin, beta, noise


class TestFastNoise(unittest.TestCase):
    def test_power_coin_exact_probability(self):
        # Exhaust every possible number of successes. Use the last accepting
        # and first rejecting integer at each boundary to catch off-by-one errors.
        for a, b in ((1, 2), (9, 10), (17, 20), (97, 100)):
            for k in range(b // (b-a) + 1):
                accept = F(0)
                tail = F(1)
                successes = []
                for t in range(k + 1):
                    width = b * (t + 1)
                    threshold = (k - t) * (b - a)
                    p = F(threshold, width)
                    if p < 1:
                        draws = successes + ([threshold] if t < k else [])
                        with patch("certhead.privacy.secrets.randbelow", side_effect=draws) as rng:
                            outcome = _power_coin(a, b, k)
                        self.assertEqual([c.args[0] for c in rng.call_args_list],
                                         [b * i for i in range(1, len(draws) + 1)])
                        if outcome:
                            accept += tail * (1 - p)
                    tail *= p
                    successes.append(threshold - 1)
                self.assertEqual(accept, F(a, b)**k)
        with self.assertRaises(ValueError):
            _power_coin(9, 10, 11)

    def test_small_parameters(self):
        with patch("certhead.privacy.secrets.randbelow", side_effect=[0, 1, 2, 2]):
            self.assertEqual(noise(F(2, 3)), 2)
        for invalid in (0, 1, F(-1, 3), F(5, 2)):
            with self.assertRaises(ValueError):
                noise(invalid)

    def test_large_blocks_rejection_and_both_signs(self):
        for param in (F(15, 16), beta(23 * 1024**2, F(1, 100))):
            # Here b-a=1, so a block contains b trials. These scripted draws
            # work for both 16 and over two billion trials per block.
            b = param.denominator
            continue_block = [0, 0, b-2]
            end_blocks = [0, b-1]
            reject_last = [b-1, 0, b-2]
            long = continue_block * 2 + end_blocks + reject_last + [7, 7]
            short = end_blocks + [5, 5]
            for draws, sign in ((long + short, 1), (short + long, -1)):
                with patch("certhead.privacy.secrets.randbelow", side_effect=draws) as rng:
                    self.assertEqual(noise(param), sign * (2 * b + 2))
                self.assertEqual(rng.call_count, len(draws))
                for call, draw in zip(rng.call_args_list, draws):
                    self.assertLess(draw, call.args[0])
                    self.assertLessEqual(call.args[0], 3 * b)

    def test_zero_remainder_and_nonintegral_mean(self):
        # For beta=97/100 the block has floor(100/3)=33 trials. An immediate
        # failure (draw 99) continues the block coin. Six blocks then stop.
        one = [99] * 6 + [0, 96] + [0]
        two = [0, 96] + [32, 96]
        with patch("certhead.privacy.secrets.randbelow", side_effect=one + two):
            self.assertEqual(noise(F(97, 100)), 6 * 33 - 32)


if __name__ == "__main__":
    unittest.main()
