"""Project rehearsal of the distributed ZIP in a fresh directory outside the checkout."""
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
NAME = "CertHead-2.1.0-Evaluation-Kit"


def run_kit():
    with TemporaryDirectory(prefix="CertHead kit ") as dest:
        work = Path(dest)
        run([sys.executable, "-I", str(ROOT / "build_kit.py"), "--out", dest], check=True)
        archive = work / (NAME + ".zip")
        expected = archive.with_suffix(".zip.sha256").read_text(encoding="ascii").split()[0]
        if sha256(archive.read_bytes()).hexdigest() != expected:
            raise ValueError("Archive mismatch")
        with ZipFile(archive) as z:
            z.extractall(work)
        kit = work / NAME
        run([sys.executable, "-I", "reproduce.py"], cwd=kit, check=True, timeout=900)
        record = json.loads((kit / "attempt-01.json").read_text(encoding="utf-8"))
        if (record["outcomes"] != dict(V1="Pass", V2="Pass", V4="Pass", cross_check="Pass")
                or record["stage"] != "complete" or record["source"] != "PyPI"
                or record["kit_id"] != (kit / "KIT_ID.txt").read_text(encoding="ascii").strip()
                or record["observations"]["V4"]["altered_reports"] != 61
                or record["observations"]["cross_check"]["certificates_checked"] != 540):
            raise ValueError("Unexpected rehearsal record")
        print("Project rehearsal only. No external report.")
        print(json.dumps(record, indent=2))


if __name__ == "__main__":
    run_kit()
