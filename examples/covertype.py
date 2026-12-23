"""Replay the Covertype score-tree comparison in Table 6 of arXiv:2612.36569v1.

Run "python -m examples.covertype" from the project root. The two targets
use the same published counts with different simultaneous error allowances.
This example never opens the original records or samples fresh noise.

Pinned sources, first tree and four-leaf cap:
https://github.com/MohitKumarRostock/certified-private-task-adaptation/blob/fe20e938ebb77215d01a4341c9e207f865d810cc/research_continuation/prospective_gate/results/assessment_release.json
https://github.com/MohitKumarRostock/certified-private-task-adaptation/blob/fe20e938ebb77215d01a4341c9e207f865d810cc/research_continuation/public_only/results/public_only_models.json
https://github.com/MohitKumarRostock/certified-private-task-adaptation/blob/fe20e938ebb77215d01a4341c9e207f865d810cc/research_continuation_2/retained_comparison/results/comparison_table.csv
"""

from fractions import Fraction as F

from certhead.bounds import ceil, radius, sampling
from certhead.optimizer import moments, optimize
from certhead.paired import paired_rules


# Left-to-right finest leaves, each with noisy counts for labels zero and one.
COUNTS = (
    (15086, 1123), (6826, 1662), (10034, 4115), (4750, 2957),
    (4342, 4492), (3716, 6293), (5578, 18666), (1131, 9213),
)
PUBLIC = {"ticks": [3, 6], "segments": [[0, 4, 0], [4, 8, 1]]}
N, POOL = 100_000, 161_012
CAP, GRID, OUTPUTS, RATIO = 4, 10, 4, F(4)
GAMMA = F(1, 100)
# Prop. 4.2 applies to the full grid and all permitted summaries for this study.
ALLOWANCE = F(1, 4 * GRID**2)


def calibration():
    """Check the published allowances using the full two-tree joint event."""
    # Two trees, eight finest leaves apiece, two binary targets per leaf.
    p = 2 * len(COUNTS) * 2
    t = radius(F(4, 5), p, F(1, 100))
    # Serfling's finite-population correction for sampling without replacement.
    correction = 1 - F(N - 1, POOL)
    minimum = sampling(N, 2 * p, F(1, 25), correction)
    count_error = ceil(N * minimum)
    s = F(count_error, N)
    omega = t + count_error
    if (t, s, omega) != (36, F(187, 50_000), 410):
        raise ArithmeticError("Calibration differs from the published Covertype study")
    return t, s, omega


def replay(full_pool=True):
    """Compute exact paired and separate bounds for the indicated target law."""
    t, _, omega = calibration()
    width = omega if full_pool else t
    rules = paired_rules(COUNTS, N, width, CAP, GRID, OUTPUTS, RATIO,
                         PUBLIC, GAMMA, ALLOWANCE)

    # For a separate comparison, upper-bound public risk and lower-bound
    # the best grid risk individually. Binary squared losses are nonnegative.
    value, radius = F(0), F(0)
    for start, end, j in PUBLIC["segments"]:
        mean, second = moments(PUBLIC["ticks"], GRID, RATIO, j)
        c0, c1 = second, 1 - 2 * mean + second
        for a, b in COUNTS[start:end]:
            value += c0 * a + c1 * b
            radius += width * (c0 + c1)
    lower = max(F(0), (value - radius) / N)
    upper = min(F(1), (value + radius) / N)
    shifted = [(a - width, b - width) for a, b in COUNTS]
    fit = optimize(shifted, CAP, GRID, OUTPUTS, RATIO)
    best_lower = max(F(0), F(fit["objective"]) / N)
    return {"rules": rules, "risk_lower": str(lower), "risk_upper": str(upper),
            "separate_upper": str(upper - best_lower + ALLOWANCE)}


def _display(value):
    scaled = F(value) * 10**8
    if scaled.denominator != 1:
        return str(F(value))
    whole, part = divmod(int(scaled), 10**8)
    return f"{whole}.{part:08d}"


def main():
    print("Covertype  |  Score tree  |  Requested risk reduction 0.01")
    t, s, omega = calibration()
    print(f"Verified joint allowances   t = {t}   s = {s}   omega = {omega}")
    for full_pool in (False, True):
        row = replay(full_pool)
        rules = row["rules"]
        print()
        print("Full pool, 161,012 records, at least 95% coverage" if full_pool else
              "Assessment sample, 100,000 records, at least 99% coverage")
        print("  Public risk interval    ", _display(row["risk_lower"]), "to",
              _display(row["risk_upper"]))
        print("  Grid gain upper bound   ", _display(rules["public"]["upper"]))
        print("  Paired with allowance   ", _display(rules["rule0"]["upper"]))
        print("  Separate with allowance ", _display(row["separate_upper"]))
        if full_pool:
            for name, key in (("Rule 0", "rule0"), ("Rule 2", "rule2")):
                decision = rules[key]
                print(f"  {name}  ", "train" if decision["train"] else
                      f"retain {decision['anchor']} model and skip {POOL - N:,} reserved records")
    print()
    print("Rule 0 was prospective. Rule 2 is a retrospective replay.")
    print("The pool result does not certify future population risk.")


if __name__ == "__main__":
    main()
