"""Exact joint calibration of geometric assessment errors, using public data only."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb

from .contract import _decimal
from .design import _width


def _powers(m, t, first):
    """Coefficients of (z**first + ... + z**t)**j for j = 0,...,m."""
    powers = [[1]]
    for j in range(1, m + 1):
        previous = powers[-1]
        row, window = [], 0
        for i in range(j * t + 1):
            if 0 <= i - first < len(previous):
                window += previous[i - first]
            if i > t:
                window -= previous[i - t - 1]
            row.append(window)
        powers.append(row)
    return powers


def _one_label(m, t, beta):
    """Integer probabilities indexed by positive and negative mass, and denominator."""
    # Choose k strictly positive coordinates. Zeros occur on the other side
    # only. Every vector at (p,q) has identical probability since |w| sums to p+q.
    positive, other = _powers(m, t, 1), _powers(m, t, 0)
    limit = m * t
    counts = [[0] * (limit + 1 - p) for p in range(limit + 1)]
    for k in range(m + 1):
        ways = comb(m, k)
        for p, np in enumerate(positive[k]):
            if np:
                row = counts[p]
                factor = ways * np
                for q, nq in enumerate(other[m - k]):
                    row[q] += factor * nq
    a, b = beta.numerator, beta.denominator
    den = (b + a)**m * b**limit
    weights = [(b - a)**m * b**limit]
    for _ in range(limit):
        weights.append(weights[-1] // b * a)
    for p, row in enumerate(counts):
        for q, number in enumerate(row):
            row[q] = number * weights[p + q]
    return counts, den


def _coverage(num, den, confidence):
    if num * confidence.denominator < den * confidence.numerator:
        raise ArithmeticError("Insufficient geometric probability")
    value = F(num, den)
    # Keep extreme public rational parameters printable. Round down only in
    # the summary, after both choices have been made using full integers.
    if value.denominator.bit_length() > 12000:
        value = max(confidence, F(num * 10**16 // den, 10**16))
    return str(value)


@lru_cache(maxsize=64)
def _thresholds(m, central, confidence):
    t = _width(m, central, confidence)
    if t > 40:
        return t, m*t, 2*m*t, str(confidence), "box"
    table, den = _one_label(m, t, 2 / (2 + central))
    shells = [0] * len(table)
    for p, row in enumerate(table):
        for q, weight in enumerate(row):
            shells[max(p, q)] += weight
    # Both labels are independent, so the probability of the mass event
    # is the square of its one-label probability. Use a common denominator.
    u, v = confidence.numerator, confidence.denominator
    target = u * den**2
    midpoint = target + v * sum(shells)**2
    inside = 0
    for mass, weight in enumerate(shells):
        inside += weight
        if 2 * v * inside**2 >= midpoint:
            break

    net = [0] * (2 * mass + 1)
    for p, row in enumerate(table[:mass + 1]):
        for q, weight in enumerate(row[:mass + 1]):
            net[mass + p - q] += weight
    # The two labels have identical net distributions. Nonzero absolute
    # differences have two possible signs, each with the same probability.
    joint = 0
    for contrast in range(len(net)):
        same_lag = sum(x * y for x, y in zip(net, net[contrast:]))
        joint += same_lag * (2 if contrast else 1)
        if v * joint >= target:
            return t, mass, contrast, _coverage(joint, den**2, confidence), "joint"
    raise ArithmeticError("Inconsistent geometric calibration")


def calibrate(cells, central, confidence):
    """Return simultaneous bounds for a signed binary histogram of 2*cells counts.

    The sole inputs are the public leaf count, central epsilon and target
    confidence. A new dictionary is returned even for cached calibrations.
    """
    if type(cells) is not int or cells not in (2, 4, 8):
        raise ValueError("Expected 2, 4 or 8 cells")
    eps = _decimal(central, "central", F(1, 100), 20)
    level = _decimal(confidence, "confidence", F(1, 2), F("0.999999"))
    radius, mass, contrast, coverage, method = _thresholds(cells, eps, level)
    return dict(radius=radius, mass=mass, contrast=contrast,
                coverage_lower=coverage, method=method)
