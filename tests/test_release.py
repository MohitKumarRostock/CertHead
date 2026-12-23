"""Check the narrow source compatibility rule for the packaged v2.0 replay."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import certhead
from certhead import review20
from certhead.__main__ import main


class ReleaseIntegrity(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entry = Path(certhead.__file__).read_bytes()
        cls.original = json.loads(
            (review20.ROOT / "protocol.json").read_text(encoding="utf-8")
        )["code"]["__init__"]

    def test_cli_release_identity(self):
        output = StringIO()
        with patch("sys.argv", ["certhead", "--version"]), redirect_stdout(output):
            main()
        self.assertEqual(output.getvalue(), "CertHead 2.1.0\n")

    def test_only_version_changes_and_input_profile_survives(self):
        current = sha256(self.entry).hexdigest()
        profile = {"code": {"__init__": current, "tree": "other-source"}}
        result = review20._historical(profile)
        self.assertEqual(result["code"], {"__init__": self.original, "tree": "other-source"})
        self.assertEqual(profile["code"]["__init__"], current)

    def test_missing_wrong_or_duplicate_version_is_rejected(self):
        label = b'__version__ = "2.1.0"'
        for replacement in (b"", b'__version__ = "2.1.1"', label + b"\n" + label):
            changed = self.entry.replace(label, replacement)
            profile = {"code": {"__init__": sha256(changed).hexdigest()}}
            with self.subTest(replacement=replacement), patch.object(
                Path, "read_bytes", return_value=changed
            ), self.assertRaisesRegex(ValueError, "release identity"):
                review20._historical(profile)

    def test_source_drift_is_visible_even_with_a_fresh_profile(self):
        changed = self.entry + b"\n# Unexpected source change\n"
        with patch.object(Path, "read_bytes", return_value=changed):
            with self.assertRaisesRegex(ValueError, "installed entry point"):
                review20._historical({"code": {"__init__": sha256(self.entry).hexdigest()}})
            profile = {"code": {"__init__": sha256(changed).hexdigest()}}
            # The outer protocol check must still see the extra source bytes.
            self.assertNotEqual(review20._historical(profile)["code"]["__init__"], self.original)

    def test_external_file_needs_a_separate_identifier_before_any_read(self):
        with patch.object(review20, "_read_json", side_effect=AssertionError), \
             self.assertRaisesRegex(ValueError, "trusted ID"):
            review20.verify("untrusted.json")
