"""Kendall tau and exact-sort checks."""

from __future__ import annotations


def is_exactly_sorted(seq):
    return all(seq[i] <= seq[i + 1] for i in range(len(seq) - 1))


def kendall_stats(output):
    """Kendall tau and distance of *output* vs ascending true order.

    Items must be unique and totally ordered by <. For the benchmark
    they are a permutation of 0..n-1.

    Returns tau = (C-D)/C(n,2), discordant D, and D/C(n,2).
    """
    items = list(output)
    n = len(items)
    pairs = n * (n - 1) // 2
    if pairs == 0:
        return {"tau": 1.0, "discordant": 0, "distance_normalized": 0.0}
    discordant = 0
    for i in range(n):
        ai = items[i]
        for j in range(i + 1, n):
            if ai > items[j]:
                discordant += 1
    concordant = pairs - discordant
    return {
        "tau": (concordant - discordant) / pairs,
        "discordant": discordant,
        "distance_normalized": discordant / pairs,
    }
