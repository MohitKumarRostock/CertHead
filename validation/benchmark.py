"""Benchmark the published wheel on public evidence. Run outside protected workflows."""
from importlib.metadata import version
import json
from pathlib import Path
import platform
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

EVIDENCE = "3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29"
EXPECTED = dict(verified=True, deployable=False, replay_privacy_spend=0, evidence_id=EVIDENCE,
                assessed=258392, reports=60, journal_entries=3461, passed=[9]*5,
                served=1525, joined=1525, expired=36, models=12, requests=1931)
DECISIONS = ["CERTIFY", "RENEW", "REPLACE", "RENEW", "RENEW"]
HEADS = [6, 6, 0, 0, 0]


def command(work, *args, check=True):
    return run([sys.executable, "-I", "-m", "certhead", *args], cwd=work, text=True,
               capture_output=True, check=check, timeout=240)


def benchmark():
    if version("certhead-ai") != "2.1.0":
        raise ValueError("Use a clean environment with certhead-ai==2.1.0")
    with TemporaryDirectory() as work:
        if command(work, "--version").stdout.strip() != "CertHead 2.1.0":
            raise ValueError("Mismatched command-line module")
        start = perf_counter()
        data = json.loads(command(work, "verify", "--id", EVIDENCE).stdout)
        seconds = round(perf_counter()-start, 3)
        for key, expected in EXPECTED.items():
            if type(data[key]) != type(expected) or data[key] != expected:
                raise ValueError("Unexpected " + key)
        if ([e["head"] for e in data["history"]] != HEADS or
                [e["decision"] for e in data["history"]] != DECISIONS):
            raise ValueError("Unexpected wind decisions")
        command(work, "export", "--out", "clean.json")
        original = command(work, "verify", "--file", "clean.json", "--id", EVIDENCE)
        if json.loads(original.stdout) != data:
            raise ValueError("Original export did not verify")
        changed = json.loads((Path(work) / "clean.json").read_text(encoding="utf-8"))
        changed["summary"]["reports"] += 1
        (Path(work) / "changed.json").write_text(json.dumps(changed), encoding="utf-8")
        rejected = command(work, "verify", "--file", "changed.json", "--id", EVIDENCE, check=False)
        if not rejected.returncode or "Mismatch in evidence content" not in rejected.stderr:
            raise ValueError("Expected a specific evidence mismatch")
        return dict(release="2.1.0", runtime=platform.python_version(), os=platform.system(),
                    verify_seconds=seconds, wind={key: data[key] for key in EXPECTED},
                    decisions=DECISIONS, heads=HEADS, changed_count_rejected=True)


if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2))
