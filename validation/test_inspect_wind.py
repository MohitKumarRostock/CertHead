"""Project checks for the standalone reader, using only the public fixture."""
from pathlib import Path
import json
from subprocess import run
import sys
import unittest

from benchmark import DECISIONS, EXPECTED, HEADS, WHEEL
from inspect_wind import WHEEL_SHA256, classify, decisions, replay

HERE = Path(__file__).resolve().parent
FIXTURE = HERE.parent / "src" / "certhead" / "borne_run"


class WindInspection(unittest.TestCase):
    def setUp(self):
        self.history, self.protocol, self.receipts = [
            json.loads((FIXTURE / name).read_bytes())
            for name in ("history.json", "protocol.json", "receipts.json")
        ]
        self.journal = (FIXTURE / "journal.txt").read_bytes()

    def inspect(self):
        return replay(self.history, self.protocol, self.receipts, self.journal)

    def test_public_record(self):
        self.assertEqual(WHEEL_SHA256, WHEEL.split("sha256:")[1])
        summary = self.inspect()
        for field in ("assessed", "passed", "reports", "journal_entries", "requests",
                      "served", "joined", "expired"):
            self.assertEqual(summary[field], EXPECTED[field])
        self.assertEqual(summary["heads"], HEADS)
        self.assertEqual(summary["decisions"], DECISIONS)
        self.assertEqual(summary["expired_days"], 9)
        self.assertEqual(summary["certificates_checked"], 540)
        self.assertEqual(summary["pending"], 370)
        self.assertEqual(summary["review_flags"], 377)

    def test_non_wheel_rejected_without_traceback(self):
        result = run([sys.executable, "-I", str(HERE / "inspect_wind.py"), str(__file__)],
                     capture_output=True, text=True, timeout=20)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("SHA-256", result.stderr)
        self.assertNotIn(str(HERE), result.stderr)

    def test_bounds_control_classification(self):
        selected = self.history["events"][0]["reports"][6]
        # The displayed relative improvement stays positive, but the margin fails.
        selected["margin"]["lower"] = "-1/100"
        with self.assertRaises(ValueError):
            classify(selected)
        # Non-selected candidates must also be checked.
        other = self.history["events"][0]["reports"][0]
        other["certificates"]["local"]["delta"] = "1/100"
        with self.assertRaises(ValueError):
            classify(other)

    def test_strict_savings(self):
        selected = self.history["events"][0]["reports"][6]
        selected["certificates"]["cost_saving"]["lower"] = "0"
        with self.assertRaises(ValueError):
            classify(selected)

    def test_two_positive_periods_required(self):
        # One challenger now only ties the switching threshold in period two.
        second = self.history["events"][1]
        comparison = second["comparisons"][0]
        comparison["gain"]["lower"] = "1/1000"
        comparison["positive"] = False
        second["pending"] = None
        with self.assertRaises(ValueError):
            decisions(self.history, self.protocol["spec"]["windows"])

    def test_unauthorized_message_despite_matching_receipt(self):
        lines = self.journal.splitlines()
        index = next(i for i, line in enumerate(lines) if b'"EXPIRED"' in line)
        item = json.loads(lines[index])
        item[2]["symbol"] = 0
        lines[index] = json.dumps(item).encode()
        self.journal = b"\n".join(lines)
        next(r for r in self.receipts["requests"] if r["state"] == "EXPIRED")["symbol"] = 0
        with self.assertRaises(ValueError):
            self.inspect()

    def test_duplicate_join(self):
        lines = self.journal.splitlines()
        index = next(i for i, line in enumerate(lines) if b'"join"' in line)
        lines.insert(index, lines[index])
        self.journal = b"\n".join(lines)
        with self.assertRaises(ValueError):
            self.inspect()
