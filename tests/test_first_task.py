"""Exercise the installed SDK through the tutorial, using artificial records only."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from certhead import PrivacyLedger

demo = run_path(str(Path(__file__).resolve().parents[1] / "examples" / "first_task.py"))


class FirstTaskTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ledger = PrivacyLedger(self.root / "synthetic.sqlite")
        # Only this synthetic unit test pins the noise, never the real example.
        for module in ("operations_math", "upgrade_math"):
            mock = patch(f"certhead.{module}.laplace_noise", return_value=0)
            mock.start()
            self.addCleanup(mock.stop)

    def test_both_kinds_and_offline_verification(self):
        for kind in ("regression", "binary"):
            out = StringIO()
            with redirect_stdout(out):
                tip = demo["trial"](kind, self.root, self.ledger)
                before = self.ledger.status()
                history = demo["replay"](self.root / (kind + ".json"), tip)
            self.assertEqual(before, self.ledger.status())
            self.assertEqual(history["plan"]["design"]["task_kind"], kind)
            self.assertFalse(history["deployable"])
            self.assertIn("9/9 checks passed", out.getvalue())
            with self.assertRaises(ValueError):
                demo["replay"](self.root / (kind + ".json"), "untrusted")
        self.assertEqual(self.ledger.status()["queries"]["reservations"], 2)

    def test_no_service_without_all_nine(self):
        out = StringIO()
        with redirect_stdout(out):
            demo["trial"]("binary", self.root, self.ledger, capacity="0")
        self.assertIn("Withheld prediction", out.getvalue())
        self.assertEqual(self.ledger.status()["queries"]["reservations"], 0)

    def test_csv_adapter_is_lazy_and_preserves_target(self):
        path = self.root / "demo.csv"
        rows = demo["csv_rows"](path)
        path.write_text("id,ambient,signal,target\na,2,9.0,100.05\n", encoding="utf-8")
        self.assertEqual(list(rows), [("a", [2.0, 9.0], "100.05")])
        path.write_text("id,target,signal,ambient\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            list(demo["csv_rows"](path))
