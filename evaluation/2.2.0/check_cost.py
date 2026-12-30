"""Recompute the two cost examples from public summaries with CertHead 2.2.0."""
from fractions import Fraction as F
from importlib.metadata import version
from pathlib import Path
from certhead import joint


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def group(errors, size):
    # Limit the absolute covariance of each absence with an error to 1/4000.
    e = F(errors, size)
    x = e * F(3, 25)
    bounds = [str(x - F(1, 4000)), str(x + F(1, 4000))]
    return dict(error=str(e), ws=bounds, wt=bounds.copy(), st=["0", "1/50"],
                ratio=["0", None])


def examples():
    yield "synthetic", joint.example("tighter"), joint.example("terms")
    # Published group counts only. No benchmark text, model files or individual records.
    case = dict(groups=[group(60, 1127), group(61, 1020)], miss="3/25",
                schedule="expected", ticks=[0, 2], timing=dict(kind="pooled", delay="1/20"))
    terms = dict(observer="instruction_only", max_factor="17/8",
                 per_request="1/2000", per_call="1/200")
    yield "language", case, terms


def assess(case, terms):
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    require(receipt["verified"] is True and receipt["operating_permission"] is False,
            "Unexpected receipt")
    require(receipt["factor"] == "17/8", "Different observation limit")
    margin = min(F(record["minima"][k]["margin"]) for k in ("primary", "alternative"))
    return 1000 * margin, F(record["allocation"]["call_rate"]), receipt["status"]


def main():
    require(version("certhead-ai") == "2.2.0", "This study requires certhead-ai 2.2.0")
    page = Path(__file__).with_name("cost.html").read_text(encoding="utf-8")
    for label, case, terms in examples():
        m, c, state = assess(case, terms)
        require(m > 0 and state == "supported", "Unexpected initial assessment")
        fields = f"m:{m.numerator}n, d:{m.denominator}n, a:{c.numerator}n, b:{c.denominator}n"
        require(fields in page.split(label + ":", 1)[1].split("}", 1)[0],
                "Different inputs in the interactive comparison")
        print(label, "minimum per 1000 requests", m, "call probability", c)
        # Each entry is a charge per 1000 requests or per 1000 calls, respectively.
        for u, v in [(0, F(1, 10)), (F(1, 250), F(1, 20)), (m, 0),
                     (0, m / c), (m - F(1, 10**9), 0), (m + F(1, 10**9), 0)]:
            h = F(terms["per_request"]) + F(u)/1000
            fee = F(terms["per_call"]) + F(v)/1000
            actual, rate, result = assess(case, dict(terms, per_request=str(h), per_call=str(fee)))
            require(c == rate and m - u - c*v == actual, "Different margin or call rate")
            require((actual > 0) == (result == "supported"), "Unexpected decision")
            print("  additions", u, v, "minimum", actual, result)
    print("Verified two initial cases and twelve comparisons with additional charges.")


if __name__ == "__main__":
    main()
