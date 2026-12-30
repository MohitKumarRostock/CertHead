"""Check public numerical claims in the 2.2.0 documentation against language.json.

Python 3.10+. This check reads source files only. The assessment kit independently
recomputes the reference values from the inputs with the installed release.
The optional --space directory contains README.md and the deployed index.html.
Archived preview directories use joint-preview.html instead.
"""
from argparse import ArgumentParser
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import json
import re

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "evaluation" / "2.2.0"
DOCS = ROOT / "docs"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def display(x, places, signed=False):
    with localcontext() as ctx:
        ctx.prec = 55
        val = Decimal(x.numerator) / Decimal(x.denominator)
        prefix = "+" if signed else ""
        return format(val, f"{prefix},.{places}f").replace("-", "−")


def content(path):
    return path.read_text(encoding="utf-8")


def values_in(paths, terms):
    for path in paths:
        for term in terms:
            need(term in content(path), f"{path.name} is missing {term}")


def table(rows, paths):
    for path in paths:
        lines = [tuple(x.strip().replace("$", "") for x in line.strip("|").split("|"))
                 for line in content(path).splitlines() if line.startswith("|")]
        for row in rows:
            need(lines.count(row) == 1, f"{path} disagrees with {row}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--space", type=Path)
    space = parser.parse_args().space
    data = json.loads(content(KIT / "language.json"))
    need(data["version"] == "2.2.0", "Version mismatch")
    scores = data["snli_validation_N0"]
    need([(s["errors"], s["judgments"]) for s in scores] == [(60, 1127), (61, 1020)], "SNLI counts")
    common = data["expected_common"]
    c = F(common["call_probability"])
    gross = F(common["minimum_failures_prevented_per_1000_requests"])
    m = F(data["scenarios"][0]["expected"]["primary_saving_per_1000_requests"])
    rows = []
    for row in data["scenarios"]:
        e = row["expected"]
        v = F(row["extra_per_1000_calls"])
        minimum = min(F(e[site + "_saving_per_1000_requests"]) for site in ("primary", "alternative"))
        need(minimum == m - c*v, row["name"])
        label = {"instruction_only": "Instruction", "instruction_and_supplier": "Instruction and site used"}[row["observer"]]
        rows.append((label, row["extra_per_1000_calls"], display(minimum, 6, True), e["status"].title()))
    full = [ROOT/"README.md", DOCS/"language-models.md", KIT/"README.md", DOCS/"intervention-results.md"]
    if space:
        full.append(space/"README.md")
    table(rows, full)
    purchasing = DOCS/"application.md"
    dollar_rows = []
    for late, u in [("5.00%", 0), ("4.99%", 0), ("4.99%", 8), ("4.99%", 9)]:
        # For these two verified delay caps, the binding comparison stays with site one.
        before = 1000 * (100*m + (10*c if late == "4.99%" else 0) - u*c)
        dollar_rows.append((late, str(u), display(before, 2), display(before-1000, 2, True)))
    table(dollar_rows, [purchasing])
    table([dollar_rows[k] for k in (0, 2, 3)], [ROOT/"README.md"])
    volume = 5 * (1_000_000 // (500 * m) + 1)
    ceiling = (100*m + 10*c - 1) / c
    max_cents = -((-100*ceiling)//1) - 1
    values_in([purchasing], [f"{volume:,}", display(F(max_cents, 100), 2)])
    general = [DOCS/"index.md", DOCS/"foundations.md", ROOT/"README.md", ROOT/"PACKAGE.md"]
    if space:
        app = space / "index.html"
        if app.is_file():
            values_in([app], ["Prediction paper", "releases/tag/v2.2.0",
                              "joint/METHOD.md", "2.1.0", "2.2.0"])
        else:
            app = space / "joint-preview.html"
        general.extend([space/"README.md", app])
    values_in(general, [display(m, 6), display(gross, 6), display(gross-m, 6),
                        "17/8", "2,147", "846.11", "153.89"])
    values_in([DOCS/"joint.md", DOCS/"language-models.md"], [
        display(F(common["maximum_forecast_mse"]), 6),
        display(F(common["maximum_failure"])*100, 4) + "%",
        display(F(common["maximum_failure_given_no_call"])*100, 4) + "%",
        display(c*1000, 6), display(m, 6)])
    values_in([DOCS/"foundations.md", DOCS/"api.md"], ["fit_pool", "fit_and_certify", "Proposition 6.2"])
    values_in([KIT/"purchasing.html"], [f"m={m.numerator}n,d={m.denominator}n",
                                           f"a={c.numerator}n,b={c.denominator}n"])
    values_in([DOCS/"evaluate.md"], ["check_language.py", "check_commercial.py",
            "CertHead-2.2.0-Assessment.zip.sha256", "intervention-results.md"])
    values_in([DOCS/"intervention-results.md", DOCS/"dashboard.md"], ["2.2.0", "2.1.0"])
    values_in([ROOT/"CITATION.bib"], ["version = {2.2.0},\n  year    = {2026},"])
    for name, expected in [
        ("Evaluation", "1c2aaf67ad7847bf0b44f09b507c1ea8a660ff5d2b3350e02119a651d791fa91"),
        ("Evaluation-Guide", "eb8b035b9505a4dd5e4f1ebbc456e14d617a3e9fbe8bbf40c3c0bf6155131fa6")]:
        p = DOCS/"intervention"/f"CertHead-2.2.0-{name}.zip"
        need(sha256(p.read_bytes()).hexdigest() == expected, f"Archived file changed: {p.name}")
        need(content(p.with_suffix(".zip.sha256")).split()[0] == expected, "Archive checksum")
    print("Reference tables, selected scientific claims, prices, volumes and original archives agree.")


if __name__ == "__main__":
    main()
