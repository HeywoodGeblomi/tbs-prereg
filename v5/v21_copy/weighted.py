"""Confidence-weighted preference graph, path re-ask, and min-weight repair.

Also: adjacent verification, and a listwise wrapper that re-asks
conflicting pairs instead of keeping partial edges from a dirty batch.

A directed edge a -> b still means a < b. Each unordered pair stores
vote counts in both directions. The graph of accepted direct edges is
kept acyclic.
"""

from __future__ import annotations

from collections import deque

from preference_graph import PreferenceGraph
from v2_settings import VERIFY_PASSES, max_repair_rounds
from vote import MajorityVoter


class WeightedPreferenceGraph:
    def __init__(self):
        self.g = PreferenceGraph()
        self.votes = {}  # (a, b) -> number of raw asks that said a < b
        self.n_repairs = 0
        self.n_reversals = 0
        self.n_removals = 0
        self.n_path_reasks = 0
        self.n_audit_pairs = 0

    def is_acyclic(self):
        return self.g.is_acyclic()

    def query(self, a, b):
        return self.g.query(a, b)

    def implies(self, a, b):
        return self.g.implies(a, b)

    def margin(self, a, b):
        """votes(a<b) - votes(b<a)."""
        return self.votes.get((a, b), 0) - self.votes.get((b, a), 0)

    def add_votes(self, a, b, lt, gt):
        """Add lt votes for a < b and gt votes for b < a. No repair yet."""
        if lt:
            self.votes[(a, b)] = self.votes.get((a, b), 0) + lt
        if gt:
            self.votes[(b, a)] = self.votes.get((b, a), 0) + gt

    def _path(self, src, dst):
        if src == dst:
            return None
        parent = {src: None}
        q = deque([src])
        while q:
            u = q.popleft()
            for v in self.g.successors(u):
                if v not in parent:
                    parent[v] = u
                    if v == dst:
                        path = [dst]
                        while path[-1] != src:
                            path.append(parent[path[-1]])
                        path.reverse()
                        return path
                    q.append(v)
        return None

    def _remove_direct(self, a, b):
        if self.g.remove_direct(a, b):
            self.n_removals += 1
            return True
        return False

    def _apply_pair_to_graph(self, a, b):
        """Make the accepted graph match the current vote margin of (a, b).

        If the winning direction would cycle, leave that to _break_one_cycle.
        """
        m = self.margin(a, b)
        if m == 0:
            self._remove_direct(a, b)
            self._remove_direct(b, a)
            return
        if m > 0:
            win, lose = a, b
        else:
            win, lose = b, a
        # drop the opposite direct edge if present
        if self.g.remove_direct(lose, win):
            self.n_reversals += 1
        q = self.g.query(win, lose)
        if q == "lt":
            return
        if q == "eq":
            return
        if not self.g.would_cycle(win, lose):
            self.g.add_result(win, lose)

    def _cycle_edges(self, path_nodes, new_u, new_v):
        """Direct edges on path_nodes (v .. u) plus the proposed new_u < new_v."""
        edges = list(zip(path_nodes, path_nodes[1:]))
        edges.append((new_u, new_v))
        return edges

    def _weakest_edge(self, edges):
        """Smallest winning margin; ties by fewer total votes, then item ids."""
        best = None
        best_key = None
        for x, y in edges:
            m = self.margin(x, y)
            # If this is an accepted or proposed x<y edge, its supporting
            # margin is votes(x<y)-votes(y<x). A negative margin means
            # the edge is already unsupported.
            total = self.votes.get((x, y), 0) + self.votes.get((y, x), 0)
            key = (m, total, str(x), str(y))
            if best_key is None or key < best_key:
                best_key = key
                best = (x, y)
        return best

    def _break_one_cycle(self, u, v):
        """u < v is desired but v reaches u. Drop or reverse the weakest edge."""
        path = self._path(v, u)
        if not path:
            return False
        edges = self._cycle_edges(path, u, v)
        weak = self._weakest_edge(edges)
        if weak is None:
            return False
        x, y = weak
        m = self.margin(x, y)
        if (x, y) == (u, v) or (x, y) == (v, u):
            # New edge is weakest: do not add it. If it was added, drop it.
            self._remove_direct(u, v)
            self._remove_direct(v, u)
            return True
        if m < 0:
            # Re-ask flipped this path edge. Reverse it.
            self._remove_direct(x, y)
            if not self.g.would_cycle(y, x):
                self.g.add_result(y, x)
                self.n_reversals += 1
            return True
        if m == 0:
            self._remove_direct(x, y)
            self._remove_direct(y, x)
            return True
        # m > 0 but this is still the weakest edge on the cycle: remove it.
        self._remove_direct(x, y)
        return True

    def _reask_path(self, path, new_u, new_v, voter: MajorityVoter):
        pairs = list(zip(path, path[1:])) + [(new_u, new_v)]
        for x, y in pairs:
            _sign, lt, gt = voter.vote(x, y)
            self.add_votes(x, y, lt, gt)
            self.n_path_reasks += 1
            self._apply_pair_to_graph(x, y)

    def record_majority(self, a, b, lt, gt, voter=None):
        """Add votes for pair (a, b). Repair if the winner disagrees with the graph.

        lt is votes for a < b, gt for b < a, from one vote() call (or a
        test plant). Returns a short status string.
        """
        if a == b:
            return "eq"
        self.add_votes(a, b, lt, gt)
        m = self.margin(a, b)
        if m == 0:
            self._remove_direct(a, b)
            self._remove_direct(b, a)
            return "tied"
        u, v = (a, b) if m > 0 else (b, a)
        q = self.g.query(u, v)
        if q == "lt":
            return "agreed"
        # Disagrees with transitivity, or the pair is still unknown.
        if q == "gt" or self.g.would_cycle(u, v):
            return self._repair(u, v, voter)
        st = self.g.add_result(u, v)
        return st

    def _repair(self, u, v, voter):
        """u < v is the vote winner but would cycle. Re-ask the path and repair."""
        self.n_repairs += 1
        n = max(1, len(self.g.nodes()) + 2)
        cap = max_repair_rounds(n)
        reasked = set()
        for _ in range(cap):
            if self.g.query(u, v) == "lt":
                return "repaired"
            if not self.g.would_cycle(u, v) and self.g.query(u, v) == "unknown":
                if self.margin(u, v) > 0:
                    self.g.add_result(u, v)
                    return "repaired"
                return "repaired"
            path = self._path(v, u)
            if not path:
                return "repaired"
            key = tuple(path)
            if voter is not None and key not in reasked:
                self._reask_path(path, u, v, voter)
                reasked.add(key)
                # Recheck the desired direction after fresh votes.
                if self.margin(u, v) <= 0:
                    # New votes no longer support u < v.
                    self._remove_direct(u, v)
                    if self.margin(v, u) > 0 and not self.g.would_cycle(v, u):
                        self.g.add_result(v, u)
                    return "repaired"
            if not self._break_one_cycle(u, v):
                break
        # Final attempt to add u < v if the graph now allows it.
        if self.margin(u, v) > 0 and not self.g.would_cycle(u, v):
            if self.g.query(u, v) != "lt":
                self.g.add_result(u, v)
        if not self.g.is_acyclic():
            raise RuntimeError("repair left a cycle")
        return "repaired"

    def audit_length2(self, voter: MajorityVoter):
        """Confirmation-ask every length-2 direct path u -> v -> w once."""
        edges = list(self.g.direct_edges())
        # Build successors snapshot so we don't skip or repeat as we repair.
        succ = {}
        for a, b in edges:
            succ.setdefault(a, set()).add(b)
        seen = set()
        for v, ws in list(succ.items()):
            us = [u for u, nxt in succ.items() if v in nxt]
            for u in us:
                for w in list(ws):
                    if u == w:
                        continue
                    pair = (u, w) if str(u) < str(w) else (w, u)
                    if pair in seen:
                        continue
                    seen.add(pair)
                    self.n_audit_pairs += 1
                    sign, lt, gt = voter.vote(u, w)
                    self.record_majority(u, w, lt, gt, voter=voter)


class WeightedComparator:
    """Majority-ask unknown pairs and record them on a weighted graph.

    Implied pairs requested by the sorter are skipped here. A later
    length-2 audit confirmation-asks transitive pairs so a disagreement
    can trigger repair. This is pre-registered: the sorter itself rarely
    presents an implied pair.
    """

    def __init__(self, graph: WeightedPreferenceGraph, voter: MajorityVoter, name=""):
        self.graph = graph
        self.voter = voter
        self.name = name
        self.inferred = 0
        self.n_recorded = 0

    @property
    def real_calls(self):
        return self.voter.real_calls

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
        sign, lt, gt = self.voter.vote(a, b)
        self.graph.record_majority(a, b, lt, gt, voter=self.voter)
        self.n_recorded += 1
        if sign == 0:
            # Tied vote, no direction. Keep a deterministic order so the
            # sorter can finish: smaller item id first is not assumed;
            # return 0 and let the sort treat them as equal.
            return 0
        return sign


class MajorityGraphComparator:
    """v1_1-style graph-first skip, but each raw decision is an adaptive majority vote.

    No repair. A first (majority) wrong edge is kept.
    """

    def __init__(self, graph: PreferenceGraph, voter: MajorityVoter, name=""):
        self.graph = graph
        self.voter = voter
        self.name = name
        self.inferred = 0
        self.rejected = 0

    @property
    def real_calls(self):
        return self.voter.real_calls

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
        sign, lt, gt = self.voter.vote(a, b)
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


def verify_adjacent(items, voter: MajorityVoter, weighted=None, plain_graph=None, max_passes=VERIFY_PASSES):
    """Re-ask adjacent pairs, up to max_passes bubble passes.

    Does not skip via the graph. A swap is a local repair of a found
    inversion. Votes are recorded when a weighted graph is supplied.
    """
    a = list(items)
    n_swaps = 0
    passes_used = 0
    for _ in range(max_passes):
        passes_used += 1
        swapped = False
        for i in range(len(a) - 1):
            x, y = a[i], a[i + 1]
            sign, lt, gt = voter.vote(x, y)
            if weighted is not None:
                weighted.record_majority(x, y, lt, gt, voter=voter)
            elif plain_graph is not None:
                if sign < 0:
                    plain_graph.add_result(x, y)
                elif sign > 0:
                    plain_graph.add_result(y, x)
            if sign > 0:
                a[i], a[i + 1] = y, x
                swapped = True
                n_swaps += 1
        if not swapped:
            break
    return a, {"swaps": n_swaps, "passes_used": passes_used}


class ReaskListwise:
    """Listwise sorter that does not keep partial edges from a dirty batch.

    If any pair in the returned permutation contradicts the graph, no
    new edge from that permutation is inserted. Only the contradictory
    pairs are re-asked, pairwise, with the majority voter. Those re-asks
    are recorded on the (weighted or plain) graph.

    If the permutation has no contradictions, every pair is recorded as
    in v1_1.
    """

    def __init__(self, graph, raw_listwise, voter: MajorityVoter, weighted=None, name=""):
        self.graph = graph  # PreferenceGraph (plain or weighted.g)
        self.weighted = weighted  # WeightedPreferenceGraph or None
        self.raw_listwise = raw_listwise
        self.voter = voter
        self.name = name
        self.real_listwise_calls = 0
        self.skipped_batches = 0
        self.conflict_batches = 0
        self.pairwise_reasks = 0
        self.head_asks = 0
        self.added_pairs = 0
        self.already_pairs = 0
        self.rejected = 0
        self.unresolved_fallbacks = 0

    @property
    def real_calls(self):
        """Listwise calls only (pairwise re-asks are counted on the voter)."""
        return self.real_listwise_calls

    def _query(self, a, b):
        if self.weighted is not None:
            return self.weighted.query(a, b)
        return self.graph.query(a, b)

    def _fully_resolved(self, items) -> bool:
        for i, a in enumerate(items):
            for b in items[i + 1 :]:
                if self._query(a, b) == "unknown":
                    return False
        return True

    def order_from_graph(self, items):
        from functools import cmp_to_key

        def c(a, b):
            q = self._query(a, b)
            if q == "lt":
                return -1
            if q == "gt":
                return 1
            return 0

        return sorted(items, key=cmp_to_key(c))

    def ask_pair(self, a, b):
        """Ask one pair through the majority voter and record it.

        Used when a merge head is still unknown after a dirty batch,
        which only records re-asked conflicting pairs. Returns 'lt',
        'gt', 'eq', or 'unknown'.
        """
        q = self._query(a, b)
        if q != "unknown":
            return q
        self.head_asks += 1
        sign, lt, gt = self.voter.vote(a, b)
        if self.weighted is not None:
            self.weighted.record_majority(a, b, lt, gt, voter=self.voter)
        else:
            if sign < 0:
                st = self.graph.add_result(a, b)
                if st == "rejected":
                    self.rejected += 1
            elif sign > 0:
                st = self.graph.add_result(b, a)
                if st == "rejected":
                    self.rejected += 1
        return self._query(a, b)

    def _record_clean(self, perm):
        for i in range(len(perm)):
            for j in range(i + 1, len(perm)):
                a, b = perm[i], perm[j]
                if self.weighted is not None:
                    # A clean batch is recorded as one synthetic vote in
                    # the listed direction, then accepted like v1_1.
                    st = self.weighted.record_majority(a, b, 1, 0, voter=self.voter)
                    if st in ("added",):
                        self.added_pairs += 1
                    elif st in ("already", "agreed"):
                        self.already_pairs += 1
                    elif st == "repaired":
                        self.added_pairs += 1
                else:
                    st = self.graph.add_result(a, b)
                    if st == "added":
                        self.added_pairs += 1
                    elif st == "already":
                        self.already_pairs += 1
                    elif st == "rejected":
                        # A clean check should have caught this. Count it.
                        self.rejected += 1

    def _conflicts(self, perm):
        out = []
        for i in range(len(perm)):
            for j in range(i + 1, len(perm)):
                a, b = perm[i], perm[j]  # perm claims a < b
                if self._query(a, b) == "gt":
                    out.append((a, b))
        return out

    def sort_batch(self, items):
        items = list(items)
        if len(items) <= 1:
            return items
        if self._fully_resolved(items):
            self.skipped_batches += 1
            return self.order_from_graph(items)
        self.real_listwise_calls += 1
        perm = list(self.raw_listwise(items))
        if _multiset(perm) != _multiset(items):
            raise ValueError("listwise result is not a permutation of the batch")
        conflicts = self._conflicts(perm)
        if conflicts:
            self.conflict_batches += 1
            for a, b in conflicts:
                # Re-ask only the conflicting pair. Do not insert other
                # edges from this dirty permutation.
                self.pairwise_reasks += 1
                sign, lt, gt = self.voter.vote(a, b)
                if self.weighted is not None:
                    self.weighted.record_majority(a, b, lt, gt, voter=self.voter)
                else:
                    if sign < 0:
                        st = self.graph.add_result(a, b)
                    elif sign > 0:
                        st = self.graph.add_result(b, a)
                    else:
                        continue
                    if st == "rejected":
                        self.rejected += 1
            return self.order_from_graph(items)
        self._record_clean(perm)
        return perm


def _multiset(seq):
    counts = {}
    for x in seq:
        counts[x] = counts.get(x, 0) + 1
    return counts
