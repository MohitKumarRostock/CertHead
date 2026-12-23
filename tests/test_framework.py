"""Public facade, assurance checks and fail-closed deployment on tiny fixtures.

The zero-noise patches are deterministic test fixtures only. They do not test
statistical coverage or provide a private implementation.
"""

from dataclasses import replace
from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from certhead import (
    BudgetExceeded, Client, IdentityEncoder, PrivacyLedger, PublicTree,
    Requirements, Server, TaskModel, TrustworthyAI, evaluate_requirements,
    verify_assurance,
)


def _rows(prefix, n=8):
    return [(f"{prefix}-{i}", (i % 2,), i % 2) for i in range(n)]


class AssuranceTests(unittest.TestCase):
    def setUp(self):
        # Minimal exact arithmetic fixture. The outward display values differ
        # from the rational endpoints used in the comparisons.
        self.c = {
            "model_id": "model", "evidence_id": "evidence", "scope": "fixed_holdout",
            "confidence": "19/20", "joint_epsilon": "3/2", "input_epsilon": "log(4)",
            "risk": {"exact_lower": "1/7", "exact_upper": "1/3",
                     "lower": "0.1428571428", "upper": "0.3333333334"},
            "optimality": {"paired_grid_lower": "1/100", "excess_upper": "1/20"},
            "certificates": {"input_privacy": {"likelihood_ratio_upper": "4"}},
        }
        self.req = Requirements("1/3", "0.05", "1.5", "log(4)")

    def test_all_four_equalities_are_inclusive(self):
        policy = evaluate_requirements(self.c, self.req)
        self.assertEqual(policy["checks"], dict.fromkeys(("risk", "excess", "central", "local"),
                                                        "CERTIFIED"))
        self.assertTrue(policy["deployable"])
        self.assertEqual(policy["decision"], "CERTIFIED")
        self.assertEqual(policy["requirements"], {"risk": "1/3", "excess": "1/20",
                                                  "central": "3/2", "local": "log(4)"})
        self.assertEqual(policy, evaluate_requirements(self.c, self.req.to_dict()))

    def test_rejection_inconclusive_and_precedence(self):
        for field, limit, expected in (
            ("risk", "1/7", "INCONCLUSIVE"), ("risk", "1/8", "REJECTED"),
            ("excess", "1/100", "INCONCLUSIVE"), ("excess", 0, "REJECTED"),
            ("central", 1, "REJECTED"), ("local", "log(399/100)", "REJECTED"),
            ("local", "1.38", "REJECTED"), ("local", "1.39", "CERTIFIED"),
        ):
            with self.subTest(field=field, limit=limit):
                policy = evaluate_requirements(self.c, replace(self.req, **{field: limit}))
                self.assertEqual(policy["checks"][field], expected)
                self.assertEqual(policy["decision"], expected)
                self.assertEqual(policy["deployable"], expected == "CERTIFIED")
        req = replace(self.req, risk="1/7", central=1)
        policy = evaluate_requirements(self.c, req)
        self.assertEqual(policy["checks"]["risk"], "INCONCLUSIVE")
        self.assertEqual(policy["decision"], "REJECTED")
        self.assertFalse(policy["deployable"])

    def test_invalid_maxima_and_conflicting_bounds(self):
        for field, value in (("risk", -1), ("excess", "1.001"), ("local", "log(1/2)"),
                             ("central", True), ("central", "-1/10"), ("risk", "1/0")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                replace(self.req, **{field: value})
        self.c["optimality"]["paired_grid_lower"] = "1/10"
        policy = evaluate_requirements(self.c, self.req)
        self.assertEqual(policy["checks"]["excess"], "INCONCLUSIVE")
        self.assertFalse(policy["deployable"])
        self.c["risk"]["exact_lower"] = "1/2"
        with self.assertRaises(ValueError):
            evaluate_requirements(self.c, self.req)


class FrameworkTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.db = self.root / "operator.sqlite"
        self.options = dict(encoder=IdentityEncoder("fixed-feature-v1"),
                            tree=PublicTree(1, ((0, 0.5),)),
                            scope="fixed_holdout", mode="classification",
                            prediction_risk=1, optimality_tolerance=1,
                            training_privacy=1, assessment_privacy="3/2",
                            inference_privacy="log(4)", ledger=self.db,
                            cohort="cohort1", subject="subject1")

    def system(self, **overrides):
        return TrustworthyAI(**{**self.options, **overrides})

    def fit(self, system, public=None):
        with patch("certhead.statistics.noise", return_value=0):
            return system.fit(iter(_rows("train")), iter(_rows("assessment")), public=public)

    def test_shipped_api_save_verify_deploy_and_account(self):
        system = self.system()
        model = self.fit(system)
        self.assertIsInstance(model, TaskModel)
        self.assertEqual(model.decision, "CERTIFIED")
        self.assertEqual(set(model.certificates()),
                         {"input_privacy", "training_privacy", "risk", "optimality"})
        self.assertEqual(model.certificates()["input_privacy"]["likelihood_ratio_upper"], "4")
        self.assertEqual(model.certificates()["training_privacy"]["joint_epsilon"], "3/2")
        self.assertEqual(model.ledger.balance("training", "cohort1")["spent"], "3/2")
        saved = self.root / "release"
        report = model.save(saved)
        restored, policy = verify_assurance(saved, model.requirements)
        self.assertEqual(restored.model, model.bundle.model)
        self.assertEqual(report, policy)
        self.assertEqual(policy, model.verify())
        self.assertEqual(verify_assurance(saved)[1], policy)
        deployed = model.deploy(self.root / "provision")
        self.assertEqual({x.name for x in deployed.iterdir()},
                         {"assurance.json", "client.json", "server.json"})
        client = Client.load(deployed / "client.json", model.encoder,
                             encoder_id=model.encoder.encoder_id)
        server = Server.load(deployed / "server.json")
        self.assertEqual(client.model_id, policy["model_id"])
        self.assertEqual(server.model_id, policy["model_id"])
        self.assertEqual(model.ledger.status()["queries"]["reservations"], 0)
        self.assertIn(model.predict((0,)), (F(0), F(1)))
        self.assertEqual(model.ledger.balance("query", "subject1")["spent"], "4")
        with self.assertRaises(BudgetExceeded):
            model.predict((0,))
        self.assertIn(model.predict((1,), subject="subject2"), (F(0), F(1)))
        self.assertEqual(PrivacyLedger(self.db, create=False).status(),
                         {"training": {"cohorts": 1, "reservations": 1},
                          "queries": {"subjects": 2, "reservations": 2}})

    def test_real_noise_population_call_and_public_design(self):
        system = self.system(tree=None, depth=1, scope="population")
        # Risk and excess are bounded by one for every possible release.
        model = system.fit(_rows("train"), _rows("assessment"), public=_rows("public"))
        self.assertEqual(model.bundle.certificate["scope"], "population")
        self.assertEqual(model.decision, "CERTIFIED")
        self.assertEqual(model.bundle.model["tree"], self.options["tree"].to_dict())

    def test_auto_design_and_evidence_have_separate_outputs(self):
        auto = {"depths": [1], "leaf_caps": [2], "ratios": [4]}
        model = self.fit(self.system(tree=None, auto_configure=auto), _rows("public", 10))
        saved = self.root / "planned"
        model.save(saved)
        record = json.loads((saved / "public_design.json").read_text(encoding="utf-8"))
        self.assertEqual(record, model.planning)
        self.assertEqual((record["n_design"], record["n_validation"]), (8, 2))
        self.assertEqual(verify_assurance(saved, model.requirements)[1], model.verify())

    def test_inconclusive_and_rejected_models_remain_auditable(self):
        for key, limit, expected in (("risk", "1/2", "INCONCLUSIVE"),
                                     ("risk", "1/10", "REJECTED"),
                                     ("excess", 0, "INCONCLUSIVE"),
                                     ("central", 1, "REJECTED"),
                                     ("local", "log(2)", "REJECTED")):
            with self.subTest(key=key, limit=limit):
                name = key + expected
                req = replace(Requirements(1, 1, "3/2", "log(4)"), **{key: limit})
                model = self.fit(self.system(requirements=req.to_dict(), cohort=name))
                self.assertEqual(model.decision, expected)
                self.assertEqual(model.verify()["checks"][key], expected)
                self.assertFalse(model.save(self.root / name)["deployable"])
                output = self.root / ("deploy-" + name)
                with self.assertRaises(PermissionError):
                    model.deploy(output)
                self.assertFalse(output.exists())
                with self.assertRaises(PermissionError):
                    model.predict((0,))
                self.assertEqual(model.ledger.status()["queries"]["reservations"], 0)

    def test_saved_policy_substitution_and_tampered_release(self):
        model = self.fit(self.system())
        path = self.root / "release"
        policy = model.save(path)
        trusted = model.requirements
        assurance = path / "assurance.json"
        # Even a self-consistent policy substitution must fail when the
        # verifier supplies the intended policy from a separate source.
        different = replace(trusted, central=1)
        replacement = evaluate_requirements(model.bundle.certificate, different)
        assurance.write_text(json.dumps(replacement), encoding="utf-8")
        with self.assertRaises(ValueError):
            verify_assurance(path, trusted)
        for filename in ("assurance.json", "risk.json", "client.json", "evidence.json"):
            with self.subTest(filename=filename):
                assurance.write_text(json.dumps(policy), encoding="utf-8")
                target = path / filename
                original = target.read_text(encoding="utf-8")
                item = json.loads(original)
                if filename == "evidence.json":
                    item["assessment"]["pairs"][0][0] += 1
                elif filename == "client.json":
                    item["assigned"][0] = 1 - item["assigned"][0]
                else:
                    item["decision"] = "REJECTED"
                target.write_text(json.dumps(item), encoding="utf-8")
                with self.assertRaises(ValueError):
                    verify_assurance(path, trusted)
                target.write_text(original, encoding="utf-8")

    def test_memory_tampering_blocks_provision_and_prediction(self):
        model = self.fit(self.system())
        for obj, field, new in ((model.bundle.model, "ticks", [1, 1]),
                                (model.bundle.certificate, "decision", "INCONCLUSIVE")):
            with self.subTest(field=field):
                old = obj[field]
                obj[field] = new
                with self.assertRaises(ValueError):
                    model.verify()
                with self.assertRaises(ValueError):
                    model.deploy(self.root / "forbidden")
                with self.assertRaises(ValueError):
                    model.predict((0,))
                obj[field] = old
        self.assertFalse((self.root / "forbidden").exists())
        self.assertEqual(model.ledger.status()["queries"]["reservations"], 0)

    def test_rejects_unbound_encoder_and_invalid_scope(self):
        for kwargs in ({"encoder": None}, {"encoder_id": "wrong-id"}, {"scope": "unknown"},
                       {"mode": "regression"}, {"layout": "nodes"}, {"depth": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.system(**kwargs)
        model = self.fit(self.system())
        replaced = replace(model, encoder=IdentityEncoder("different-version"))
        with self.assertRaises(ValueError):
            replaced.predict((0,))
        self.assertEqual(model.ledger.status()["queries"]["reservations"], 0)

    def test_public_design_failure_before_reservation_and_role_collision_after(self):
        system = self.system(tree=None, depth=1)
        for public in (None, _rows("public") * 2):
            with self.assertRaises(ValueError):
                self.fit(system, public)
        self.assertEqual(system.ledger.status()["training"]["reservations"], 0)
        with self.assertRaises(ValueError):
            self.fit(system, _rows("train"))
        self.assertEqual(system.ledger.status()["training"]["reservations"], 1)

        def must_not_read():
            raise AssertionError("Protected data accessed before budget check")
            yield

        with self.assertRaises(BudgetExceeded):
            self.system().fit(must_not_read(), must_not_read())

    def test_failed_query_is_not_refunded(self):
        model = self.fit(self.system())
        with self.assertRaises(ValueError):
            model.predict((0, 1))  # Tree expects a one-dimensional representation.
        with self.assertRaises(BudgetExceeded):
            model.predict((0,))
        self.assertEqual(model.ledger.balance("query", "subject1")["remaining"], "1")


if __name__ == "__main__":
    unittest.main()
