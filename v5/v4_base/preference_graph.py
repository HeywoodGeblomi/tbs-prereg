"""Acyclic preference graph: directed edge a -> b means a < b.

Stores only direct edges. Reachability is answered by BFS. This is a
small prototype, not the paper's linear-memory reachability index.

add_result(a, b) records a < b and refuses any edge that would create
a cycle. query(a, b) returns 'lt', 'gt', 'eq', or 'unknown'.
"""

from __future__ import annotations

from collections import defaultdict, deque


class CycleRejected(Exception):
    """Raised when add_result(..., raise_on_cycle=True) would create a cycle."""


class PreferenceGraph:
    def __init__(self):
        self._succ = defaultdict(set)
        self._pred = defaultdict(set)
        self.log = []
        self.n_added = 0
        self.n_already = 0
        self.n_rejected = 0

    def nodes(self):
        return set(self._succ) | set(self._pred)

    def direct_edges(self):
        return {(a, b) for a, succs in self._succ.items() for b in succs}

    def _reaches(self, src, dst) -> bool:
        if src == dst:
            return False
        seen = {src}
        q = deque([src])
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
        """Record a < b. Returns 'added', 'already', or 'rejected'."""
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
