"""Prepare the self-contained reader from stored assessment files."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {
    "head": ["head", "head_low", "head_high"],
    "history": ["history","sdk"],
    "finite": ["tie", "adjustment", "main", "delayed", "inspection", "hidden", "stress"],
    "joint": ["joint","joint_relaxed"],
    "language": ["orders", "orders_swap"],
}


def digest(obj):
    return sha256(json.dumps(obj, ensure_ascii=True, allow_nan=False, sort_keys=True,
                             separators=(",", ":")).encode("ascii")).hexdigest()


def read_pipeline(examples):
    """Link the compact summary to the full local record before embedding it."""
    base = examples.parent / "language"
    summary = json.loads((base / "summary.json").read_bytes())
    full = json.loads((base / "pipeline.json").read_bytes())
    if (full["format"] != "certhead.pipeline/1" or full["operating_permission"] is not False
            or full["mode"] != "score_replay" or full["report_sha256"] != digest({
                k: v for k, v in full.items() if k != "report_sha256"})):
        raise ValueError("Unexpected pipeline report")
    expected = {k: full[k] for k in ("report_sha256", "mode", "operating_permission")}
    expected["variants"] = {k: full["variants"][k]["summary"] for k in GROUPS["language"]}
    if digest(summary) != digest(expected):
        raise ValueError("Pipeline summary differs from the linked record")
    for name, data in summary["variants"].items():
        transcript = full["variants"][name]["transcript"]
        if (data["held_out"] != 15 or data["transcript_ratio"] != 4
                or data["always_skip"] is not True or data["joint_support"] is not False
                or data["head_status"] != "requirements_failed"
                or data["intervention_status"] != "family_excluded"
                or transcript["instruction_uses_only_messages"] is not True):
            raise ValueError("Changed study conditions")
    return summary, (base/"pipeline.json").read_bytes().decode("utf8")


def read_frontier(path):
    """Keep only the earlier tables and decisions. The earlier digests identify rc1."""
    source = json.loads(path.read_bytes())
    check = {
        "frontier": (342,1801,0,"1/966500"),
        "beyond": (343,1801,0,"-9589/17406665"),
        "changed": (342,1801,1,"-9589/17406665"),
        "no_saving": (342,1801,0,"-12272683/870333250"),
        "swapped_signals": (342,1801,0,"1/966500"),
        "doubled": (684,3602,0,"1/966500"),
        "size_949": (949,5000,0,"21/1341500"),
        "size_950": (950,5000,0,"-2223/13415000"),
    }
    if (source["finite"]["maximum"]!="342/1801" or set(source["cases"])!=set(check)
            or source["operating_permission"] is not False or source["external_replication"] is not False):
        raise ValueError("Unexpected shared-error calculation")
    result = {}
    for name, expected in check.items():
        row = source["cases"][name]
        counts = row["input"]["counts"]
        n = sum(map(sum,counts))
        d = sum(x[1]+x[4] for x in counts)
        margin = row["margins"][2]
        if (row["input"]["name"]!=name or row["input"]["responses"]!=2 or
                (d,n,row["input"]["allowance"],margin)!=expected or
                (row["decision"]=="all_original_optima")!=(Fraction(margin)>0) or
                (Fraction(margin)>0 and Fraction(d,n)>Fraction(342,1801))):
            raise ValueError("Shared-error case differs "+name)
        result[name] = {k:row[k] for k in ("decision","input","margins","first_failure")}
    return result


def build(examples, proof=HERE.parent/"proof"/"results.json"):
    raw = {}
    for kind, names in GROUPS.items():
        for key in names:
            paths = [examples / folder / (key+".json") for folder in ("inputs", "reports")]
            # Original bytes travel as strings to preserve exact newline and spacing.
            raw[key] = [path.read_bytes().decode("utf8") for path in paths]
            data, report = map(json.loads, raw[key])
            if (report["kind"] != kind or report["format"] != "certhead.unified.assessment/1"
                    or any(report[k] is not False for k in
                           ("operating_permission","external_replication","field_validation"))
                    or digest(data) != report["input_sha256"]
                    or report["report_sha256"] != digest({k: v for k, v in report.items()
                                                          if k != "report_sha256"})):
                raise ValueError("Inconsistent input or report for "+key)
    tmpl = (HERE/"template.html").read_text(encoding="utf8")
    summary, pipeline = read_pipeline(examples)
    for key,payload in (("PIPELINE",summary),("PIPELINEFILE",pipeline),("CASES",read_frontier(proof)),("FILES",raw)):
        placeholder = "<!--"+key+"-->"
        if tmpl.count(placeholder)!=1:
            raise ValueError("Expected "+placeholder+" exactly once")
        encoded = json.dumps(payload, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace("<",r"\u003c")
        tmpl = tmpl.replace(placeholder,encoded)
    return tmpl.encode("utf8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("examples",type=Path,nargs="?",default=HERE.parent/"examples")
    p.add_argument("--proof",type=Path,default=HERE.parent/"proof"/"results.json")
    p.add_argument("--out",type=Path,default=HERE/"index.html")
    args = p.parse_args()
    page = build(args.examples, args.proof)
    with args.out.open("xb") as stream:
        stream.write(page)
    print(sha256(page).hexdigest())
