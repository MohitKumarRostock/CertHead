"""Exact inversion of two inclusive hypergeometric tails for a finite count."""

from math import comb


def _lower(N, n, x, denom, samples):
    """Least compatible total K with Pr_K[X >= x] > 1/denom."""
    left, right = x, N - n + x
    if x == 0:
        return 0
    while left < right:
        K = (left + right) // 2
        # All totals in the search range permit exactly x observed successes.
        term = comb(K, x) * comb(N - K, n - x)
        tail = term
        for i in range(x, min(n, K)):
            if tail * denom > samples:
                break
            # Ratio of successive counts of samples. Divide only after
            # multiplying both factors to retain exact integer arithmetic.
            term = term * (K - i) * (n - i) // ((i + 1) * (N - K - n + i + 1))
            tail += term
        if tail * denom > samples:
            right = K
        else:
            left = K + 1
    return left


def interval(N, n, x, denom):
    """Return inclusive endpoints for the number of successes in N units.

    A simple random sample of size n without replacement has x successes.
    A total is retained when both inclusive tails exceed 1/denom strictly.
    Arguments must be Python integers with 0 <= x <= n <= N and denom >= 2.
    The coverage bound 1 - 2/denom refers to this one prespecified interval.
    """
    if any(type(v) is not int for v in (N, n, x, denom)):
        raise ValueError("Expected four integer arguments")
    if not 0 <= x <= n <= N or denom < 2:
        raise ValueError("Require 0 <= x <= n <= N and denom >= 2")
    if n == 0:
        return 0, N
    if n == N:
        return x, x
    samples = comb(N, n)
    lo = _lower(N, n, x, denom, samples)
    # Reverse the two outcomes to invert the opposite tail.
    hi = N - _lower(N, n, n - x, denom, samples)
    if lo > hi:
        raise ArithmeticError("Inconsistent inversion")
    return lo, hi
