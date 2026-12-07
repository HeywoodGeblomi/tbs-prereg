"""Pre-registered metrics for v2."""

from __future__ import annotations


def is_exactly_sorted(seq):
    return all(seq[i] <= seq[i + 1] for i in range(len(seq) - 1))


def kendall_stats(output):
    """Kendall tau and distance of *output* vs ascending true order.

    Items must be unique and totally ordered by <. For the benchmark
    they are a permutation of 0..n-1.

    Returns a dict:
      tau: (C - D) / C(n,2), 1 is a perfect match, -1 is reversed
      discordant: D, the Kendall distance (number of inverted pairs)
      distance_normalized: D / C(n,2), 0 is perfect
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
    tau = (concordant - discordant) / pairs
    return {
        "tau": tau,
        "discordant": discordant,
        "distance_normalized": discordant / pairs,
    }
