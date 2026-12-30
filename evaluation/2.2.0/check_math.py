"""Exact enumeration for the CertHead 2.2.0 private intervention worksheet."""

from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction as R
from importlib.metadata import version
from itertools import product
from math import prod


BITS = tuple(product((0, 1), repeat=5))
A = tuple(R(k, 2560) for k in (781, 499, 376, 304, 256))
M = R(1, 8)
Q = R(11, 40)
CAP = R(1, 16)
WIDE = R(3, 40)
LIMIT = R(368084676887, 5253613981440)
FEE = R(39733803047, 3994935631720)


def require(test, label):
    if not test:
        raise ArithmeticError(label)


def call(reports, i):
    return A[sum(reports) - reports[i]] / (1 if reports[i] else 4)


def observations():
    """Distribution of each observation for every primary absence vector."""
    instructions, suppliers = {}, {}
    for state in BITS:
        simple, joint = defaultdict(R), defaultdict(R)
        for reports in BITS:
            weight = R(4 ** sum(s == z for s, z in zip(state, reports)), 5**5)
            skip = R(1)
            for i, z in enumerate(reports):
                p = call(reports, i)
                simple[i] += p * weight
                joint[i, z] += p * weight
                skip -= p
            require(skip >= 0, "Call probabilities exceed one")
            simple[None] += skip * weight
            joint[None] += skip * weight
        require(sum(simple.values()) == sum(joint.values()) == 1, "Observation mass")
        instructions[state], suppliers[state] = simple, joint
    return instructions, suppliers


def factor(laws):
    """All atoms have positive probability in this timely-call exercise."""
    return max(
        p / laws[state[:i] + (1 - state[i],) + state[i + 1:]][atom]
        for state in BITS for i in range(5) for atom, p in laws[state].items()
    )


def performance(g, fee):
    """Enumerate availability, reports and actions at one representative position."""
    states = {(0, 0): 1 - 2*M + g, (0, 1): M - g, (1, 0): M - g, (1, 1): g}
    require(min(states.values()) >= 0 and sum(states.values()) == 1, "Availability")
    mass = c = loss = failure = uncalled_failure = R(0)
    for (s, t), prob in states.items():
        for reports in BITS:
            z = reports[0]
            weight = prob * R(4 if s == z else 1, 5)
            weight *= prod(Q if bit else 1 - Q for bit in reports[1:])
            p = call(reports, 0)
            mass += weight
            c += weight * p
            loss += weight * (s - R(1 + z, 4)) ** 2
            uncalled_failure += weight * (1 - p) * s
            failure += weight * ((1 - p) * s + p * (t if z else s))
    require(mass == 1 and c == R(99873390793, 1048576000000), "Call rate")
    require(loss == R(81, 640) and failure < R(1, 5), "Squared loss or overall failure")
    require(uncalled_failure / (1 - c) < R(1, 5), "Uncalled failure")
    savings = []
    for price in (R(0), R(1)):
        cost = failure + price/100 + price*c/50 + R(1, 250) + R(1, 2000) + (R(1, 200) + fee)*c
        savings.extend([M + price/100 - cost, M + price/50 - cost])
    return min(savings)


def compare(instruction, limit, fee, expected, margin, ratio):
    from certhead import joint
    group = dict(error="0", ws=["0", "0"], wt=["0", "0"],
                 st=["0", str(limit)], ratio=["0", None])
    case = dict(groups=[group, group.copy()], miss="1/8", schedule="expected", ticks=[1, 2],
                timing=dict(kind="pointwise", low="1", high="1"))
    terms = dict(observer=instruction, max_factor="17/8", per_request="1/2000",
                 per_call=str(R(1, 200) + fee))
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    require(receipt["verified"] is True and receipt["operating_permission"] is False, "Receipt")
    require(receipt["status"] == expected and R(receipt["factor"]) == ratio, "Decision")
    require(R(record["minima"]["primary"]["margin"]) == margin, "Minimum saving")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true", help="Also compare with certhead-ai 2.2.0")
    args = parser.parse_args()
    if args.compare:
        require(version("certhead-ai") == "2.2.0", "This comparison requires certhead-ai 2.2.0")
    simple, supplier = map(factor, observations())
    require((simple, supplier) == (R(17, 8), R(4)), "Probability ratios")
    print("Privacy factors for the instruction and for the instruction with supplier", simple, supplier)
    for limit, fee, visible, expected in (
        (CAP, R(0), False, "supported"),
        (WIDE, R(0), False, "unresolved"),
        (LIMIT, R(0), False, "unresolved"),
        (CAP, FEE, False, "unresolved"),
        (CAP, R(1, 100), False, "unresolved"),
        (CAP, R(0), True, "excluded"),
    ):
        ratio = supplier if visible else simple
        observer = "instruction_and_supplier" if visible else "instruction_only"
        saving = performance(limit, fee)
        require(performance(R(0), fee) > 0, "Zero overlap should qualify on performance")
        if limit == LIMIT or fee == FEE:
            require(saving == 0, "Strict boundary")
        result = "supported" if saving > 0 else "unresolved"
        if ratio > R(17, 8):
            result = "excluded"
        require(result == expected, "Worksheet decision")
        if args.compare:
            compare(observer, limit, fee, result, saving, ratio)
        print(observer, "cap", limit, "extra fee", fee, "minimum saving", saving, result)
    print("Six exact cases checked" + (" against CertHead 2.2.0" if args.compare else ""))


if __name__ == "__main__":
    main()
