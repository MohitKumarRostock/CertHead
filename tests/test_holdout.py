"""Arithmetic and data flow checks for the disjoint, fixed holdout protocol.

The fixtures use deterministic draws to check the release pipeline, without
making any statistical or privacy claims for the mocked mechanisms.
"""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from certhead import Contract, PublicTree, fit_fixed_holdout, reconstruct, verify
from certhead import statistics as st
from certhead.optimizer import optimize


TREE = PublicTree(1, ((0, 0.5),))


def _spec(**changes):
    params = dict(encoder_id="one-dimensional", task="fixed test", mode="classification",
                  train_epsilon=2, assessment_epsilon=1, input_epsilon="log(4)",
                  risk_limit="0.4", layout="leaves", max_leaves=2, gain="0.01")
    return Contract(**(params | changes))


def _rows(role, n, inverted=False):
    for i in range(n):
        yield f"{role}-{i}", i % 2, (i % 2) ^ inverted


def _run(*, inverted=False, **settings):
    with patch("certhead.statistics.noise", return_value=0), \
            patch("certhead.statistics.laplace_noise", return_value=0):
        return fit_fixed_holdout(encoder=lambda x: (x,), tree=TREE, contract=_spec(**settings),
                                 train=_rows("train", 100),
                                 assessment=_rows("test", 200, inverted))


class TestHoldout(unittest.TestCase):
    def test_fit_precedes_assessment_and_roles_do_not_mix(self):
        with patch("certhead.holdout.optimize", wraps=optimize) as fit, \
                patch("certhead.statistics.release", wraps=st.release) as release, \
                patch("certhead.statistics.noise", return_value=0) as draw:
            def test_rows():
                # At the very first test row, the entire training release and
                # optimization must have completed, with no test noise yet.
                self.assertEqual(draw.call_count, 4)
                fit.assert_called_once()
                self.assertEqual(fit.call_args.args[0], [[50, 0], [0, 50]])
                yield from _rows("test", 200)

            run = fit_fixed_holdout(encoder=lambda x: (x,), contract=_spec(), tree=TREE,
                                    train=_rows("train", 100), assessment=test_rows())
            self.assertEqual(draw.call_count, 8)
            roles = [(c.kwargs["assessment"], c.kwargs["budget"]) for c in release.call_args_list]
            self.assertEqual(roles, [(False, 2), (True, 1)])
        opposite = _run(inverted=True)
        self.assertEqual(run.model, opposite.model)
        self.assertEqual(run.release["training"], opposite.release["training"])
        self.assertNotEqual(run.release["assessment"], opposite.release["assessment"])
        self.assertEqual(run.certificate["decision"], "MEETS_LIMIT")
        self.assertEqual(opposite.certificate["decision"], "ABOVE_LIMIT")
        self.assertEqual(F(opposite.certificate["risk"]["estimate_clipped"]), F(4, 5))
        self.assertGreaterEqual(F(opposite.certificate["optimality"]["excess_upper"]), F(3, 5))
        self.assertEqual(F(opposite.certificate["optimality"]["paired_baseline_gain_lower"]),
                         -F(3, 10) - F(22, 200))

    def test_shifted_optima_paired_improvement_and_four_certificates(self):
        for mechanism, t in [("geometric", 11), ("laplace", 9)]:
            with self.subTest(mechanism=mechanism):
                run = _run(mechanism=mechanism)
                c = run.certificate
                self.assertEqual(c["scope"], "fixed_holdout")
                self.assertEqual((c["n_train"], c["n_assessment"]), (100, 200))
                self.assertEqual(set(run.certificates),
                                 {"risk", "optimality", "training_privacy", "input_privacy"})
                self.assertEqual(run.certificates["training_privacy"]["joint_epsilon"], "2")
                self.assertEqual(run.certificates["input_privacy"]["likelihood_ratio_upper"], "4")
                self.assertEqual(c["calculation"]["sampling_radius"], "0")
                self.assertEqual(c["calculation"]["noise_radius"], t)
                self.assertEqual(c["calculation"]["failure"], {"assessment_noise": "1/20"})
                # The binary head errs with probability 1/5. Any one-leaf
                # predictor errs on half this balanced test set. Each has
                # two finest leaves with loss coefficients summing to one.
                error = F(2*t, 200)
                self.assertEqual(F(c["risk"]["exact_lower"]), F(1, 5))
                self.assertEqual(F(c["risk"]["exact_upper"]), F(1, 5) + error)
                opt = c["optimality"]
                self.assertEqual(F(opt["family_lower"]), F(1, 5) - error)
                self.assertEqual(F(opt["family_upper"]), F(1, 5) + error)
                self.assertEqual(F(opt["root_lower"]), F(1, 2) - error)
                self.assertEqual(F(opt["root_upper"]), F(1, 2) + error)
                self.assertEqual(F(opt["separate_upper"]), 2*error)
                self.assertEqual(opt["excess_upper"], "0")
                self.assertEqual(opt["summary_upper"], "1/4")
                self.assertEqual(opt["gain_decision"], "EXCLUDED")
                self.assertEqual(opt["baseline"]["decision"], "CERTIFIED")
                self.assertEqual(F(opt["separate_baseline"]["gain_lower"]), F(3, 10) - 2*error)
                self.assertEqual(F(opt["baseline"]["gain_lower"]), F(3, 10) - error)
                self.assertEqual(F(opt["baseline"]["gain_upper"]), F(3, 10) + 2*error)
                # Both constant roots attain the worst paired lower endpoint.
                # Their per-cell differences have total L1 norm 2. A repeated
                # randomized root has either that same norm or a smaller one.
                self.assertEqual(F(opt["paired_baseline_gain_lower"]), F(3, 10) - error)
                self.assertEqual(opt["baseline"]["coverage"], "19/20")
                self.assertEqual(reconstruct(run.release), run)

    def test_root_uses_the_same_restricted_catalog(self):
        run = _run(mode="probability", grid=2, catalog=[[1]], gain=None)
        opt = run.certificate["optimality"]
        # The only permitted decoder always returns 1/2. Both the root and the
        # full family have coefficient 1/4 in each of the four cells.
        self.assertEqual(run.model["ticks"], [1])
        self.assertEqual(F(opt["root_lower"]), F(1, 4) - F(11, 200))
        self.assertEqual(F(opt["root_upper"]), F(1, 4) + F(11, 200))
        self.assertIsNone(opt["summary_upper"])
        self.assertEqual(opt["paired_baseline_gain_lower"], "0")
        self.assertEqual(opt["gain_decision"], "NOT_REQUESTED")
        self.assertEqual(reconstruct(run.release), run)

    def test_public_verification_and_tampering(self):
        run = _run()
        with TemporaryDirectory() as tmp, \
                patch("certhead.statistics.release", side_effect=AssertionError("New release")):
            root = Path(tmp) / "fixed"
            run.save(root)
            self.assertEqual(verify(root), run)
            path = root / "evidence.json"
            for role in ("training", "assessment"):
                changed = deepcopy(run.release)
                changed[role]["pairs"][0][0] += 1
                path.write_text(json.dumps(changed), encoding="utf-8")
                with self.assertRaises(ValueError):
                    verify(root)
                with self.assertRaises(ValueError):
                    reconstruct(run.release | {role: None})
            with self.assertRaises(ValueError):
                reconstruct(run.release | {"pool_size": 200})

    def test_reject_bad_roles_labels_and_modes(self):
        inputs = dict(train=[("a", 1, 1)], assessment=[("b", 0, 0)], tree=TREE,
                      contract=_spec(), encoder=lambda x: (x,))
        for changes in [
            {"train": []}, {"assessment": []}, {"assessment": [("a", 0, 0)]},
            {"assessment": [("b", 0, 0.5)]}, {"train": [("c", 0, 2)]},
            {"contract": _spec(layout="nodes"), "encoder": self.fail},
            {"contract": _spec(mode="regression"), "encoder": self.fail},
        ]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                fit_fixed_holdout(**(inputs | changes))


if __name__ == "__main__":
    unittest.main()
