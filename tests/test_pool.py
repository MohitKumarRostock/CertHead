"""Fixed-pool access, stopping and verification on public test fixtures.

Only these tests fix the sample and replace private draws with zero. This
checks deterministic behavior, not statistical coverage or privacy.
"""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from certhead import Contract, PublicTree, fit_pool, reconstruct, verify


SIZE = 256
CHOSEN = list(range(SIZE - 1, 0, -2))  # deliberately not a prefix
RESERVED = set(range(SIZE)) - set(CHOSEN)
TREE = PublicTree(1, ())


def _spec(**changes):
    settings = dict(encoder_id="one-v1", task="fixed population", mode="probability",
                    train_epsilon="3/2", assessment_epsilon=1, input_epsilon="log(4)",
                    risk_limit="0.2", grid=1, max_outputs=1, max_leaves=1,
                    layout="leaves", gain="0.1")
    return Contract(**(settings | changes))


def _anchor(tick):
    return {"ticks": [tick], "segments": [[0, 1, 0]]}


def _fit(*, rule=2, tick=1, benchmark="finite", allow_reserve=False,
         reserve_label=0, duplicate=False, **settings):
    reads = []

    def fetch(i):
        if i in RESERVED and not allow_reserve:
            raise AssertionError("The stopped procedure read a reserved record")
        reads.append(i)
        key = SIZE-1 if duplicate and i in RESERVED else i
        return f"private-key-{key}", i, reserve_label if i in RESERVED else 0

    with patch("certhead.pool.secrets.SystemRandom.sample", return_value=CHOSEN.copy()) as sample, \
            patch("certhead.statistics.noise", return_value=0), \
            patch("certhead.statistics.laplace_noise", return_value=0):
        result = fit_pool(encoder=lambda x: (x,), tree=TREE, contract=_spec(**settings),
                          pool_size=SIZE, assessment_size=len(CHOSEN), read_record=fetch,
                          public=_anchor(tick), rule=rule, benchmark=benchmark)
    sample.assert_called_once_with(range(SIZE), len(CHOSEN))
    return result, reads


class TestPool(unittest.TestCase):
    def test_rule_two_skips_what_rule_zero_reads(self):
        # All labels are zero. The public predictor always emits one.
        stopped, stop_reads = _fit(rule=2)
        trained, train_reads = _fit(rule=0, allow_reserve=True)
        self.assertEqual(stop_reads, CHOSEN)
        self.assertEqual(train_reads[:len(CHOSEN)], CHOSEN)
        self.assertCountEqual(train_reads[len(CHOSEN):], RESERVED)
        self.assertEqual(stopped.release["assessment"], trained.release["assessment"])
        self.assertIsNone(stopped.release["training"])
        self.assertEqual(trained.release["training"]["n"], len(RESERVED))
        for run, source, count in [(stopped, "assessment", 0),
                                   (trained, "training", len(RESERVED))]:
            c = run.certificate
            plan = c["calculation"]
            self.assertTrue(plan["rules"]["rule0"]["train"])
            self.assertFalse(plan["rules"]["rule2"]["train"])
            self.assertEqual(plan["returned"], source)
            self.assertEqual(plan["reserved_accessed"], count)
            self.assertEqual(c["n_train"], count)
            self.assertEqual(c["n_assessment"], len(CHOSEN))
            self.assertEqual(c["pool_size"], SIZE)
            self.assertEqual(c["scope"], "fixed_pool")
            self.assertEqual(run.model["ticks"], [0])
            self.assertEqual(c["optimality"]["gain_decision"], "EXCLUDED")
            self.assertEqual(F(c["optimality"]["excess_upper"]), 0)
            self.assertLessEqual(F(c["risk"]["lower"]), 0)
            self.assertEqual(F(c["joint_epsilon"]), F(3, 2))
            self.assertEqual(set(run.certificates),
                             {"risk", "optimality", "training_privacy", "input_privacy"})
            self.assertEqual(run.certificates["training_privacy"]["training_performed"],
                             bool(count))
            self.assertNotIn("private-key-", json.dumps([run.release, c]))
            self.assertEqual(reconstruct(run.release), run)

    def test_tied_anchors_and_strict_grid_allowance(self):
        # The public and assessment fits coincide. Finite excess is zero.
        # When all summary predictors count, the grid allowance is 1/4.
        finite, _ = _fit(tick=0, gain="1/4")
        self.assertEqual(finite.certificate["calculation"]["returned"], "public")
        self.assertEqual(finite.certificate["calculation"]["decision"]["upper"], "0")
        tied, reads = _fit(tick=0, gain="1/4", benchmark="summaries", allow_reserve=True)
        self.assertEqual(tied.certificate["calculation"]["decision"],
                         {"anchor": "public", "upper": "1/4", "train": True})
        self.assertCountEqual(reads, range(SIZE))
        self.assertEqual(tied.certificate["optimality"]["gain_decision"], "UNRESOLVED")
        stopped, reads = _fit(tick=0, gain="0.2500000000001", benchmark="summaries")
        self.assertEqual(reads, CHOSEN)
        self.assertEqual(stopped.certificate["calculation"]["returned"], "public")
        self.assertEqual(stopped.certificate["optimality"]["gain_decision"], "EXCLUDED")

    def test_training_uses_only_the_reserved_labels(self):
        # This deliberately unrepresentative sample exercises data routing.
        # The training branch must fit the opposite label from the assessment fit.
        run, _ = _fit(rule=0, allow_reserve=True, reserve_label=1)
        self.assertEqual(run.release["assessment"]["pairs"], [[len(CHOSEN), 0]])
        self.assertEqual(run.release["training"]["pairs"], [[0, len(RESERVED)]])
        self.assertEqual(run.model["ticks"], [1])
        with self.assertRaises(ValueError):
            _fit(rule=0, allow_reserve=True, duplicate=True)

    def test_restricted_catalog_can_exclude_training_despite_high_risk(self):
        # Only the wrong constant is allowed. Fit quality and the value of
        # further training are separate decisions, for both release methods.
        for mechanism in ("geometric", "laplace"):
            with self.subTest(mechanism=mechanism):
                run, reads = _fit(catalog=[[1]], mechanism=mechanism)
                self.assertEqual(reads, CHOSEN)
                self.assertEqual(run.model["ticks"], [1])
                self.assertEqual(run.certificate["decision"], "ABOVE_LIMIT")
                opt = run.certificate["optimality"]
                self.assertEqual(opt["gain_decision"], "EXCLUDED")
                self.assertEqual(opt["excess_upper"], "0")
                self.assertIsNone(opt["summary_upper"])
                self.assertEqual(reconstruct(run.release), run)

    def test_replay_rejects_invalid_branch_evidence(self):
        stopped, _ = _fit()
        trained, _ = _fit(rule=0, allow_reserve=True)
        extra = deepcopy(stopped.release)
        extra["training"] = trained.release["training"]
        absent = deepcopy(trained.release)
        absent["training"] = None
        incomplete = deepcopy(trained.release)
        incomplete["training"]["n"] -= 1
        for altered in (extra, absent, incomplete):
            with self.assertRaises(ValueError):
                reconstruct(altered)

    def test_verify_saved_files_without_resampling(self):
        for rule in (0, 2):
            run, _ = _fit(rule=rule, allow_reserve=(rule == 0))
            with self.subTest(rule=rule), TemporaryDirectory() as tmp:
                root = Path(tmp) / "bundle"
                run.save(root)
                with patch("certhead.pool.secrets.SystemRandom.sample",
                           side_effect=AssertionError("Verification resampled")), \
                        patch("certhead.statistics.release",
                              side_effect=AssertionError("Verification drew fresh noise")):
                    self.assertEqual(verify(root), run)
                    for key in run.certificates:
                        path = root / (key + ".json")
                        original = path.read_text(encoding="utf-8")
                        changed = json.loads(original)
                        changed["pool_size"] = SIZE + 1
                        path.write_text(json.dumps(changed), encoding="utf-8")
                        with self.assertRaises(ValueError):
                            verify(root)
                        path.write_text(original, encoding="utf-8")
                    path = root / "evidence.json"
                    changed = json.loads(path.read_text(encoding="utf-8"))
                    changed["assessment"]["pairs"][0][0] += 1
                    path.write_text(json.dumps(changed), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        verify(root)

    def test_invalid_protocol_rejected_before_access(self):
        def reject_read(i):
            self.fail("Invalid protocol must fail before reading records")

        base = dict(encoder=lambda x: (x,), tree=TREE, contract=_spec(), pool_size=SIZE,
                    assessment_size=len(CHOSEN), read_record=reject_read, public=_anchor(1))
        for changes in [{"rule": 1}, {"assessment_size": SIZE}, {"assessment_size": 0},
                        {"benchmark": "unknown"}, {"public": _anchor(2)},
                        {"contract": _spec(layout="nodes")}, {"contract": _spec(gain=None)},
                        {"contract": _spec(catalog=[[0]])},
                        {"contract": _spec(catalog=[[1]]), "benchmark": "summaries"},
                        {"contract": _spec(mode="regression")}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                fit_pool(**(base | changes))


if __name__ == "__main__":
    unittest.main()
