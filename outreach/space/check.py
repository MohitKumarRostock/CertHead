"""Compare the static display with a report from an installed public wheel."""
import json
from importlib.metadata import version
from importlib.resources import files
from pathlib import Path
import re
from subprocess import run
import sys
from tempfile import TemporaryDirectory

ID = "3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29"


def extract(page, tag):
    blocks = re.findall(f'<script id="{tag}" type="application/json">(.*?)</script>', page, re.S)
    if len(blocks) != 1:
        raise ValueError(f"Expected exactly one {tag} block")
    return json.loads(blocks[0])


def paired_intervals():
    """Return the reference risk and paired difference for each candidate and period."""
    from certhead.privacy import fixed

    source = files("certhead").joinpath("borne_run", "history.json")
    events = json.loads(source.read_text(encoding="utf-8"))["events"]

    def interval(bounds):
        return [fixed(bounds["lower"], up=False, digits=6),
                fixed(bounds["upper"], up=True, digits=6)]

    return [[{"B": interval(r["baseline"]), "M": interval(r["margin"])}
             for r in event["reports"]] for event in events]


def compact(data):
    if data["evidence"] != ID:
        raise ValueError("Expected the published replay")
    rows = data["requests"]
    gap = [i for i, row in enumerate(rows) if row[1] == "EXPIRED"]
    status = {"CERTIFIED": "P", "REJECTED": "F", "INCONCLUSIVE": "I"}
    return dict(
        id=ID, books=data["books"],
        windows=[[a["start"], a["end"], b["opened"], b["expires"],
                  h["n"], h["head"], h["decision"], len(h["eligible"])]
                 for a, b, h in zip(data["periods"], data["decisions"], data["stats"]["history"])],
        bands=[[[status[t] + v for v, t in report] for report in period] for period in data["bands"]],
        first=gap[0], requests=rows[gap[0]-1:gap[-1]+2],
        counts=data["stats"]["counts"], assessed=data["stats"]["assessed"])


if __name__ == "__main__":
    if version("certhead-ai") != "2.1.0":
        raise ValueError("Install certhead-ai==2.1.0")
    with TemporaryDirectory() as work:
        result = run([sys.executable, "-I", "-m", "certhead", "report", "--out", "result.html"],
            cwd=work, check=True, capture_output=True, timeout=240)
        summary = json.loads(result.stdout)
        if not summary["verified"] or summary["deployable"] or summary["evidence_id"] != ID:
            raise ValueError("Expected a verified historical result only")
        report = extract((Path(work) / "result.html").read_text(encoding="utf-8"), "trial")
    page = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
    if compact(report) != extract(page, "evidence"):
        raise ValueError("The display differs from the pinned report")
    if paired_intervals() != extract(page, "paired"):
        raise ValueError("The paired risk intervals differ from the published evidence")
    print("Matched 60 candidate reports, 60 paired comparisons and 38 request records.")
