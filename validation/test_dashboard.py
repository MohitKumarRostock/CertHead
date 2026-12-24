"""Register checks use in-memory fixtures, never the public register."""
import unittest
from dashboard import render


def report(issue, **kwargs):
    row = dict(issue=issue, date="2026-12-24", relationship="Independent",
               consent=True, state="Verified", review_comment=1, outcomes={"V2": "Fail"})
    row.update(kwargs)
    return row


class RegisterTests(unittest.TestCase):
    def test_outcomes_and_independence(self):
        table = render([
            report(1), report(2, state="Disputed"), report(3, state="Withdrawn"),
            report(4, relationship="Collaborating"), report(5, relationship="Undetermined"),
            report(6, state="Submitted", review_comment=None),
            report(7, outcomes={"V2": "Inconclusive", "V7": "Pass", "V4": "Blocked"}),
        ])
        self.assertIn("6</strong><span>Active reports", table)
        self.assertIn("4</strong><span>Verified reports", table)
        self.assertIn("2</strong><span>Verified independent reports", table)
        self.assertIn("V2 · Wind replay | 2 | 0 | 1 | 1 | 0", table)
        self.assertIn("V4 · Evidence integrity | 1 | 0 | 0 | 0 | 1", table)
        self.assertIn("V7 · Lifecycle | 1 | 1 | 0 | 0 | 0", table)

    def test_invalid_submissions(self):
        for invalid in ({"consent": False}, {"consent": 1}, {"review_comment": None},
                        {"issue": "1|payload"}, {"raw_data": "forbidden"},
                        {"relationship": "Maintainer"}, {"date": "2026-04-31"},
                        {"outcomes": {"V9": "Pass"}}, {"outcomes": {"V2": "Not run"}},
                        {"outcomes": {"V1": "CERTIFY"}}, {"state": "Unknown"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                render([report(1) | invalid])
        with self.assertRaises(ValueError):
            render([report(4), report(4)])
