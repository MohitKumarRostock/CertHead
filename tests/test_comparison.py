"""Direct endpoint, width, coverage and exact threshold checks for §5.2."""
import json
import unittest
from fractions import Fraction as F
from itertools import product

from certhead.comparison import class_widths, compare, gain_widths, union_failure


class TestComparison(unittest.TestCase):
    def setUp(self):
        self.inputs = dict(baseline_lower="0.20", baseline_upper="0.22",
                           candidate_lower="0.15", fitted_upper="0.19",
                           gain="0.01", failure="1/20")

    def evaluate(self, **changes):
        return compare(**(self.inputs | changes))

    def test_boundary_decisions_and_json(self):
        result = self.evaluate()
        self.assertEqual(result, {
            "decision": "CERTIFIED", "gain_lower": "1/100",
            "gain_upper": "7/100", "gain": "1/100",
            "failure": "1/20", "coverage": "19/20",
        })
        self.assertEqual(json.loads(json.dumps(result)), result)
        tick = F(1, 10**45)
        for gamma, expected in [
            (F(1, 100) + tick, "UNRESOLVED"),
            (F(7, 100), "UNRESOLVED"),
            (F(7, 100) + tick, "EXCLUDED"),
        ]:
            self.assertEqual(self.evaluate(gain=gamma)["decision"], expected)

    def test_paper_score_vs_coordinate_fixed_sample(self):
        # §9.4 and Table 4, same simultaneous event for both trees.
        result = self.evaluate(baseline_lower="0.23081588", baseline_upper="0.23412516",
                               candidate_lower="0.22609378", fitted_upper="0.22934978",
                               failure="0.01")
        self.assertEqual(F(result["gain_lower"]), F("0.00146610"))
        self.assertEqual(F(result["gain_upper"]), F("0.00803138"))
        self.assertEqual(result["decision"], "EXCLUDED")
        extended = self.evaluate(baseline_lower="0.23081588", baseline_upper="0.23412516",
                                 candidate_lower=F("0.22609378") - F(1, 400),
                                 fitted_upper="0.22934978", failure="0.01")
        self.assertEqual(F(extended["gain_upper"]), F("0.01053138"))
        self.assertEqual(extended["decision"], "UNRESOLVED")

    def test_non_nested_families_have_signed_gains(self):
        result = self.evaluate(candidate_lower="0.4", fitted_upper=1, failure=0)
        self.assertEqual(result["decision"], "EXCLUDED")
        self.assertEqual(result["gain_lower"], "-4/5")
        self.assertEqual(result["gain_upper"], "-9/50")
        self.assertEqual(result["coverage"], "1")

    def test_widths_and_coverage(self):
        b = class_widths(sigma="0.02", eta="0.03", rho="0.01", approximation="0.01")
        self.assertEqual(b, {"minus": "1/10", "plus": "11/100"})
        widths = gain_widths(baseline_minus=b["minus"], baseline_plus=b["plus"],
                             candidate_minus="0.02", fitted_plus="0.03",
                             train_excess="0.04", extra_failure="0.01")
        output = self.evaluate(widths=widths, failure=union_failure("0.02", "0.03"))
        self.assertEqual(output["decision"], self.evaluate()["decision"])
        self.assertEqual(output["coverage"], "19/20")
        detail = output["widths"]
        self.assertEqual(detail["coverage"], "47/50")
        self.assertEqual(detail["failure"], "3/50")
        self.assertEqual(detail["certify_if_fitted_gain_at_least"], "7/50")
        self.assertEqual(detail["certify_if_class_gain_at_least"], "9/50")
        self.assertEqual(detail["exclude_if_class_gain_below"], "-3/25")
        self.assertEqual(json.loads(json.dumps(output)), output)

    def test_gain_implications_exhaustively(self):
        values = tuple(F(k, 4) for k in range(5))
        gamma = F(1, 4)
        widths = gain_widths(baseline_minus=F(1, 4), baseline_plus=0, candidate_minus=0,
                             fitted_plus=F(1, 4), train_excess=F(1, 4))
        # Every configuration on this grid satisfying the declared slacks.
        for lb, b, c, fit, uf in product(values, repeat=5):
            if not (lb <= b <= lb+gamma and c <= fit <= c+gamma and fit <= uf <= fit+gamma):
                continue
            result = compare(baseline_lower=lb, baseline_upper=b,
                             candidate_lower=c, fitted_upper=uf,
                             gain=gamma, failure=0, widths=widths)
            w = result["widths"]
            self.assertLessEqual(F(result["gain_lower"]), b-fit)
            self.assertLessEqual(b-fit, b-c)
            self.assertLessEqual(b-c, F(result["gain_upper"]))
            if b-fit >= F(w["certify_if_fitted_gain_at_least"]) or (
                    b-c >= F(w["certify_if_class_gain_at_least"])):
                self.assertEqual(result["decision"], "CERTIFIED")
            if b-c < F(w["exclude_if_class_gain_below"]):
                self.assertEqual(result["decision"], "EXCLUDED")

    def test_bad_values(self):
        for changes in [
            {"baseline_lower": 1}, {"candidate_lower": "0.2"}, {"baseline_upper": "1.01"},
            {"fitted_upper": -1}, {"failure": 1}, {"failure": "-0.01"}, {"gain": 0},
            {"gain": 0.01}, {"gain": "1/0"}, {"gain": True}, {"gain": "NaN"},
            {"widths": []}, {"widths": {"fitted_plus": 0}},
        ]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.evaluate(**changes)
        with self.assertRaises(ValueError):
            class_widths(sigma=0, eta=-1, rho=0)
        with self.assertRaises(ValueError):
            union_failure("0.5", "0.5")
        with self.assertRaises(ValueError):
            self.evaluate(widths=gain_widths(
                baseline_minus=0, baseline_plus=0, candidate_minus=0, fitted_plus=0,
                train_excess=0, extra_failure="0.95"))


if __name__ == "__main__":
    unittest.main()
