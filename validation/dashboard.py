"""Build the reviewed summary from public inputs, without network access."""
import argparse
import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE.parent / "docs" / "dashboard.md"
REPO = "https://github.com/MohitKumarRostock/CertHead"
OPEN = "<!-- begin community report register -->"
CLOSE = "<!-- end community report register -->"
TESTS = dict(V1="Installation", V2="Wind replay", V3="Independent calculation",
             V4="Evidence integrity", V5="Privacy accounting", V6="Insufficient evidence",
             V7="Lifecycle", V8="New application")
STATES = ("Submitted", "Verified", "Disputed", "Withdrawn")
OUTCOMES = ("Pass", "Fail", "Inconclusive", "Blocked", "Not run")
FIELDS = {"issue", "date", "relationship", "state", "review_comment", "consent", "outcomes"}
V8_FIELDS = {"application_id", "encoder_id", "site_shadow"}


def positive(value):
    return type(value) is int and value > 0


def validate(rows):
    """Reject duplicate issues and accept only bounded public metadata."""
    if not isinstance(rows, list):
        raise ValueError("Register must be an array")
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) not in (FIELDS, FIELDS | V8_FIELDS):
            raise ValueError("Unexpected keys. Keep identifying details off the register.")
        if not positive(row["issue"]) or row["issue"] in seen:
            raise ValueError("One positive integer per issue")
        seen.add(row["issue"])
        if row["consent"] is not True:
            raise ValueError("Listing requires explicit consent")
        if dt.date.fromisoformat(row["date"]).isoformat() != row["date"]:
            raise ValueError("Expected ISO date")
        if row["relationship"] not in ("Independent", "Collaborating", "Undetermined"):
            raise ValueError("Project results belong in the separate reference section")
        if row["state"] not in STATES:
            raise ValueError("Unknown review state")
        if row["state"] == "Submitted":
            if row["review_comment"] is not None:
                raise ValueError("Pending reviews have no decision link")
        elif not positive(row["review_comment"]):
            raise ValueError("A public review decision requires a comment number")
        checks = row["outcomes"]
        if (not isinstance(checks, dict) or not checks or set(checks) - TESTS.keys()
                or any(x not in OUTCOMES for x in checks.values())
                or all(x == "Not run" for x in checks.values())):
            raise ValueError("Each report needs a scoped result for V1–V8")
        if "application_id" in row:
            if (row["state"] != "Verified" or row["relationship"] == "Undetermined"
                    or checks.get("V8") != "Pass"):
                raise ValueError("Application metadata requires a verified external V8 pass")
            if (not positive(row["application_id"]) or not positive(row["encoder_id"])
                    or type(row["site_shadow"]) is not bool):
                raise ValueError("Use two positive register numbers and a shadow flag")


def distinct_applications(trials):
    """Maximum number of applications that can each use a different fixed encoder."""
    encoders = {}
    for trial in trials:
        encoders.setdefault(trial["application_id"], set()).add(trial["encoder_id"])
    assigned = {}

    def match(application, seen):
        for encoder in encoders[application]:
            if encoder in seen:
                continue
            seen.add(encoder)
            # Try moving an existing assignment before giving up this encoder.
            if encoder not in assigned or match(assigned[encoder], seen):
                assigned[encoder] = application
                return True
        return False

    return sum(match(application, set()) for application in encoders)


def phase_two(reviewed, independent):
    def complete(row, test):
        return row["outcomes"].get(test) in ("Pass", "Fail")

    reproductions = sum(all(complete(r, t) for t in ("V1", "V2", "V4")) for r in independent)
    reviews = sum(any(complete(r, t) for t in ("V3", "V5")) for r in independent)
    trials = [r for r in reviewed if "application_id" in r]
    shadow = {r["application_id"] for r in trials if r["site_shadow"]}
    return [
        ("Independent reproduction reports", reproductions, 5, "V1, V2 and V4"),
        ("Independent method reviews", reviews, 2, "V3 or V5"),
        ("External applications", distinct_applications(trials), 2, "V8 with distinct fixed encoders"),
        ("Industrial shadow evaluations", len(shadow), 1, "V8 at a site during operation"),
    ]


def reproduction_breakdown(independent):
    checks = ("V1", "V2", "V4")
    passed = failed = partial = 0
    for row in independent:
        values = [row["outcomes"].get(key) for key in checks]
        if all(x == "Pass" for x in values):
            passed += 1
        elif all(x in ("Pass", "Fail") for x in values):
            failed += 1
        elif any(x is not None for x in values):
            partial += 1
    return [
        "### Phase 4 independent reproduction", "",
        "[Reproduce the wind study](reproduce.md) · [How reports are reviewed](#phase-2-counting-rules)", "",
        "Only verified independent reports appear here. Each row below counts reports, "
        "so repeating a run within one evaluation does not increase the count.", "",
        "| V1, V2 and V4 together | Reports | Interpretation |",
        "|---|---:|---|",
        f"| All three checks passed | {passed} | Successful reproductions |",
        f"| Complete with a failure | {failed} | All checks resolved, at least one failed |",
        f"| Partial or unresolved | {partial} | Missing, inconclusive or blocked checks |",
        "", "The first two rows contribute to the existing five-report target. "
        "The first row alone measures successful reproductions.",
    ]


def render(rows):
    validate(rows)
    active = [r for r in rows if r["state"] != "Withdrawn"]
    reviewed = [r for r in active if r["state"] == "Verified"]
    independent = [r for r in reviewed if r["relationship"] == "Independent"]
    metrics = [(len(active), "Active reports"), (len(reviewed), "Verified reports"),
               (len(independent), "Verified independent reports")]
    lines = ['<div class="ch-metrics">']
    for count, name in metrics:
        lines.append(f'<div><strong>{count}</strong><span>{name}</span></div>')
    lines.extend(['</div>', ''])
    if not rows:
        lines.append("**No external reports are listed yet.** A first contribution can cover "
                     "just one check, including an inconclusive or blocked attempt.")
    else:
        lines.extend(["| Report | Relationship | Outcomes | Review |", "|---|---|---|---|"])
        for r in sorted(rows, key=lambda x: (x["date"], x["issue"]), reverse=True):
            link = f'{REPO}/issues/{r["issue"]}'
            title = f'[#{r["issue"]}]({link}) · {r["date"]}'
            review = r["state"]
            if r["review_comment"]:
                review = f'[{review}]({link}#issuecomment-{r["review_comment"]})'
            outcomes = " · ".join(f"{k} {v}" for k, v in sorted(r["outcomes"].items()))
            lines.append(f'| {title} | {r["relationship"]} | {outcomes} | {review} |')
    lines.extend(["", *reproduction_breakdown(independent), "", "### Phase 2 progress", "",
                  "| Contribution | Verified | Target | Evidence |",
                  "|---|---:|---:|---|"])
    for name, count, target, evidence in phase_two(reviewed, independent):
        lines.append(f"| {name} | {count} | {target} | {evidence} |")
    lines.extend(["", "[Join Phase 2](participate.md) · [How the totals work](#phase-2-counting-rules)",
                  "", "### Coverage by experiment", "",
                  "| Experiment | Verified independent | Pass | Fail | Inconclusive | Blocked |",
                  "|---|---:|---:|---:|---:|---:|"])
    for test, name in TESTS.items():
        results = [r["outcomes"].get(test) for r in independent]
        counts = [results.count(x) for x in OUTCOMES[:-1]]
        cols = " | ".join(map(str, [sum(counts), *counts]))
        lines.append(f"| {test} · {name} | {cols} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = PAGE.read_text(encoding="utf-8")
    if page.count(OPEN) != 1 or page.count(CLOSE) != 1 or page.index(OPEN) >= page.index(CLOSE):
        raise SystemExit("Expected a single register section")
    data = json.loads((HERE / "reports.json").read_text(encoding="utf-8"))
    updated = page.split(OPEN)[0] + OPEN + "\n\n" + render(data) + "\n\n" + CLOSE + page.split(CLOSE)[1]
    if args.check:
        if page != updated:
            raise SystemExit("Stale dashboard. Run python validation/dashboard.py")
        print("Dashboard matches the reviewed public register.")
    else:
        PAGE.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
