"""Persistent, pre-spent pure-DP accounting and concurrent access."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from decimal import Decimal
from fractions import Fraction as F
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from certhead.ledger import BudgetExceeded, LedgerError, LimitMismatch, PrivacyLedger


class LedgerTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "private" / "costs.sqlite"
        self.ledger = PrivacyLedger(self.path)

    def test_disjoint_max_then_sequential_sum_across_instances(self):
        first = self.ledger.reserve_training("group-1", train_epsilon=F(1, 3),
                                             assessment_epsilon="0.25", limit="2/3")
        self.assertEqual(first, dict(id=1, kind="training", charge="1/3", spent="1/3",
                                     limit="2/3", remaining="1/3"))
        ledger = PrivacyLedger(self.path, create=False)
        second = ledger.reserve_training("group-1", train_epsilon=0,
                                         assessment_epsilon="1/3", limit="4/6")
        self.assertEqual(second["spent"], "2/3")
        self.assertEqual(second["remaining"], "0")
        with self.assertRaises(BudgetExceeded):
            self.ledger.reserve_training("group-1", train_epsilon="1/1000000000000000000",
                                         assessment_epsilon=0, limit="2/3")
        self.assertEqual(ledger.status()["training"], {"cohorts": 1, "reservations": 2})
        other = self.ledger.reserve_training("group-2", train_epsilon="0.1",
                                              assessment_epsilon=Decimal("0.3"), limit="0.3")
        self.assertEqual(other["spent"], "3/10")
        self.assertEqual(ledger.status()["training"], {"cohorts": 2, "reservations": 3})

    def test_multiplicative_exact_boundary_and_independent_keys(self):
        a = self.ledger.reserve_query("item-1", ratio="3/2", limit="2.25")
        self.assertEqual(a["remaining"], "3/2")
        b = PrivacyLedger(self.path).reserve_query("item-1", ratio=F(3, 2), limit="9/4")
        self.assertEqual((b["spent"], b["remaining"]), ("9/4", "1"))
        with self.assertRaises(BudgetExceeded):
            self.ledger.reserve_query("item-1", ratio=F(10**60+1, 10**60), limit="9/4")
        same = self.ledger.reserve_query("item-1", ratio=1, limit="9/4")
        self.assertEqual(same["spent"], "9/4")
        self.ledger.reserve_query("item-2", ratio=3, limit=3)
        # Identical labels in distinct accounting domains must never interact.
        self.ledger.reserve_training("item-1", train_epsilon=1, assessment_epsilon=1, limit=1)
        self.assertEqual(self.ledger.status(), {
            "training": {"cohorts": 1, "reservations": 1},
            "queries": {"subjects": 2, "reservations": 4},
        })

    def test_predeclared_limits_and_rejection_are_atomic(self):
        self.ledger.declare_query("device", limit=3)
        self.ledger.declare_training("images", limit=1)
        self.ledger.declare_training("images", limit="1.00")
        original = self.ledger.status()
        with self.assertRaises(LimitMismatch):
            self.ledger.reserve_query("device", ratio=2, limit=4)
        with self.assertRaises(LimitMismatch):
            self.ledger.declare_training("images", limit="0.5")
        with self.assertRaises(BudgetExceeded):
            self.ledger.reserve_training("images", train_epsilon=2, assessment_epsilon=1, limit=1)
        with self.assertRaises(BudgetExceeded):
            self.ledger.reserve_query("new", ratio=4, limit=3)
        self.assertEqual(self.ledger.status(), original)
        self.assertEqual(self.ledger.reserve_query("device", ratio=3, limit=3)["id"], 1)

    def test_no_refund_on_downstream_failure(self):
        def interrupted_run():
            self.ledger.reserve_query("job", ratio=5, limit=5)
            raise InterruptedError("Model execution failed")
        with self.assertRaises(InterruptedError):
            interrupted_run()
        restarted = PrivacyLedger(self.path, create=False)
        with self.assertRaises(BudgetExceeded):
            restarted.reserve_query("job", ratio=5, limit=5)
        self.assertEqual(restarted.status()["queries"]["reservations"], 1)

    def test_balance_is_a_read_only_snapshot(self):
        self.assertIsNone(self.ledger.balance("query", "item"))
        self.assertEqual(self.ledger.status()["queries"]["subjects"], 0)
        self.ledger.declare_query("item", limit=9)
        self.ledger.declare_training("item", limit="3/2")
        self.assertEqual(self.ledger.balance("training", "item"),
                         {"spent": "0", "limit": "3/2", "remaining": "3/2"})
        self.assertEqual(self.ledger.balance("query", "item"),
                         {"spent": "1", "limit": "9", "remaining": "9"})
        self.ledger.reserve_query("item", ratio="3/2", limit=9)
        self.ledger.reserve_training("item", train_epsilon=1, assessment_epsilon=1, limit="3/2")
        current = self.ledger.status()
        other = PrivacyLedger(self.path, create=False)
        self.assertEqual(other.balance("training", "item"),
                         {"spent": "1", "limit": "3/2", "remaining": "1/2"})
        self.assertEqual(other.balance("query", "item"),
                         {"spent": "3/2", "limit": "9", "remaining": "6"})
        with self.assertRaises(ValueError):
            other.balance("unknown", "item")
        self.assertEqual(other.status(), current)

    def test_concurrent_first_open_and_last_budget_unit(self):
        # Each worker opens an independent connection to a common local file.
        shared_path = self.path.with_name("race.sqlite")
        workers = 8
        start = Barrier(workers)

        def attempt(_):
            start.wait(timeout=20)
            ledger = PrivacyLedger(shared_path)
            try:
                return ledger.reserve_query("shared", ratio=2, limit=8)
            except BudgetExceeded:
                return None

        with ThreadPoolExecutor(max_workers=workers) as pool:
            outcomes = list(pool.map(attempt, range(workers)))
        receipts = [r for r in outcomes if r is not None]
        self.assertEqual(sorted(r["id"] for r in receipts), [1, 2, 3])
        self.assertEqual(sorted(r["spent"] for r in receipts), ["2", "4", "8"])
        final = PrivacyLedger(shared_path).status()
        self.assertEqual(final["queries"], {"subjects": 1, "reservations": 3})

    def test_no_key_text_in_receipt_database_or_status(self):
        token = "private-token-dc470179f10a42"
        receipt = self.ledger.reserve_query(token, ratio=2, limit=3)
        self.ledger.reserve_training(token, train_epsilon=1, assessment_epsilon=1, limit=3)
        with self.assertRaises(BudgetExceeded) as caught:
            self.ledger.reserve_query(token, ratio=2, limit=3)
        self.assertNotIn(token, str(caught.exception))
        self.assertNotIn(token, json.dumps([receipt, self.ledger.status()]))
        for file in self.path.parent.iterdir():
            self.assertNotIn(token.encode(), file.read_bytes())
        if os.name == "posix":
            self.assertEqual(self.path.stat().st_mode & 0o077, 0)

    def test_bad_parameters_fail_without_charges(self):
        for invalid in [0, -1, 2.0, True, "1/0", "NaN", "1e999999999", "0.999",
                        Decimal("Infinity"), None]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.ledger.reserve_query("unit", ratio=invalid, limit=3)
        for key in ["", " ", "trailing ", "person@example.com", "a"*257, None, 42]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.ledger.reserve_query(key, ratio=1, limit=2)
        for train, assessment in [(0, 0), (-1, 1), (1, -1), (1, True)]:
            with self.assertRaises(ValueError):
                self.ledger.reserve_training("team", train_epsilon=train,
                                             assessment_epsilon=assessment, limit=4)
        with self.assertRaises(ValueError):
            PrivacyLedger(":memory:")
        self.assertEqual(self.ledger.status()["queries"]["subjects"], 0)
        self.assertEqual(self.ledger.status()["training"]["cohorts"], 0)

    def test_missing_replaced_or_corrupt_storage_blocks_reservation(self):
        self.path.unlink()
        with self.assertRaises(LedgerError):
            self.ledger.reserve_query("unit", ratio=2, limit=4)
        with self.assertRaises(LedgerError):
            PrivacyLedger(self.path, create=False)
        self.assertFalse(self.path.exists())
        PrivacyLedger(self.path)
        with self.assertRaises(LedgerError):
            self.ledger.reserve_query("unit", ratio=2, limit=4)
        for bad in [b"", b"not a database"]:
            self.path.write_bytes(bad)
            with self.assertRaises(LedgerError):
                PrivacyLedger(self.path)
            self.assertEqual(self.path.read_bytes(), bad)

    def test_storage_error_rolls_back_without_authorization(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("""CREATE TRIGGER deny BEFORE INSERT ON reservations
                          BEGIN SELECT RAISE(ABORT, 'test fault'); END""")
        with self.assertRaises(LedgerError):
            self.ledger.reserve_query("unit", ratio=2, limit=4)
        self.assertEqual(self.ledger.status()["queries"], {"subjects": 0, "reservations": 0})


if __name__ == "__main__":
    unittest.main()
