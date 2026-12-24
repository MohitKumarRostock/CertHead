"""Check the installed wheel, or use --reproduce for a fresh, temporary PyPI install.

Uses only the public historical example. Never reads a local evidence file, submits a
report, or makes a deployment decision. The only network step is the opt-in install.
"""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
from subprocess import run, SubprocessError
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import venv

WHEEL = "certhead-ai==2.1.0 --hash=sha256:f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90"
EVIDENCE = "3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29"
EXPECTED = dict(verified=True, deployable=False, replay_privacy_spend=0, evidence_id=EVIDENCE,
                assessed=258392, reports=60, journal_entries=3461, passed=[9]*5,
                served=1525, joined=1525, expired=36, models=12, requests=1931)
DECISIONS = ["CERTIFY", "RENEW", "REPLACE", "RENEW", "RENEW"]
HEADS = [6, 6, 0, 0, 0]


class Contradiction(ValueError):
    """A checked observation disagrees with the protocol."""


def require_match(data):
    for key, expected in EXPECTED.items():
        if type(data[key]) is not type(expected) or data[key] != expected:
            raise Contradiction("Unexpected " + key)
    if (any(type(x) is not int for x in data["passed"])
            or any(type(e["head"]) is not int for e in data["history"])
            or [e["head"] for e in data["history"]] != HEADS
            or [e["decision"] for e in data["history"]] != DECISIONS):
        raise Contradiction("Unexpected wind decisions")


def require_rejection(result):
    if result.returncode == 0:
        raise Contradiction("The altered export was accepted")
    reason = "Mismatch in evidence content"
    if result.returncode < 0 or result.stderr.strip() not in (
            reason, "Verification or export stopped. " + reason):
        raise ValueError("Expected a specific evidence mismatch")


def benchmark(python=None, note=lambda _: None, observed=lambda check, fields: None):
    if python is None:
        if version("certhead-ai") != "2.1.0":
            raise ValueError("Use a clean environment with certhead-ai==2.1.0")
        python = sys.executable

    with TemporaryDirectory() as work:
        def command(*args, check=True):
            return run([python, "-I", "-m", "certhead", *args], cwd=work, text=True,
                       capture_output=True, check=check, timeout=240)

        if command("--version").stdout.strip() != "CertHead 2.1.0":
            raise Contradiction("Mismatched command-line module")
        observed("V1", {"cli": "CertHead 2.1.0"})
        note("V1  CertHead 2.1.0 confirmed. Starting V2.")
        start = perf_counter()
        data = json.loads(command("verify", "--id", EVIDENCE).stdout)
        seconds = round(perf_counter()-start, 3)
        require_match(data)
        command("export", "--out", "clean.json")
        original = command("verify", "--file", "clean.json", "--id", EVIDENCE)
        original_data = json.loads(original.stdout)
        require_match(original_data)
        if original_data != data:
            raise Contradiction("Original export did not verify")
        wind = {key: data[key] for key in EXPECTED}
        heads = [entry["head"] for entry in data["history"]]
        decisions = [entry["decision"] for entry in data["history"]]
        observed("V2", dict(wind, heads=heads, decisions=decisions))
        note("V2  Original replay and export agree. Five decisions, 60 reports, "
             "3,461 entries, 36 expired requests. No deployment authority. Starting V4.")
        changed = json.loads((Path(work) / "clean.json").read_text(encoding="utf-8"))
        changed["summary"]["reports"] += 1
        (Path(work) / "changed.json").write_text(json.dumps(changed), encoding="utf-8")
        rejected = command("verify", "--file", "changed.json", "--id", EVIDENCE, check=False)
        require_rejection(rejected)
        observed("V4", dict(original_reports=data["reports"],
                            altered_reports=changed["summary"]["reports"],
                            exit_code=rejected.returncode, reason="Mismatch in evidence content"))
        note("V4  Raising one report count produced the expected evidence mismatch.")
        return dict(release="2.1.0", runtime=platform.python_version(), os=platform.system(),
                    verify_seconds=seconds, wind=wind,
                    decisions=decisions, heads=heads, changed_count_rejected=True)


def reproduce():
    if sys.version_info < (3, 10):
        raise SystemExit("V1 requires Python 3.10 or newer.")
    print("CertHead 2.1.0   Public reproduction   No submission", flush=True)
    print("Python", platform.python_version(), "on", platform.system())
    print("Script SHA-256", sha256(Path(__file__).read_bytes()).hexdigest())
    print("V1  Installing the pinned wheel from PyPI in a temporary environment.", flush=True)
    with TemporaryDirectory() as temp:
        root = Path(temp)
        env = root / "env"
        venv.create(env, with_pip=True)
        python = str(env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python"))
        pin = root / "wheel.txt"
        pin.write_text(WHEEL + "\n", encoding="ascii")
        pip = [python, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
               "--no-input", "--no-cache-dir"]
        run([*pip, "install", "--only-binary=:all:", "--no-deps", "--require-hashes",
             "--index-url", "https://pypi.org/simple", "-r", str(pin)], cwd=temp, check=True,
            capture_output=True, timeout=240)
        run([*pip, "check"], cwd=temp, check=True, capture_output=True, timeout=120)
        print("Wheel hash and dependency checks passed.", flush=True)
        report = benchmark(python, lambda msg: print(msg, flush=True))
    print("Evidence", report["wind"]["evidence_id"])
    print("Heads", *report["heads"], "   Decisions", *report["decisions"])
    print("Assessed", report["wind"]["assessed"], "   Passed per period", *report["wind"]["passed"])
    print("Served", report["wind"]["served"], "   Joined", report["wind"]["joined"],
          "   Replay privacy spend", report["wind"]["replay_privacy_spend"])
    print("Record V1, V2 and V4 separately in your own words. Nothing was submitted.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reproduce", action="store_true",
                        help="Create a temporary venv and install the pinned wheel from PyPI.")
    if parser.parse_args().reproduce:
        try:
            reproduce()
        except (OSError, SubprocessError, ValueError, KeyError, IndexError, TypeError) as exc:
            print("Stopped before completion (" + type(exc).__name__ + "). "
                  "Use the manual steps to diagnose the last stage. Do not assume a pass. "
                  "Keep diagnostic details private.", file=sys.stderr)
            raise SystemExit(1)
    else:
        print(json.dumps(benchmark(), indent=2))
