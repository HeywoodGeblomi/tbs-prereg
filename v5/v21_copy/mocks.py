"""Mock comparators. No LLM or paid API calls."""

from __future__ import annotations

import random


def consistent_cmp(a, b) -> int:
    """True numeric (or rich-comparison) order."""
    return (a > b) - (a < b)


def consistent_listwise(items):
    return sorted(items)


def noisy_cmp(a, b, p, rng: random.Random) -> int:
    """Flip the true pairwise order with probability p. Ties stay ties."""
    true = consistent_cmp(a, b)
    if true == 0:
        return 0
    if rng.random() < p:
        return -true
    return true


def make_noisy_cmp(p, rng: random.Random):
    def cmp(a, b):
        return noisy_cmp(a, b, p, rng)

    return cmp


def make_noisy_listwise(p, rng: random.Random):
    """Return a permutation near the true order.

    Starts from the true ascending list, then does len(items) passes of
    adjacent swaps, each with probability p. The result is always a
    permutation; it can contradict previously recorded edges.
    """

    def listwise(items):
        out = sorted(items)
        if len(out) <= 1:
            return out
        for _ in range(len(out)):
            for i in range(len(out) - 1):
                if rng.random() < p:
                    out[i], out[i + 1] = out[i + 1], out[i]
        return out

    return listwise
