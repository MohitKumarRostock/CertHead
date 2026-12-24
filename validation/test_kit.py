"""Offline tests for the public evaluation archive."""
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from unittest import TestCase
from urllib.parse import urlsplit
from zipfile import ZipFile

from benchmark import EVIDENCE, WHEEL
from build_kit import HERE, NAME, build


class EvaluationKit(TestCase):
    def test_reproducible_archive_and_manifest(self):
        with TemporaryDirectory() as temp:
            first = build(Path(temp) / "first")
            second = build(Path(temp) / "another directory")
            self.assertEqual(first.name, "CertHead-2.1.0-Evaluation-Kit.zip")
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertEqual(first.with_suffix(".zip.sha256").read_bytes(),
                             f"{sha256(first.read_bytes()).hexdigest()}  {first.name}\n".encode())
            with ZipFile(first) as z:
                self.assertIsNone(z.testzip())
                prefix = NAME + "/"
                names = [s.removeprefix(prefix) for s in z.namelist()]
                self.assertEqual(len(names), len(set(names)))
                self.assertEqual(set(names), {
                    "START_HERE.md", "SHORT_REPORT.md", "INDEPENDENT_REVIEW.md",
                    "REPORT_TEMPLATE.md", "APPLICATION_PLAN.md", "SHADOW_TRIAL.md",
                    "LICENSE", "LICENSES/CC-BY-4.0.txt", "NOTICE", "THIRD_PARTY.md",
                    "reproduce.py", "inspect_wind.py",
                    "wheel.txt", "benchmark.py", "EVIDENCE_ID.txt", "KIT_ID.txt", "SHA256SUMS",
                })
                contents = {s: z.read(prefix + s) for s in names}

        self.assertEqual(contents["benchmark.py"], (HERE / "benchmark.py").read_bytes())
        self.assertEqual(contents["wheel.txt"].decode().strip(), WHEEL)
        self.assertEqual(contents["EVIDENCE_ID.txt"].decode().strip(), EVIDENCE)
        manifest = contents.pop("SHA256SUMS")
        self.assertEqual(contents.pop("KIT_ID.txt").decode().strip(), sha256(manifest).hexdigest())
        self.assertEqual(manifest.decode().splitlines(), [
            f"{sha256(contents[s]).hexdigest()}  {s}" for s in sorted(contents)
        ])

    def test_guides_and_links(self):
        with TemporaryDirectory() as temp, ZipFile(build(Path(temp))) as z:
            for name in z.namelist():
                if not name.endswith(".md"):
                    continue
                text = z.read(name).decode()
                if name.endswith("/INDEPENDENT_REVIEW.md"):
                    self.assertNotRegex(text, r"4/25|369/50|57/250")
                for link in re.findall(r"\]\(([^)]+)\)", text):
                    url = urlsplit(link)
                    if url.scheme:
                        self.assertEqual(url.scheme, "https")
                        self.assertTrue(url.netloc)
                    else:
                        self.assertIn(NAME + "/" + url.path, z.namelist(), (name, link))
