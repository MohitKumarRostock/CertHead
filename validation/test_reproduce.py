"""Offline tests. Successes and failures here are synthetic, never external reports."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from subprocess import CompletedProcess, run
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import benchmark
from build_kit import build, NAME
import inspect_wind
import reproduce


class Records(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "folder with spaces"
        with ZipFile(build(self.root)) as archive:
            archive.extractall(self.root)
        self.kit = self.root / NAME
        self.out = self.root / "log.json"
        self.wheel = self.root / "private-wheel-name.whl"
        self.wheel.write_bytes(b"wrong wheel")
        self.args = [sys.executable, "-I", str(self.kit / "reproduce.py"),
                     "--out", str(self.out), "--wheel", str(self.wheel)]

    def blocked(self):
        command = run(self.args, capture_output=True, text=True, cwd=self.root, timeout=40)
        self.assertNotEqual(command.returncode, 0)
        self.assertNotIn(str(self.root), command.stdout + command.stderr)
        contents = self.out.read_text(encoding="utf-8")
        self.assertNotIn(self.wheel.name, contents)
        self.assertNotIn(str(self.root), contents)
        record = json.loads(contents)
        self.assertEqual(record["outcomes"],
                         dict(V1="Blocked", V2="Not run", V4="Not run", cross_check="Not run"))
        self.assertEqual(record["observations"], {})
        return record

    def test_runner_blocks_changed_script_before_loading(self):
        (self.kit / "benchmark.py").write_text("raise SystemExit(0)", encoding="utf-8")
        self.assertEqual(self.blocked()["stage"], "check_extracted_kit")

    def test_changed_marker_and_notes(self):
        (self.kit / "SHORT_REPORT.md").write_text("my notes", encoding="utf-8")
        reproduce.check_kit(self.kit)
        (self.kit / "KIT_ID.txt").write_text("unknown", encoding="ascii")
        with self.assertRaises(ValueError):
            reproduce.check_kit(self.kit)

    def test_wrong_wheel_and_no_overwrite(self):
        self.assertEqual(self.blocked()["stage"], "check_wheel_digest")
        self.out.write_text("retain original", encoding="utf-8")
        result = run(self.args, cwd=self.root, text=True, capture_output=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.out.read_text(encoding="utf-8"), "retain original")

    def simulate(self, *, exit_code=1, message="Mismatch in evidence content", reader=None):
        wind = dict(benchmark.EXPECTED, heads=benchmark.HEADS, decisions=benchmark.DECISIONS)

        def fake_benchmark(python, observed):
            observed("V1", {})
            observed("V2", wind)
            benchmark.require_rejection(CompletedProcess([], exit_code, stderr=message))
            observed("V4", {})

        with patch.object(reproduce, "HERE", self.kit), redirect_stdout(StringIO()), \
                patch.object(reproduce, "load_module", side_effect=[benchmark, inspect_wind]), \
                patch.object(reproduce, "install", return_value=(None, None)), \
                patch.object(benchmark, "benchmark", fake_benchmark), \
                patch.object(inspect_wind, "inspect_wheel", return_value=reader or wind,
                             side_effect=reader if isinstance(reader, Exception) else None):
            return reproduce.attempt()

    def test_false_success_is_failure(self):
        result = self.simulate(exit_code=0)
        self.assertEqual(result["outcomes"],
                         dict(V1="Pass", V2="Pass", V4="Fail", cross_check="Not run"))

    def test_partial_record_when_generic_error(self):
        for error in ["file missing", "not a Mismatch in evidence content", "unrelated"]:
            result = self.simulate(message=error)
            self.assertEqual(result["outcomes"]["V4"], "Inconclusive")
            self.assertEqual(set(result["observations"]), {"V1", "V2"})
            self.assertNotIn(error, json.dumps(result))

    def test_extra_check_separate(self):
        self.assertEqual(self.simulate()["stage"], "complete")
        for error, expected in [(inspect_wind.WindMismatch(), "Fail"), (OSError(), "Inconclusive")]:
            self.assertEqual(self.simulate(reader=error)["outcomes"]["cross_check"], expected)
        result = self.simulate(reader=dict(heads=[5, 6, 0, 0, 0]))
        self.assertEqual(result["outcomes"],
                         dict(V1="Pass", V2="Pass", V4="Pass", cross_check="Fail"))
