"""Mock pairwise comparators for tests and the local benchmark. No LLM calls."""

from __future__ import annotations

import random


def consistent_cmp(a, b) -> int:
    """True numeric (or rich-comparison) order."""
    return (a > b) - (a < b)


def make_noisy_cmp(p, rng: random.Random):
    """Flip the true pairwise order with probability p. Ties stay ties."""

    def cmp(a, b):
        true = consistent_cmp(a, b)
        if true == 0:
            return 0
        if rng.random() < p:
            return -true
        return true

    return cmp
