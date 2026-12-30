"""CertHead 2.2.0 | Language-model and procurement calculations.

Python 3.10+ with certhead-ai==2.2.0. Example invocations
    python -I check_commercial.py
    python -I check_commercial.py --archive CertHead-Phase-12.25-RC3.zip
    python -I check_commercial.py --volume 2000000 --integration 1000 --premium 8 --late-percent 4.99

All calculations use aggregate, fixed inputs. The optional archive check only
reads a verified JSON member. It runs no archive code and performs no inference.
The price scenario uses $100 per failure. The premium in USD per 1,000 calls is
additional to all existing charges. Integration is a separate first-year cost.
No network or service data are required. Comparisons use rational arithmetic.

Project source at c5c9cbdd162869eca9fb6e0b385e0c1605e429a7
https://github.com/MohitKumarRostock/CertHead/tree/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7
    evaluation/2.2.0/check_cost.py
    research/12.26/ATTRIBUTION.txt and CertHead-Phase-12.25-RC3.zip
    research/12.26/CertHead-Phase-12.26.pdf, section 9
Release method: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md

The independence and SciTail comparisons are new calculations in 2.2.0.
The conditional results confer no authority to operate a service.
"""
import argparse
import json
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

from certhead import joint

SNLI = ((60, 1127), (61, 1020))
SCITAIL = ((127, 606), (83, 394))
MISS = F(3, 25)
BOTH = F(1, 50)
LATE = F(1, 20)
DOLLARS = 100
OBS = "instruction_only"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def shown(value, places=6):
    x = F(value)
    with localcontext() as ctx:
        ctx.prec = 55
        return f"{Decimal(x.numerator) / Decimal(x.denominator):,.{places}f}"


def recount(path):
    # The later register alone supplies the four grouped error counts.
    require(sha256(path.read_bytes()).hexdigest() ==
            "db73bb4091f3d6dfc5dbb99ff99d3d16e906e48ee54ab6d4eca1298a595c63f6",
            "The supplied file differs from the published RC3 archive")
    member = "CertHead-Phase-12.25-RC3/source/src/certhead_unified/data/benchmark_scores.json"
    with ZipFile(path) as z:
        raw = z.read(member)
    require(sha256(raw).hexdigest() ==
            "f3e821d049f962fe4f7e435fce24c0480969d76112b051680e65ac5828ab44ce",
            "Unexpected score file")
    data = json.loads(raw)
    ids = [r[0] for register in ("earlier", "later") for r in data[register]]
    require(len(ids) == len(set(ids)) == 5147, "Unexpected register identifiers")
    groups = {(src, high): [] for src in ("snli", "sci") for high in (0, 1)}
    for ident, score, _, _, _, high, y, _ in data["later"]:
        require(y in (0, 1), "Unexpected reference")
        groups[ident.split("-")[0], high].append((F(score) >= 0) != y)
    for src, expected in (("snli", SNLI), ("sci", SCITAIL)):
        result = tuple((sum(groups[src, i]), len(groups[src, i])) for i in (0, 1))
        require(result == expected, "Counts differ for " + src)
        print("Archive count verified", src, result)


def group(pair, both, independent):
    e = F(*pair)
    center = e * MISS
    d = F(0) if independent else F(1, 4000)
    bounds = [str(center - d), str(center + d)]
    # Independence from the PAIR of absences also constrains the triple.
    return dict(error=str(e), ws=bounds, wt=bounds.copy(), st=["0", str(both)],
                ratio=["1", "1"] if independent else ["0", None])


def assess(label, expected=None, *, counts=SNLI, late=LATE, both=BOTH,
           observer=OBS, independent=False, legacy=False, extra=F(0)):
    """extra is in failure units per 1,000 calls. Return minima per 1,000 requests."""
    h, v = (F(0), F(0)) if legacy else (F(1, 2000), F(1, 200))
    v += extra / 1000
    case = dict(groups=[group(p, both, independent) for p in counts],
                miss=str(MISS), ticks=[0, 2], schedule="expected",
                timing=dict(kind="pooled", delay=str(late)))
    terms = dict(observer=observer, max_factor="17/8", per_request=str(h), per_call=str(v))
    rec = joint.issue(case, terms)
    receipt = joint.verify(case, terms, rec)
    status = receipt["status"]
    require(receipt["verified"] and not receipt["operating_permission"], label)
    require(expected is None or status == expected, (label, status))
    require(receipt["factor"] == {OBS: "17/8", "instruction_and_supplier": "infinity",
            "all_reports_and_instruction": "4"}[observer], label + " observer")
    c = F(rec["allocation"]["call_rate"])
    a = {k: F(item["margin"]) for k, item in rec["minima"].items()}
    primary, other = (1000 * a[k] for k in ("primary", "alternative"))
    m = min(primary, other)
    debit = 1000 * (F(1, 250) + h + c * (F(1, 50) + v))
    require(primary == 1000 * a["gross"] - debit, label + " costs")
    print(f"{label:33} {status:10} {shown(m, 9):>13}   factor {receipt['factor']}")
    if label == "SNLI reference":
        best = rec["minima"]["primary"]
        useful, harmful = (1000 * F(best["masses"][k]) for k in ("useful", "harmful"))
        lost = min(useful, 1000 * late * c)
        require(useful - lost - harmful == 1000 * a["gross"], "Switch accounting")
        require(best["share"] == "3/4" and primary < other, "Limiting comparison")
        for name, x in [
            ("Mean squared error", F(1, 5) - a["loss"]),
            ("Overall failure (%)", 100 * (F(1, 5) - a["overall"])),
            ("Uncalled failure (%)", 100 * (F(1, 5) - a["uncalled"] / (1 - c))),
            ("Calls per 1,000 requests", 1000 * c),
            ("Potential corrections", useful), ("Corrections lost to delay", lost),
            ("Harmful switches", harmful), ("Net failures prevented", 1000 * a["gross"]),
            ("Request charges", 1000 * (F(1, 250) + h)),
            ("Call charges", 1000 * c * (F(1, 50) + v)), ("Total operating charges above first site", debit),
            ("Minimum saving against second site", other)]:
            print("   ", name, shown(x, 9))
        print("  At 1 million eligible requests, USD 100 per failure")
        for name, x in [("Value of the expected reduction", 1000 * a["gross"]),
                        ("Additional operating charges", debit),
                        ("Charges on every request", 1000 * (F(1, 250) + h)),
                        ("Charges on calls", 1000 * c * (F(1, 50) + v))]:
            print("   ", name, shown(x * 1000 * DOLLARS, 2))
    return m, c, status


def net(m, volume=1_000_000, integration=1000):
    return F(volume, 1000) * DOLLARS * m - integration


def run(args):
    require(version("certhead-ai") == "2.2.0", "This calculation requires certhead-ai 2.2.0")
    if args.archive:
        recount(args.archive)
    else:
        print("Using published aggregate counts. Optional score recount skipped.")
    for src, pairs in (("SNLI", SNLI), ("SciTail", SCITAIL)):
        total = (sum(i for i, j in pairs), sum(j for i, j in pairs))
        print(src, *(f"{i}/{j} ({shown(100 * F(i, j), 2)}%)" for i, j in (*pairs, total)))
    print("\nMinimum expected saving in failure units per 1,000 eligible requests")
    m, c, _ = assess("SNLI reference", "supported")
    require(m == F(50658347582257, 5987187500000000) and
            c == F(29733601887407, 312500000000000), "Check the 2.2.0 inputs")
    for obs in ("instruction_and_supplier", "all_reports_and_instruction"):
        require(assess(obs, "excluded", observer=obs)[:2] == (m, c), obs)
    assess("SciTail retrospective", "excluded", counts=SCITAIL)
    assess("Earlier independence and prices", "supported", independent=True, legacy=True)
    assess("Independence at current prices", "supported", independent=True)
    for fee, status in [(F("0.088"), "supported"), (F("0.089"), "unresolved"),
                        (m / c, "unresolved")]:
        s, rate, _ = assess("Fee " + shown(fee, 9), status, extra=fee)
        require(rate == c and s == m - c * fee, "Fee sensitivity")
    for name, inputs in (("One hypothetical extra error", dict(counts=(SNLI[0], (62, 1020)))),
                         ("Late cap 5.01%", dict(late=F("0.0501")))):
        s, _, _ = assess(name, "unresolved", **inputs)
        print("  Minimum after integration (USD)", shown(net(s), 2))
    tighter, _, _ = assess("Joint absence cap 1.90%", "supported", both=F("0.019"))
    print("  Net with tighter evidence (USD)", shown(net(tighter), 2),
          "change in lower bound", shown(net(tighter) - net(m), 2))
    print("  Integral batches, fixed cost USD 1,000, minimum net USD")
    first = 5 * ((1_000_000 // (5 * DOLLARS * m)) + 1)
    require(first == 1181880 and net(m, first - 5) <= 0 < net(m, first), "Volume boundary")
    for n in (1_000_000, first - 5, first, 2_000_000):
        print(f"  {n:,} eligible, before integration {shown(net(m,n,0),6)}, net {shown(net(m,n),6)}")
    faster = F("0.0499")
    improved, rate, _ = assess("Late cap 4.99%", "supported", late=faster)
    require(rate == c and improved - m == 1000 * c * (LATE - faster), "Timing effect")
    ceiling = (DOLLARS * improved - 1) / c
    require(F("8.38") < ceiling < F("8.39"), "Premium boundary")
    print("  Reduction in worst expected late calls", shown(1_000_000 * c * (LATE - faster), 2))
    print("  Timing benefit in USD before premium", shown(net(improved) - net(m), 2))
    print("  Break-even premium USD per 1,000 calls", shown(ceiling, 10))
    for u in (0, 8, F("8.38"), F("8.39"), 9, ceiling):
        s, rate, _ = assess("Premium USD " + shown(u, 8), "supported",
                            extra=F(u) / DOLLARS, late=faster)
        require(rate == c and s == improved - c * u / DOLLARS, "Bid cost")
        require((net(s) > 0) == (u < ceiling) and (net(s) == 0) == (u == ceiling), "Bid test")
        if u == 8:
            require(net(s) < 37, "Expense sensitivity")
        print("  Operating USD", shown(net(s, integration=0), 2), "net USD", shown(net(s), 2))
    print("\nIllustrative custom terms, per failure USD 100. Integration is outside the certificate.")
    s, _, status = assess("User scenario", late=args.late_percent / 100,
                          extra=args.premium / DOLLARS)
    amount = net(s, args.volume, args.integration)
    print("Minimum first-year net (USD)", shown(amount, 6))
    print("Supported and strictly positive after integration:", status == "supported" and amount > 0)
    print("These checks do not measure service performance or establish operating permission.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--archive", type=Path, help="Path to the original RC3 zip for the optional recount")
    parser.add_argument("--volume", type=int, default=1_000_000, help="Eligible requests in complete batches of five")
    parser.add_argument("--integration", type=F, default=F(1000), help="First-year fixed cost in USD")
    parser.add_argument("--premium", type=F, default=F(0), help="Additional USD per 1,000 calls")
    parser.add_argument("--late-percent", type=F, default=F(5), help="Maximum percent late across calls")
    opts = parser.parse_args()
    if opts.volume <= 0 or opts.volume % 5 or min(opts.integration, opts.premium) < 0 or not 0 <= opts.late_percent <= 100:
        parser.error("Volume must be positive and divisible by five, charges nonnegative and lateness in [0,100].")
    run(opts)
