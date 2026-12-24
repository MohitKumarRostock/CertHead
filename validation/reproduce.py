"""Run the extracted CertHead 2.1.0 kit. Write a local record without submitting it.

The default install downloads from PyPI. For offline use supply --wheel.
Compare the ZIP checksum with the published sidecar before extracting it.
The internal manifest checks consistency only. It cannot authenticate the ZIP.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import re
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import venv

HERE = Path(__file__).resolve().parent
FILENAME = "certhead_ai-2.1.0-py3-none-any.whl"
STEPS = ("V1", "V2", "V4", "cross_check")
SHARED = ("heads", "decisions", "passed", "reports", "assessed", "requests",
          "served", "joined", "expired", "journal_entries")


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def check_kit(folder):
    # Never follow paths from a manifest. Only inspect these known inputs.
    kit = digest(folder / "SHA256SUMS")
    if (folder / "KIT_ID.txt").read_text(encoding="ascii").strip() != kit:
        raise ValueError("Inconsistent kit ID")
    entries = (folder / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    hashes = {}
    for name in ("benchmark.py", "inspect_wind.py", "reproduce.py", "wheel.txt", "EVIDENCE_ID.txt"):
        value = digest(folder / name)
        if entries.count(value + "  " + name) != 1:
            raise ValueError("Inconsistent kit file")
        hashes[name] = value
    return kit, hashes


def load_module(name):
    # Run the .py source directly, bypassing any local __pycache__ entry.
    return SimpleNamespace(**runpy.run_path(str(HERE / (name + ".py"))))


def run_checked(args, root):
    subprocess.run(args, cwd=root, capture_output=True, check=True, timeout=240)


def install(root, wheel, pin, report):
    """Use a clean venv. Both routes install from the same checked local bytes."""
    if sys.version_info < (3, 10):
        raise RuntimeError("Python 3.10 required")
    report["stage"] = "create_environment"
    env = root / "env"
    venv.create(env, with_pip=True)
    python = str(env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python"))
    pip = [python, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
           "--no-cache-dir", "--no-input"]
    pin_file = root / "requirements.txt"
    pin_file.write_text(pin + "\n", encoding="ascii")
    artifact = root / FILENAME
    if wheel is None:
        report["stage"] = "download_from_pypi"
        run_checked([*pip, "download", "--only-binary=:all:", "--no-deps", "--require-hashes",
                     "--index-url", "https://pypi.org/simple", "-r", str(pin_file)], root)
    else:
        report["stage"] = "copy_saved_wheel"
        shutil.copyfile(wheel, artifact)
    report["stage"] = "check_wheel_digest"
    if digest(artifact) != pin[-64:]:
        raise ValueError("Wrong artifact")
    report["wheel_sha256"] = pin[-64:]
    report["stage"] = "install_pinned_wheel"
    run_checked([*pip, "install", "--no-index", "--no-deps", "--only-binary=:all:",
                 "--find-links", str(root), "--require-hashes", "-r", str(pin_file)], root)
    report["stage"] = "dependency_check"
    run_checked([*pip, "check"], root)
    return python, artifact


def compare(wind, other):
    return all(type(other[k]) is type(wind[k]) and other[k] == wind[k] for k in SHARED)


def attempt(wheel=None):
    """Only return fixed metadata and checked public observations. Never include paths or logs."""
    record = dict(format="certhead-reproduction-1", release="2.1.0",
                  date_utc=datetime.now(timezone.utc).date().isoformat(),
                  python=platform.python_version(), os=platform.system(),
                  source="PyPI" if wheel is None else "saved wheel",
                  outcomes={name: "Not run" for name in STEPS}, observations={},
                  stage="check_extracted_kit")
    outcomes = record["outcomes"]
    observations = record["observations"]
    current = "V1"

    def observed(key, fields):
        nonlocal current
        if key != current:
            raise RuntimeError("Unexpected check order")
        outcomes[key] = "Pass"
        observations[key] = fields
        current = STEPS[STEPS.index(key) + 1]
        record["stage"] = dict(V1="verify_export", V2="alter_report_count", V4="cross_check")[key]
        print(key, "Pass", flush=True)

    try:
        record["kit_id"], record["inputs"] = check_kit(HERE)
        bench = load_module("benchmark")
        reader = load_module("inspect_wind")
        pin = (HERE / "wheel.txt").read_text(encoding="ascii").strip()
        if (not re.fullmatch(r"certhead-ai==2\.1\.0 --hash=sha256:[0-9a-f]{64}", pin)
                or pin != bench.WHEEL or reader.WHEEL_SHA256 != pin[-64:]
                or bench.EVIDENCE != (HERE / "EVIDENCE_ID.txt").read_text(encoding="ascii").strip()):
            raise ValueError("Inconsistent release pins")
        with TemporaryDirectory() as temp:
            python, artifact = install(Path(temp), wheel, pin, record)
            record["stage"] = "cli_version"
            try:
                bench.benchmark(python, observed=observed)
                other = reader.inspect_wheel(artifact)
            except (bench.Contradiction, reader.WindMismatch):
                outcomes[current] = "Fail"
                return record
            if not compare(observations["V2"], other):
                outcomes[current] = "Fail"
                return record
            observations[current] = other
        outcomes[current] = "Pass"
        record["stage"] = "complete"
    except (OSError, ValueError, LookupError, TypeError, subprocess.SubprocessError,
            ArithmeticError, RuntimeError, ImportError, SyntaxError):
        # A generic error never establishes a contradictory finding or a V4 pass.
        outcome = "Blocked" if current == "V1" and record["stage"] != "cli_version" else "Inconclusive"
        outcomes[current] = outcome
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("attempt-01.json"),
                        help="New local JSON file, never overwritten")
    parser.add_argument("--wheel", type=Path, help="Use a saved PyPI wheel without downloading")
    args = parser.parse_args()
    try:
        with args.out.open("x", encoding="utf-8") as dest:
            print("CertHead 2.1.0 | Temporary installation | Local record only", flush=True)
            record = attempt(args.wheel)
            json.dump(record, dest, indent=2)
            dest.write("\n")
    except FileExistsError:
        raise SystemExit("Record already exists. Keep it and use --out with a new filename.")
    except OSError:
        raise SystemExit("Cannot write the local record. Check the destination and permissions.")
    print(" | ".join(key + " " + status for key, status in record["outcomes"].items()))
    if record["stage"] != "complete":
        print("Stopped at", record["stage"], "- consult START_HERE.md. No submission.")
        return 1
    v2 = record["observations"]["V2"]
    print("Heads", *v2["heads"], " | Decisions", *v2["decisions"])
    print("Assessment records", v2["assessed"], "| Expired requests", v2["expired"])
    print("Replay spend", v2["replay_privacy_spend"], "| Deployable", v2["deployable"])
    print("Keep the record locally and complete SHORT_REPORT.md. No submission.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
