"""Acyclic preference graph: directed edge a -> b means a < b.

Stores only direct edges. Reachability (transitive closure) is answered
by BFS. This is a small prototype, not the paper's linear-memory
topological reachability index.

add_result(a, b) records a < b and refuses any edge that would create
a cycle. query(a, b) returns 'lt', 'gt', 'eq', or 'unknown'.
"""

from __future__ import annotations

from collections import defaultdict, deque


class CycleRejected(Exception):
    """Raised when add_result(..., raise_on_cycle=True) would create a cycle."""


class PreferenceGraph:
    def __init__(self):
        self._succ = defaultdict(set)  # direct successors: a -> {b, ...} means a < b
        self._pred = defaultdict(set)
        self.log = []  # list of event dicts, append-only
        self.n_added = 0
        self.n_already = 0
        self.n_rejected = 0

    def nodes(self):
        return set(self._succ) | set(self._pred)

    def direct_edges(self):
        """Return the set of direct (a, b) pairs meaning a < b."""
        return {(a, b) for a, succs in self._succ.items() for b in succs}

    def _reaches(self, src, dst) -> bool:
        if src == dst:
            return False
        seen = set()
        q = deque([src])
        seen.add(src)
        while q:
            u = q.popleft()
            for v in self._succ.get(u, ()):
                if v == dst:
                    return True
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        return False

    def implies(self, a, b) -> bool:
        """True iff a < b is already known, directly or by transitivity."""
        return self._reaches(a, b)

    def would_cycle(self, a, b) -> bool:
        """True iff adding a < b would create a cycle (including a == b)."""
        if a == b:
            return True
        return self._reaches(b, a)

    def query(self, a, b) -> str:
        """Return 'lt' (a<b known), 'gt' (b<a known), 'eq', or 'unknown'."""
        if a == b:
            return "eq"
        if self.implies(a, b):
            return "lt"
        if self.implies(b, a):
            return "gt"
        return "unknown"

    def add_result(self, a, b, raise_on_cycle=False) -> str:
        """Record a < b.

        Returns 'added', 'already', or 'rejected'.
        A cycle-creating edge is refused, logged, and not inserted.
        If raise_on_cycle is True, a rejected new edge raises CycleRejected
        (an already-known edge still returns 'already').
        """
        if a == b or self.would_cycle(a, b):
            event = {
                "event": "rejected_cycle",
                "a": a,
                "b": b,
                "reason": "self-loop" if a == b else "b already reaches a",
            }
            self.log.append(event)
            self.n_rejected += 1
            if raise_on_cycle:
                raise CycleRejected(event)
            return "rejected"
        if self.implies(a, b):
            self.log.append({"event": "already", "a": a, "b": b})
            self.n_already += 1
            return "already"
        self._succ[a].add(b)
        self._pred[b].add(a)
        self.log.append({"event": "added", "a": a, "b": b})
        self.n_added += 1
        return "added"

    def successors(self, a):
        """Direct successors of a (items b with a direct edge a < b)."""
        return set(self._succ.get(a, ()))

    def remove_direct(self, a, b) -> bool:
        """Remove a direct edge a < b if present. Return True if it was there.

        Reachability is recomputed from remaining direct edges on the next query.
        """
        succs = self._succ.get(a)
        if not succs or b not in succs:
            return False
        succs.discard(b)
        if a in self._pred.get(b, set()):
            self._pred[b].discard(a)
        self.log.append({"event": "removed", "a": a, "b": b})
        return True

    def is_acyclic(self) -> bool:
        """True if no node can reach itself (should always hold)."""
        for start in self.nodes():
            seen = set()
            stack = list(self._succ.get(start, ()))
            while stack:
                u = stack.pop()
                if u == start:
                    return False
                if u in seen:
                    continue
                seen.add(u)
                stack.extend(self._succ.get(u, ()))
        return True

    def topological_order(self, items):
        """Kahn topo order of *items*. Ties broken by original index.

        Incomparable items stay in a total order by that tie-break. The
        result is consistent with every accepted edge, but may not match
        the hidden true order when edges were rejected.
        """
        items = list(items)
        index = {x: i for i, x in enumerate(items)}
        item_set = set(items)
        indeg = {x: 0 for x in items}
        succ = {x: [] for x in items}
        for a, b in self.direct_edges():
            if a in item_set and b in item_set:
                succ[a].append(b)
                indeg[b] += 1
        # ready: zero-indegree, original-index order
        ready = sorted((x for x in items if indeg[x] == 0), key=lambda x: index[x])
        out = []
        while ready:
            u = ready.pop(0)
            out.append(u)
            for v in sorted(succ[u], key=lambda x: index[x]):
                indeg[v] -= 1
                if indeg[v] == 0:
                    # insert v keeping original-index order
                    lo, hi = 0, len(ready)
                    iv = index[v]
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if index[ready[mid]] < iv:
                            lo = mid + 1
                        else:
                            hi = mid
                    ready.insert(lo, v)
        if len(out) != len(items):
            # Should not happen if the graph is acyclic. Append leftovers
            # by original index so the caller still gets a permutation.
            leftover = [x for x in items if x not in set(out)]
            out.extend(leftover)
        return out
