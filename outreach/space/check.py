"""Compare the static display with a report from an installed public wheel."""
import json
from importlib.metadata import version
from pathlib import Path
import re
from subprocess import run
import sys
from tempfile import TemporaryDirectory

ID = "3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29"


def extract(page, tag):
    return json.loads(re.search(f'<script id="{tag}" type="application/json">(.*?)</script>',
                                page, re.S).group(1))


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
    observed = extract(Path(__file__).with_name("index.html").read_text(encoding="utf-8"), "evidence")
    if compact(report) != observed:
        raise ValueError("The display differs from the pinned report")
    print("Matched all 60 candidate reports and 38 receipts around the authorization gap.")
