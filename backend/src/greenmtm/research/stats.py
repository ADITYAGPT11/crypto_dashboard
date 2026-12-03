"""Small exact statistics, numpy-free: binomial tail and Benjamini-Hochberg."""

from __future__ import annotations

import math
from collections.abc import Sequence


def binom_sf(k: int, n: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p): the one-sided p-value of k or more successes."""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    lp, lq = math.log(p), math.log1p(-p)
    lgn = math.lgamma(n + 1)

    def logpmf(i: int) -> float:
        return lgn - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq

    # Sum from the largest term outwards in log space; terms beyond the mode only shrink.
    logs = [logpmf(i) for i in range(k, n + 1)]
    top = max(logs)
    return min(1.0, math.exp(top) * sum(math.exp(x - top) for x in logs))


def benjamini_hochberg(pvalues: Sequence[float], q: float) -> list[bool]:
    """Which hypotheses pass at false-discovery rate ``q`` (Benjamini & Hochberg 1995)."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    cut = 0
    for rank, i in enumerate(order, start=1):
        if pvalues[i] <= rank / m * q:
            cut = rank
    passed = [False] * m
    for i in order[:cut]:
        passed[i] = True
    return passed
