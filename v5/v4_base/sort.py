"""Majority-vote or escalate-on-conflict sort on a preference graph.

Public API: noisy_sort(items, compare, k_max=5, verify=False, mode="majority").

mode="majority" is the v3 method (adaptive majority on every unknown pair).
mode="escalate" asks twice and only continues to a k_max majority when
those two asks disagree. That is the v4 attempt to cut low-noise
overhead (two asks when the comparator is consistent, vs three for
k_max=5 majority). A first unknown edge cannot close a cycle, so a
cycle-triggered escalate would never run in this sequential sorter.

The comparator is any callable(a, b) -> int. This module has no model
client and no network code.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from preference_graph import PreferenceGraph
from vote import K_MAX, MajorityVoter

VERIFY_PASSES = 2
MODES = ("majority", "escalate")


def merge_sort(items, cmp_fn):
    """Same merge sort used by v3 / v2_1 majority_merge."""

    def sort(a):
        if len(a) <= 1:
            return a
        mid = len(a) // 2
        return _merge(sort(a[:mid]), sort(a[mid:]), cmp_fn)

    return sort(list(items))


def _merge(left, right, cmp_fn):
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


class GraphMajorityCmp:
    """Graph-first cmp: skip implied pairs, majority-vote the rest."""

    def __init__(self, graph: PreferenceGraph, voter: MajorityVoter):
        self.graph = graph
        self.voter = voter
        self.inferred = 0
        self.rejected = 0
        self.n_escalations = 0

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
        sign, _lt, _gt = self.voter.vote(a, b)
        if sign < 0:
            st = self.graph.add_result(a, b)
            want = -1
        elif sign > 0:
            st = self.graph.add_result(b, a)
            want = 1
        else:
            return 0
        if st == "rejected":
            self.rejected += 1
            q2 = self.graph.query(a, b)
            if q2 == "lt":
                return -1
            if q2 == "gt":
                return 1
            return 0
        return want


class GraphEscalateCmp:
    """Ask twice; majority-vote only when those two asks disagree.

    Both asks count toward the majority if an escalation happens.
    A consistent comparator always agrees, so each unknown pair is
    asked twice and there is no escalation. A first unknown edge
    cannot close a cycle in this sequential sorter, so disagreement
    (not cycle detection) is the escalate trigger.
    """

    def __init__(self, graph: PreferenceGraph, raw_cmp, k_max=K_MAX):
        if k_max < 1:
            raise ValueError("k_max must be >= 1")
        self.graph = graph
        self.raw_cmp = raw_cmp
        self.k_max = k_max
        self.real_calls = 0
        self.n_votes = 0
        self.n_reasks = 0
        self.n_early_stops = 0
        self.inferred = 0
        self.rejected = 0
        self.n_escalations = 0

    def _ask(self, a, b) -> int:
        self.real_calls += 1
        return self.raw_cmp(a, b)

    def _tally(self, sign, lt, gt):
        if sign < 0:
            return lt + 1, gt
        if sign > 0:
            return lt, gt + 1
        return lt, gt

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

        self.n_votes += 1
        first = self._ask(a, b)
        if first == 0:
            return 0
        if self.k_max == 1:
            return self._commit(a, b, first)

        second = self._ask(a, b)
        self.n_reasks += 1
        if second == 0 or (first < 0) == (second < 0):
            sign = first if second == 0 else first
            return self._commit(a, b, sign)

        self.n_escalations += 1
        lt, gt = 0, 0
        lt, gt = self._tally(first, lt, gt)
        lt, gt = self._tally(second, lt, gt)
        asked = 2
        while asked < self.k_max:
            r = self._ask(a, b)
            lt, gt = self._tally(r, lt, gt)
            asked += 1
            rem = self.k_max - asked
            if lt > gt + rem or gt > lt + rem:
                if asked < self.k_max:
                    self.n_early_stops += 1
                break
        self.n_reasks += asked - 2
        if lt > gt:
            sign = -1
        elif gt > lt:
            sign = 1
        else:
            return 0
        return self._commit(a, b, sign)

    def _commit(self, a, b, sign):
        if sign < 0:
            st = self.graph.add_result(a, b)
            want = -1
        elif sign > 0:
            st = self.graph.add_result(b, a)
            want = 1
        else:
            return 0
        if st == "rejected":
            self.rejected += 1
            q2 = self.graph.query(a, b)
            if q2 == "lt":
                return -1
            if q2 == "gt":
                return 1
            return 0
        return want


def verify_adjacent(items, voter: MajorityVoter, graph=None, max_passes=VERIFY_PASSES):
    """Re-ask adjacent pairs, up to max_passes bubble passes.

    Does not skip via the graph. Off unless noisy_sort(..., verify=True).
    """
    a = list(items)
    n_swaps = 0
    passes_used = 0
    for _ in range(max_passes):
        passes_used += 1
        swapped = False
        for i in range(len(a) - 1):
            x, y = a[i], a[i + 1]
            sign, _lt, _gt = voter.vote(x, y)
            if graph is not None:
                if sign < 0:
                    graph.add_result(x, y)
                elif sign > 0:
                    graph.add_result(y, x)
            if sign > 0:
                a[i], a[i + 1] = y, x
                swapped = True
                n_swaps += 1
        if not swapped:
            break
    return a, {"swaps": n_swaps, "passes_used": passes_used}


@dataclass(frozen=True)
class SortStats:
    """Stats from one noisy_sort call.

    calls: raw invocations of the user comparator.
    inferred: pairs answered from the preference graph, no comparator call.
    reasks: raw comparator calls after the first ask in each vote or escalation.
    votes: logical decisions on unknown pairs (plus verify adjacents).
    early_stops: votes that stopped before k_max asks.
    rejected: cycle-creating edges refused by the graph.
    escalations: unknown pairs whose first two asks disagreed
        (mode="escalate" only; 0 in majority mode).
    verify_swaps, verify_passes: 0 unless a verify pass ran.
    """

    calls: int
    inferred: int
    reasks: int
    votes: int
    early_stops: int
    rejected: int
    escalations: int
    k_max: int
    mode: str
    verify: bool
    verify_swaps: int
    verify_passes: int

    def as_dict(self):
        return asdict(self)


def noisy_sort(
    items,
    compare,
    k_max=K_MAX,
    verify=False,
    verify_passes=VERIFY_PASSES,
    mode="majority",
    skip_verify_if_clean=False,
    verify_k_max=None,
):
    """Sort *items* with a possibly noisy pairwise comparator.

    compare(a, b) must return a negative int if a should precede b, a
    positive int if b should precede a, and 0 if they tie.

    mode="majority": adaptive majority of at most k_max asks on every
    unknown pair (the v3 method). mode="escalate": two asks, then a
    majority of at most k_max only if those two asks disagree.

    verify (default False) re-asks adjacent pairs for at most
    verify_passes bubble passes, using verify_k_max (defaults to
    k_max) as the majority budget. If skip_verify_if_clean is True
    and no escalation (escalate mode) or no rejection (majority mode)
    occurred, the verify pass is skipped, so a consistent run does not
    pay the adjacent-re-ask cost.

    Returns (order, stats) where stats is a SortStats.
    """
    if k_max < 1:
        raise ValueError("k_max must be >= 1")
    if mode not in MODES:
        raise ValueError("mode must be 'majority' or 'escalate'")
    if verify and verify_passes < 1:
        raise ValueError("verify_passes must be >= 1 when verify is True")
    if verify_k_max is None:
        verify_k = k_max
    else:
        if verify_k_max < 1:
            raise ValueError("verify_k_max must be >= 1")
        verify_k = verify_k_max

    graph = PreferenceGraph()
    if mode == "escalate":
        adapter = GraphEscalateCmp(graph, compare, k_max=k_max)
        order = merge_sort(items, adapter.cmp)
        calls = adapter.real_calls
        reasks = adapter.n_reasks
        votes = adapter.n_votes
        early_stops = adapter.n_early_stops
        # A voter used only if verify runs; budget is verify_k.
        voter = MajorityVoter(compare, k=verify_k)
    else:
        voter = MajorityVoter(compare, k=k_max)
        adapter = GraphMajorityCmp(graph, voter)
        order = merge_sort(items, adapter.cmp)
        calls = voter.real_calls
        reasks = voter.n_reasks
        votes = voter.n_votes
        early_stops = voter.n_early_stops
        if verify and verify_k != k_max:
            voter = MajorityVoter(compare, k=verify_k)

    verify_swaps = 0
    passes_used = 0
    ran_verify = False
    clean = (
        adapter.n_escalations == 0 if mode == "escalate" else adapter.rejected == 0
    )
    if verify and not (skip_verify_if_clean and clean):
        ran_verify = True
        # Fold verify-voter calls into the totals already taken from the
        # sort pass. This is also correct when verify uses a fresh voter
        # (verify_k_max != k_max in majority mode): calls_before is 0.
        calls_before = voter.real_calls
        reasks_before = voter.n_reasks
        votes_before = voter.n_votes
        early_before = voter.n_early_stops
        order, vstat = verify_adjacent(
            order, voter, graph=graph, max_passes=verify_passes
        )
        verify_swaps = vstat["swaps"]
        passes_used = vstat["passes_used"]
        calls += voter.real_calls - calls_before
        reasks += voter.n_reasks - reasks_before
        votes += voter.n_votes - votes_before
        early_stops += voter.n_early_stops - early_before

    stats = SortStats(
        calls=calls,
        inferred=adapter.inferred,
        reasks=reasks,
        votes=votes,
        early_stops=early_stops,
        rejected=adapter.rejected,
        escalations=adapter.n_escalations,
        k_max=k_max,
        mode=mode,
        verify=ran_verify,
        verify_swaps=verify_swaps,
        verify_passes=passes_used,
    )
    return order, stats
