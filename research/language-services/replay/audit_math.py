"""Deterministic rational calculations for the recorded CertHead experiments."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import prod

APPROVAL_SIZE = F(1, 20)
MAX_REVIEW = F(1, 5)
MAX_RISK = F(1, 20)
APPROVAL_RATIO = F(8, 3)
REFERRAL_RATIO = F(369, 50)
HIGH = F(4, 5)
LOW = F(40, 369)
# G = correct admission, R = rejection, B = incorrect admission.
LOSS = {"G": LOW, "R": HIGH + 20 * (1 - HIGH), "B": LOW + 20 * (1 - LOW)}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def performance(rejected, bad=F(0)):
    """Evaluate the fixed referral policy on population masses, before the coin."""
    check(0 <= rejected <= 1 and 0 <= bad <= 1 - rejected, "Inconsistent state masses")
    review = HIGH * rejected + LOW * (1 - rejected)
    failures = (1 - HIGH) * rejected + (1 - LOW) * bad
    risk = failures / (1 - review)
    return dict(review=review, risk=risk, correct_automatic=1 - review - failures,
                cost=review + 20 * failures, meets_limits=review <= MAX_REVIEW and risk <= MAX_RISK)


def risk_floor(error):
    """Perfect knowledge of error groups on a register of fixed, deterministic proposals."""
    check(0 <= error <= 1, "Error fraction outside [0, 1]")
    if error == 0 or error == 1:
        return error
    w, r = MAX_REVIEW, REFERRAL_RATIO
    u = min(w * r / (1 + (r - 1) * error),
            (w + (1 - error) * (r - 1)) / (error + r * (1 - error)))
    v = (w - error * u) / (1 - error)
    check(0 <= v <= u <= 1 and u <= r * v and 1 - v <= r * (1 - u), "Infeasible oracle")
    return error * (1 - u) / (1 - w)


def noise(k):
    """Integer CDF of symmetric geometric noise with mass proportional to (3/8)^|k|."""
    if k < 0:
        return F(8, 11) * F(3, 8) ** (-k)
    return 1 - F(3, 11) * F(3, 8) ** k


def expectation(n, p, k):
    """E[noise(k-Z)] for Z binomial. Compute both tails using integer weights."""
    check(0 <= n and k <= n and 0 < p < 1, "Invalid binomial boundary")
    a = p.numerator
    b = p.denominator - a
    # For j>k the CDF uses (3/8)^(j-k). Start at the full generating function.
    right = (8 * b + 3 * a) ** n
    total_left = weighted_left = 0
    weight = b ** n
    for j in range(k + 1):
        right -= weight * 3 ** j * 8 ** (n - j)
        total_left += weight
        weighted_left += weight * 3 ** (k - j) * 8 ** j
        weight = weight * (n - j) * a // ((j + 1) * b)
    left = total_left - F(3 * weighted_left, 11 * 8 ** k) if k >= 0 else F(0)
    return (left + F(8 * right, 11 * 8 ** n) * APPROVAL_RATIO ** k) / (a + b) ** n


@lru_cache(maxsize=128)
def cutoff(n, p):
    """The integer immediately below the calibrated cutoff and its fractional part."""
    check(type(n) is int and n >= 0 and 0 < p < 1, "Invalid test")
    lo, hi = -3, n
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if expectation(n, p, mid) <= APPROVAL_SIZE:
            lo = mid
        else:
            hi = mid
    x, y = expectation(n, p, lo), expectation(n, p, hi)
    check(x <= APPROVAL_SIZE < y, "Calibration failed")
    return lo, (APPROVAL_SIZE - x) / (y - x)


def probability(n, p, count):
    check(type(count) is int and 0 <= count <= n, "Invalid adverse count")
    k, weight = cutoff(n, p)
    return (1 - weight) * noise(k - count) + weight * noise(k + 1 - count)


def service(n, reviews, failures):
    check(type(n) is int and n > 0, "Empty assessment")
    return min(probability(n, MAX_REVIEW, reviews),
               probability(n - reviews, MAX_RISK, failures))


def envelope(x):
    """Minimum of 1 - r^(-k) + x r^(-2k) over nonnegative integer k."""
    check(x >= 0, "Negative product")
    r = APPROVAL_RATIO
    scale = F(1)
    while x > scale * r / (r + 1):
        scale *= r
    return 1 - 1 / scale + x / scale ** 2


def paired(pairs):
    """Paired product comparison using the original full three-state cost range."""
    counts = Counter(pairs)
    size = sum(counts.values())
    check(size > 0, "Empty comparison")
    bound = max(LOSS.values()) - min(LOSS.values())
    stake = (APPROVAL_RATIO - 1) / ((APPROVAL_RATIO + 1) * bound)
    differences = {pair: LOSS[pair[1]] - LOSS[pair[0]] for pair in counts}
    mean = sum(differences[k] * num for k, num in counts.items()) / size
    product = prod((1 + stake * differences[k]) ** num for k, num in counts.items())
    return mean, envelope(APPROVAL_SIZE * product), dict(sorted(counts.items()))


def prefix_bit(prob, prefix):
    """Recover a recorded decision only when all continuations give the same bit."""
    check(0 <= prob <= 1 and len(prefix) == 64
          and all(x in "0123456789abcdef" for x in prefix), "Invalid prefix")
    left = int(prefix, 16)
    denominator = 1 << 256
    if prob <= F(left, denominator):
        return 0
    if prob >= F(left + 1, denominator):
        return 1
    raise ValueError("The recorded prefix does not determine this decision")
