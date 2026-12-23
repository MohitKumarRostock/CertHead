"""Integer sampling, randomized response and directed rounding."""
from fractions import Fraction as F
import secrets


def rounded(x):
    """Nearest integer, with ties toward positive infinity."""
    return (2 * x.numerator + x.denominator) // (2 * x.denominator)


def fixed(x, up=True, digits=10):
    """Directed decimal rounding of a Fraction for public reports."""
    unit = 10 ** digits
    z = F(x) * unit
    k = z.numerator // z.denominator
    if up and z.denominator != 1:
        k += 1
    return f"{'-' if k < 0 else ''}{abs(k)//unit}.{abs(k)%unit:0{digits}}"


def exp_sum(x, terms=48):
    term = total = F(1)
    for i in range(1, terms + 1):
        term *= x / i
        total += term
    return total


def rr_ratio(epsilon):
    """Positive Taylor sum rounded down. The actual ratio is <= exp(epsilon)."""
    return F(exp_sum(F(epsilon)) * 10**10 // 1, 10**10)


def randomize(index, size, ratio):
    """One draw. Only the result of this function may cross the client boundary."""
    if type(index) is not int or not 0 <= index < size or ratio < 1:
        raise ValueError("Invalid randomized response parameters")
    p, q = ratio.numerator, ratio.denominator
    draw = secrets.randbelow(p + (size - 1) * q)
    # q outcomes per symbol, plus p-q extra outcomes for the assigned one.
    if draw < size*q:
        return draw // q
    return index


def beta(sensitivity, budget):
    return F(sensitivity) / (sensitivity + F(budget))


def _power_coin(a, b, k):
    """Return True with probability (a/b)**k, for k*(1-a/b) <= 1.

    Write q = 1 - a/b. At step i, continue with probability (k-i+1)*q/i.
    The probability of at least i successes is therefore binom(k,i)*q**i.
    The probability of stopping after an even number of successes is the
    alternating sum of these tails, exactly (1-q)**k. The expected number
    of draws is at most (1+q)**k <= e. No large powers are computed.
    """
    gap = b - a
    if k < 0 or k * gap > b:
        raise ValueError("Power exceeds the supported block length")
    successes = 0
    while successes < k:
        if secrets.randbelow(b * (successes + 1)) >= (k - successes) * gap:
            break
        successes += 1
    return successes % 2 == 0


def noise(param):
    """Difference of independent geometric draws with exact rational probabilities."""
    if not 0 < param < 1:
        raise ValueError("Invalid noise law")
    a, b = param.numerator, param.denominator
    block = b // (b - a)

    def geom():
        count = 0
        if block < 10:
            while secrets.randbelow(b) < a:
                count += 1
            return count

        # A full block continues with probability param**block. Independently,
        # the accepted remainder j has mass proportional to param**j, giving
        # P(count + j = t) = (1 - param) * param**t for every t >= 0.
        while _power_coin(a, b, block):
            count += block
        while True:
            j = secrets.randbelow(block)
            if _power_coin(a, b, j):
                return count + j

    return geom() - geom()


def _exp_coin(x):
    """Return True with probability exp(-x) for nonnegative rational x.

    For a part t <= 1, the chance of at least i consecutive successes with
    probabilities t/j, j = 1,...,i, is t**i / i!. The probability of an even
    run length is the alternating sum of these tails, exp(-t). For x > 1
    require success on each independent part, stopping on the first failure.
    """
    if x < 0:
        raise ValueError("The exponential coin requires a nonnegative argument")
    remaining, denominator = x.numerator, x.denominator
    while remaining:
        part = min(remaining, denominator)
        successes = 0
        while secrets.randbelow(denominator * (successes + 1)) < part:
            successes += 1
        if successes % 2:
            return False
        remaining -= part
    return True


def laplace_noise(rate):
    """Sample floor(X) exactly for centered Laplace X of positive rational rate.

    For an integer statistic S, S + floor(X) equals floor(S + X), a
    postprocessing of the continuous release. The sign is uniform and
    floor(abs(X)) is geometric with continuation probability exp(-rate).
    """
    rate = F(rate)
    if rate <= 0:
        raise ValueError("Laplace rate must be positive")
    # Split the magnitude into complete blocks and an independent remainder.
    # For rate < 1, the block rate lies in (1/2, 1] even on very fine lattices.
    block = max(1, rate.denominator // rate.numerator)
    block_rate = block * rate
    magnitude = 0
    while _exp_coin(block_rate):
        magnitude += block
    if block > 1:
        # The accepted remainder has mass proportional to exp(-rate * j).
        while True:
            j = secrets.randbelow(block)
            if _exp_coin(rate * j):
                magnitude += j
                break
    # floor(-x) = -floor(x) - 1 except on a probability-zero set.
    return magnitude if secrets.randbelow(2) == 0 else -magnitude - 1
