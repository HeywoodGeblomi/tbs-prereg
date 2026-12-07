"""v5 metrics: exact-sort and Kendall distance with the r3 non-permutation rule."""

from __future__ import annotations


def score(output, n):
    out = list(output)
    if len(out) != n or sorted(out) != list(range(n)):
        return {"exact": False, "kd": 1.0, "tau": -1.0, "perm": False}
    pairs = n * (n - 1) // 2
    if pairs == 0:
        return {"exact": True, "kd": 0.0, "tau": 1.0, "perm": True}
    d = 0
    for i in range(n):
        ai = out[i]
        for j in range(i + 1, n):
            if ai > out[j]:
                d += 1
    return {
        "exact": d == 0,
        "kd": d / pairs,
        "tau": (pairs - 2 * d) / pairs,
        "perm": True,
    }
