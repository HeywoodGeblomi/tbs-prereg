"""Comparison sorts driven by a generic cmp, plus a simple batched variant.

The batched sorter asks a listwise mock only for a batch the graph cannot
already settle, then records accepted pairwise edges. It is a small
merge-schedule prototype, not the paper's three-round grid TBS.
"""

from __future__ import annotations

from functools import cmp_to_key


def merge_sort(items, cmp_fn):
    def sort(a):
        if len(a) <= 1:
            return a
        mid = len(a) // 2
        left = sort(a[:mid])
        right = sort(a[mid:])
        return _merge_lists(left, right, cmp_fn)

    return sort(list(items))


def _merge_lists(left, right, cmp_fn):
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        if cmp_fn(left[i], right[j]) <= 0:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def binary_insertion_sort(items, cmp_fn):
    a = list(items)
    for i in range(1, len(a)):
        x = a[i]
        lo, hi = 0, i
        while lo < hi:
            mid = (lo + hi) // 2
            if cmp_fn(a[mid], x) <= 0:
                lo = mid + 1
            else:
                hi = mid
        a[lo : i + 1] = [x] + a[lo:i]
    return a


def stdlib_sort(items, cmp_fn):
    """Python's Timsort via functools.cmp_to_key."""
    return sorted(items, key=cmp_to_key(cmp_fn))


def quicksort(items, cmp_fn):
    """Pairwise Lomuto quicksort, last-element pivot.

    This is the local stand-in for the paper's pairwise quicksort (QS 1)
    baseline: each pivot comparison is one pairwise call. It is not the
    LOTUS implementation.
    """
    a = list(items)

    def qs(lo, hi):
        if lo >= hi:
            return
        pivot = a[hi]
        store = lo
        for j in range(lo, hi):
            if cmp_fn(a[j], pivot) < 0:
                a[store], a[j] = a[j], a[store]
                store += 1
        a[store], a[hi] = a[hi], a[store]
        qs(lo, store - 1)
        qs(store + 1, hi)

    if a:
        qs(0, len(a) - 1)
    return a


def transitive_batch_sort(items, listwise, m=8):
    """Merge-style listwise sort that skips batches already implied.

    Recursively sorts halves. A run of length <= m is one listwise call
    (skipped if the graph already orders every pair). A merge of two
    sorted runs takes mixed frontier batches of size up to m and only
    calls listwise when the current heads are not yet ordered.

    Under a consistent listwise, the output is the true ascending order.
    If a batch leaves the head pair unknown, and the listwise wrapper
    provides ask_pair, the merge asks that pair through the voting
    comparator instead of concatenating the runs. If there is still no
    answer, it takes the left head so the merge terminates.
    """
    if m < 2:
        raise ValueError("batch size m must be >= 2")
    a = list(items)
    n = len(a)
    if n <= 1:
        return a

    def rec(lo, hi):
        length = hi - lo
        if length <= 1:
            return
        if length <= m:
            a[lo:hi] = listwise.sort_batch(a[lo:hi])
            return
        mid = (lo + hi) // 2
        rec(lo, mid)
        rec(mid, hi)
        _merge_runs(a, lo, mid, hi, listwise, m)

    rec(0, n)
    return a


def _merge_runs(a, lo, mid, hi, listwise, m):
    left = a[lo:mid]
    right = a[mid:hi]
    graph = listwise.graph
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        q = graph.query(left[i], right[j])
        if q == "unknown":
            take_l = min(len(left) - i, (m + 1) // 2)
            take_r = min(len(right) - j, m - take_l)
            leftover = min(
                m - (take_l + take_r),
                (len(left) - i - take_l) + (len(right) - j - take_r),
            )
            if leftover and take_l < len(left) - i:
                extra = min(leftover, len(left) - i - take_l)
                take_l += extra
                leftover -= extra
            if leftover and take_r < len(right) - j:
                take_r += min(leftover, len(right) - j - take_r)
            batch = left[i : i + take_l] + right[j : j + take_r]
            listwise.sort_batch(batch)
            q = graph.query(left[i], right[j])
        if q == "unknown" and hasattr(listwise, "ask_pair"):
            # Graph still can't settle the heads (a dirty batch records
            # only re-asked conflict pairs). Ask this head pair through
            # the voting comparator.
            q = listwise.ask_pair(left[i], right[j])
        if q == "lt":
            out.append(left[i])
            i += 1
        elif q == "gt":
            out.append(right[j])
            j += 1
        else:
            # Still unknown (no ask_pair, or the ask did not settle).
            # Take the left head so the merge terminates.
            listwise.unresolved_fallbacks += 1
            out.append(left[i])
            i += 1
    out.extend(left[i:])
    out.extend(right[j:])
    a[lo:hi] = out


class RawCounter:
    """Pairwise cmp that always calls raw_cmp. No graph, no inference."""

    def __init__(self, raw_cmp, name=""):
        self.raw_cmp = raw_cmp
        self.name = name
        self.real_calls = 0
        self.inferred = 0
        self.rejected = 0

    def cmp(self, a, b) -> int:
        if a == b:
            return 0
        self.real_calls += 1
        return self.raw_cmp(a, b)

    def stats(self):
        return {
            "name": self.name,
            "real_calls": self.real_calls,
            "inferred": self.inferred,
            "rejected": self.rejected,
        }
