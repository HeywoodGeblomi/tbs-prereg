"""Raw pairwise quicksort baseline. Same Lomuto, last-element pivot as v3.

Copied into v4 so this tree does not import or invoke v3 bench.py.
Seeding helpers match v3 bench.py: shuffle with Random(seed); p=0 is
consistent; p>0 uses make_noisy_cmp(p, Random(seed + salt)).
"""

from __future__ import annotations

import random

from mocks import consistent_cmp, make_noisy_cmp
from settings import MAJ_NOISE_SALT, QS_NOISE_SALT


def shuffled(n, seed):
    items = list(range(n))
    random.Random(seed).shuffle(items)
    return items


def cmp_for(p, seed, salt):
    if p == 0:
        return consistent_cmp
    return make_noisy_cmp(p, random.Random(seed + salt))


def majority_cmp(p, seed):
    return cmp_for(p, seed, MAJ_NOISE_SALT)


def quicksort_cmp(p, seed):
    return cmp_for(p, seed, QS_NOISE_SALT)


def quicksort_raw(items, cmp_fn):
    """Lomuto quicksort, last-element pivot. Same as v3 / v2_1."""
    a = list(items)
    calls = [0]

    def cmp(x, y):
        if x == y:
            return 0
        calls[0] += 1
        return cmp_fn(x, y)

    def qs(lo, hi):
        if lo >= hi:
            return
        pivot = a[hi]
        store = lo
        for j in range(lo, hi):
            if cmp(a[j], pivot) < 0:
                a[store], a[j] = a[j], a[store]
                store += 1
        a[store], a[hi] = a[hi], a[store]
        qs(lo, store - 1)
        qs(store + 1, hi)

    if a:
        qs(0, len(a) - 1)
    return a, calls[0]
