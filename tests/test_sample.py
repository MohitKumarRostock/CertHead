"""Fixed empirical risk and post-selection bounds from a single count release.

All fixtures are synthetic. Mock draws are only for checking exact arithmetic.
"""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from certhead import Contract, PublicTree, fit_sample, reconstruct, verify
from certhead import statistics as st


TREE = PublicTree(1, ((0, 0.5),))


def _spec(**changes):
    defaults = dict(encoder_id="one-dimensional", task="binary fixed sample",
                    mode="classification", train_epsilon=5, assessment_epsilon=1,
                    input_epsilon="log(4)", risk_limit="0.4", max_leaves=2,
                    layout="leaves", gain="0.01")
    return Contract(**(defaults | changes))


def _rows():
    for i in range(200):
        yield f"private-{i}", i % 2, i % 2


def _fit(**kwargs):
    return fit_sample(encoder=lambda x: (x,), tree=TREE, contract=_spec(**kwargs),
                      records=_rows())


class TestFixedSample(unittest.TestCase):
    def test_one_release_and_no_sampling_allowance(self):
        for mechanism, t in [("geometric", 11), ("laplace", 9)]:
            with self.subTest(mechanism=mechanism), \
                    patch("certhead.statistics.noise", return_value=0) as geom, \
                    patch("certhead.statistics.laplace_noise", return_value=0) as laplace, \
                    patch("certhead.statistics.release", wraps=st.release) as release:
                run = _fit(mechanism=mechanism)
                release.assert_called_once()
                self.assertTrue(release.call_args.kwargs["assessment"])
                self.assertEqual(release.call_args.kwargs["budget"], 1)
                self.assertEqual((geom.call_count, laplace.call_count),
                                 (4, 0) if mechanism == "geometric" else (0, 4))
                self.assertIsNone(run.release["training"])
                self.assertEqual(run.release["assessment"]["pairs"], [[100, 0], [0, 100]])
                self.assertNotIn("private-", json.dumps(run.release))
                c = run.certificate
                self.assertEqual(c["scope"], "fixed_sample")
                self.assertEqual((c["n_train"], c["n_assessment"]), (0, 200))
                self.assertEqual(c["joint_epsilon"], "1")
                self.assertIsNone(run.certificates["training_privacy"]["training"])
                calc = c["calculation"]
                self.assertEqual(calc["failure"], {"assessment_noise": "1/20"})
                self.assertEqual(calc["sampling_radius"], "0")
                self.assertEqual(calc["noise_radius"], t)
                self.assertEqual(F(calc["omega"]), t)

                # RR emits the wrong label with probability 1/5. Each leaf's
                # coefficients sum to one, giving a noise radius of 2t/n.
                r, opt = c["risk"], c["optimality"]
                self.assertEqual(run.model["ticks"], [0, 1])
                self.assertEqual(run.model["segments"], [[0, 1, 0], [1, 2, 1]])
                error = F(2*t, 200)
                self.assertEqual(F(r["estimate_clipped"]), F(1, 5))
                self.assertEqual(F(r["exact_lower"]), F(1, 5))  # known loss minimum
                self.assertEqual(F(r["exact_upper"]), F(1, 5) + error)
                self.assertEqual(F(opt["family_lower"]), F(1, 5) - error)
                self.assertEqual(F(opt["family_upper"]), F(1, 5) + error)
                self.assertEqual(F(opt["separate_upper"]), 2*error)
                self.assertEqual(opt["paired_grid_upper"], "0")
                self.assertEqual(opt["excess_upper"], "0")
                self.assertEqual(opt["benchmark"], "finite")
                self.assertEqual(opt["gain_decision"], "EXCLUDED")
                self.assertEqual(F(opt["summary_upper"]), F(1, 4))

    def test_signed_counts_and_original_sample_denominator(self):
        with patch("certhead.statistics.noise", side_effect=[1, -2, -2, 1]):
            run = _fit(gain=None)
        self.assertEqual(run.release["assessment"]["pairs"], [[101, -2], [-2, 101]])
        estimate = (202*F(1, 5) - 4*F(4, 5))/200
        r = run.certificate["risk"]
        self.assertEqual(F(r["estimate_clipped"]), estimate)
        self.assertEqual(F(r["exact_upper"]), estimate + F(22, 200))
        self.assertEqual(run.certificate["optimality"]["gain_decision"], "NOT_REQUESTED")

    def test_single_record_and_restricted_probability_grid(self):
        # Every allowed prediction is 1/2, so every binary loss is exactly 1/4.
        with patch("certhead.statistics.noise", return_value=0):
            run = fit_sample(encoder=lambda x: (x,), tree=TREE,
                             contract=_spec(mode="probability", grid=2, catalog=[[1]]),
                             records=[("one", 1, 0)])
        self.assertEqual(run.model["ticks"], [1])
        r, opt = run.certificate["risk"], run.certificate["optimality"]
        self.assertEqual((r["exact_lower"], r["exact_upper"]), ("1/4", "1/4"))
        self.assertEqual(opt["paired_grid_upper"], "0")
        self.assertIsNone(opt["summary_upper"])
        self.assertEqual(reconstruct(run.release), run)

    def test_replay_saved_bundle_and_reject_incompatible_evidence(self):
        with patch("certhead.statistics.noise", return_value=0):
            run = _fit()
        with TemporaryDirectory() as tmp, \
                patch("certhead.statistics.release", side_effect=AssertionError("New release")):
            root = Path(tmp) / "sample"
            run.save(root)
            self.assertEqual(verify(root), run)
            path = root / "evidence.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["assessment"]["pairs"][0][0] += 1
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify(root)
        for changes in [{"training": run.release["assessment"]}, {"pool_size": 200}]:
            with self.assertRaises(ValueError):
                reconstruct(run.release | changes)
        invalid = deepcopy(run.release)
        invalid["assessment"]["T"] = 0
        with self.assertRaises(ValueError):
            reconstruct(invalid)

    def test_invalid_inputs(self):
        for rows in [[], [("a", 1, 0.5)], [("a", 1, 1), ("a", 0, 0)]]:
            with self.assertRaises(ValueError):
                fit_sample(encoder=lambda x: (x,), tree=TREE, contract=_spec(), records=rows)
        for changes in [{"mode": "regression"}, {"layout": "nodes"}]:
            with self.assertRaises(ValueError):
                fit_sample(encoder=self.fail, tree=TREE, contract=_spec(**changes),
                           records=_rows())


if __name__ == "__main__":
    unittest.main()
