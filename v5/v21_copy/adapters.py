"""Graph-backed pairwise and listwise comparator wrappers.

CountingComparator.cmp is a generic three-way cmp(a, b) -> int adapter.
A later hook for a custom-comparator sorter (for example GeblomiSort's
public README form geblomi::sort(begin, end, comparator)) can pass this
cmp, or a thin C++ shim around it. This prototype does not call, clone,
or read those repos beyond that public README note.

PhotonicSort's public README is a value sort (sort_i64), not a custom
cmp hook. A later hook would need a cmp-capable path if one exists.
"""

from __future__ import annotations

from functools import cmp_to_key

from preference_graph import PreferenceGraph


class CountingComparator:
    """Pairwise cmp that consults the graph before calling raw_cmp."""

    def __init__(self, graph: PreferenceGraph, raw_cmp, name=""):
        self.graph = graph
        self.raw_cmp = raw_cmp
        self.name = name
        self.real_calls = 0
        self.inferred = 0
        self.rejected = 0
        self.contradictory_log = []

    def cmp(self, a, b) -> int:
        if a == b:
            return 0
        q = self.graph.query(a, b)
        if q == "lt":
            self.inferred += 1
            return -1
        if q == "gt":
            self.inferred += 1
            return 1
        self.real_calls += 1
        r = self.raw_cmp(a, b)
        if r < 0:
            status = self.graph.add_result(a, b)
            want = -1
        elif r > 0:
            status = self.graph.add_result(b, a)
            want = 1
        else:
            return 0
        if status == "rejected":
            # With graph-first pairwise this is rare: an unknown pair
            # cannot close a cycle by itself. Kept for a bypass or a
            # race with batch updates on the same graph.
            self.rejected += 1
            self.contradictory_log.append({"a": a, "b": b, "raw": r})
            q2 = self.graph.query(a, b)
            if q2 == "lt":
                return -1
            if q2 == "gt":
                return 1
            return 0
        return want

    def as_key(self):
        return cmp_to_key(self.cmp)

    def stats(self):
        return {
            "name": self.name,
            "real_calls": self.real_calls,
            "inferred": self.inferred,
            "rejected": self.rejected,
        }


class CountingListwise:
    """Listwise sorter that skips a batch whose pairs the graph already settles.

    raw_listwise(items) must return a permutation of items, interpreted as
    ascending order: result[0] < result[1] < ... . Each implied pair is
    offered to the graph; cycle-creating edges are discarded and logged.
    """

    def __init__(self, graph: PreferenceGraph, raw_listwise, name=""):
        self.graph = graph
        self.raw_listwise = raw_listwise
        self.name = name
        self.real_calls = 0
        self.skipped_batches = 0
        self.added_pairs = 0
        self.already_pairs = 0
        self.rejected = 0
        self.contradictory_log = []
        self.unresolved_fallbacks = 0

    def _fully_resolved(self, items) -> bool:
        for i, a in enumerate(items):
            for b in items[i + 1 :]:
                if self.graph.query(a, b) == "unknown":
                    return False
        return True

    def order_from_graph(self, items):
        def c(a, b):
            q = self.graph.query(a, b)
            if q == "lt":
                return -1
            if q == "gt":
                return 1
            return 0

        return sorted(items, key=cmp_to_key(c))

    def _record_permutation(self, perm):
        n = len(perm)
        for i in range(n):
            for j in range(i + 1, n):
                status = self.graph.add_result(perm[i], perm[j])
                if status == "added":
                    self.added_pairs += 1
                elif status == "already":
                    self.already_pairs += 1
                elif status == "rejected":
                    self.rejected += 1
                    self.contradictory_log.append(
                        {"a": perm[i], "b": perm[j], "source": "listwise_order"}
                    )

    def sort_batch(self, items):
        items = list(items)
        if len(items) <= 1:
            return items
        if self._fully_resolved(items):
            self.skipped_batches += 1
            return self.order_from_graph(items)
        self.real_calls += 1
        perm = list(self.raw_listwise(items))
        if _multiset(perm) != _multiset(items):
            raise ValueError("listwise result is not a permutation of the batch")
        self._record_permutation(perm)
        return perm

    def stats(self):
        return {
            "name": self.name,
            "real_calls": self.real_calls,
            "skipped_batches": self.skipped_batches,
            "added_pairs": self.added_pairs,
            "already_pairs": self.already_pairs,
            "rejected": self.rejected,
            "unresolved_fallbacks": self.unresolved_fallbacks,
        }


def _multiset(seq):
    counts = {}
    for x in seq:
        counts[x] = counts.get(x, 0) + 1
    return counts
