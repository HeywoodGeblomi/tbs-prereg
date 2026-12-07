"""v5 noise-adaptive audit sort (finished audit: repair / revocation).

Public API: adaptive_audit_sort(items, compare, **params) -> (order, stats)

Spec: PREREG_v5_DRAFT_r3.md, "Finished noise-adaptive audit".
Mock comparator only. No model client, no network code.

Phases
1. Merge sort (same merge as v3/v4) with a graph-first comparator.
   Clean mode (no disagreement seen yet): one ask per unknown pair,
   except the first `probe` decisions and every `spot_every`-th
   decision, which get a second ask. Noisy mode: the vote rule
   (`rule`: "escalate" = two asks, majority to k_max only on
   disagreement; "majority" = adaptive majority of k_max).
2. On the first disagreement (trigger 1) the run switches to noisy
   mode for good and retro-audits every edge still accepted on a
   single ask: one more ask; on disagreement a majority up to k_max;
   a flipped majority reverses the edge (trigger 3).
3. If the run is not clean, an adjacent audit (trigger 4 suffix):
   every adjacent pair of the current order that has not been checked
   in that adjacency is asked once. A contradiction (trigger 3) re-asks
   every direct edge on the shortest graph path with a fresh majority
   (<= k_max); flipped edges are reversed; if the cycle remains, the
   weakest edge on the cycle is revoked (trigger 2). Changes are
   followed by a re-sort (merge sort, graph-first, unknown pairs asked
   with the vote rule). At most n rounds.
4. Acyclicity is a hard RuntimeError check, not an assert.

Weakest-edge key (locked): smallest margin (support - against), then
fewest asks, then most recently inserted.
"""

from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass

RULES = ("escalate", "majority")


def merge_sort(items, cmp_fn):
    """Same top-down merge sort as v3/v4 sort.merge_sort."""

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


def binary_insertion_sort(items, cmp_fn):
    """Insert items left to right; binary search over the sorted prefix.

    Search interval [lo, hi); compare against mid = (lo + hi) // 2;
    cmp(x, mid_item) < 0 goes left, otherwise right (stable).
    """
    out = []
    for x in items:
        lo, hi = 0, len(out)
        while lo < hi:
            mid = (lo + hi) // 2
            if cmp_fn(x, out[mid]) < 0:
                hi = mid
            else:
                lo = mid + 1
        out.insert(lo, x)
    return out


class WGraph:
    """Direct edges u->v meaning u precedes v, with vote metadata."""

    def __init__(self):
        self.succ = {}
        self.pred = {}
        self.meta = {}
        self._idx = 0

    def _node(self, x):
        self.succ.setdefault(x, set())
        self.pred.setdefault(x, set())

    def reaches(self, a, b):
        if a == b:
            return True
        seen = {a}
        stack = [a]
        succ = self.succ
        while stack:
            u = stack.pop()
            for w in succ.get(u, ()):
                if w == b:
                    return True
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        return False

    def path(self, a, b):
        """Shortest directed path a->...->b as a node list, or None."""
        if a == b:
            return [a]
        prev = {a: None}
        dq = deque([a])
        while dq:
            u = dq.popleft()
            for w in sorted(self.succ.get(u, ())):
                if w in prev:
                    continue
                prev[w] = u
                if w == b:
                    out = [b]
                    while prev[out[-1]] is not None:
                        out.append(prev[out[-1]])
                    return out[::-1]
                dq.append(w)
        return None

    def query(self, a, b):
        if a == b:
            return "eq"
        if self.reaches(a, b):
            return "lt"
        if self.reaches(b, a):
            return "gt"
        return "unknown"

    def has(self, u, v):
        return (u, v) in self.meta

    def add(self, u, v, support, against, asks):
        if u == v or self.reaches(v, u):
            raise RuntimeError("add would create a cycle")
        self._node(u)
        self._node(v)
        self.succ[u].add(v)
        self.pred[v].add(u)
        self._idx += 1
        self.meta[(u, v)] = {
            "support": support,
            "against": against,
            "asks": asks,
            "idx": self._idx,
        }

    def remove(self, u, v):
        self.succ[u].discard(v)
        self.pred[v].discard(u)
        return self.meta.pop((u, v))

    def is_acyclic(self):
        indeg = {x: len(self.pred.get(x, ())) for x in self.succ}
        dq = deque([x for x, d in indeg.items() if d == 0])
        seen = 0
        while dq:
            u = dq.popleft()
            seen += 1
            for w in self.succ[u]:
                indeg[w] -= 1
                if indeg[w] == 0:
                    dq.append(w)
        return seen == len(indeg)


def weakest_key(meta):
    """Sort key: the min is the weakest edge (locked rule)."""
    return (meta["support"] - meta["against"], meta["asks"], -meta["idx"])


@dataclass(frozen=True)
class V5Stats:
    calls: int
    sort_calls: int
    retro_calls: int
    audit_calls: int
    repair_calls: int
    resort_calls: int
    decisions: int
    disagreements: int
    conflicts: int
    cycles: int
    revocations: int
    reversals: int
    repair_rounds: int
    leftover_conflicts: int
    false_alarms: int
    resorts: int
    clean: bool
    tie_votes: int

    def as_dict(self):
        return asdict(self)


class AdaptiveAuditSorter:
    def __init__(
        self,
        compare,
        k_max=5,
        rule="escalate",
        probe=8,
        spot_every=4,
        audit=True,
        resort_algo="merge",
        repair_mode="fresh",
        sort_k=None,
    ):
        if k_max < 1 or k_max % 2 == 0:
            raise ValueError("k_max must be odd and >= 1")
        if rule not in RULES:
            raise ValueError("rule must be 'escalate' or 'majority'")
        if probe < 0 or spot_every < 1:
            raise ValueError("probe >= 0 and spot_every >= 1")
        self.raw = compare
        self.k_max = k_max
        self.rule = rule
        self.probe = probe
        self.spot_every = spot_every
        self.audit = audit
        if resort_algo not in ("binsert", "merge"):
            raise ValueError("resort_algo must be 'binsert' or 'merge'")
        self.resort_algo = resort_algo
        if repair_mode not in ("fresh", "continue"):
            raise ValueError("repair_mode must be 'fresh' or 'continue'")
        self.repair_mode = repair_mode
        self.sort_k = k_max if sort_k is None else sort_k
        if self.sort_k < 1 or self.sort_k % 2 == 0 or self.sort_k > k_max:
            raise ValueError("sort_k must be odd, >= 1 and <= k_max")
        self.g = WGraph()
        self.mode = "clean"
        self.calls = 0
        self.phase_calls = {"sort": 0, "retro": 0, "audit": 0, "repair": 0, "resort": 0}
        self.phase = "sort"
        self.decisions = 0
        self.disagreements = 0
        self.conflicts = 0
        self.cycles = 0
        self.revocations = 0
        self.reversals = 0
        self.repair_rounds = 0
        self.leftover_conflicts = 0
        self.false_alarms = 0
        self.resorts = 0
        self.tie_votes = 0
        self.single_edges = []
        self.n = 0

    # ---- asking -------------------------------------------------------
    def ask(self, a, b):
        if a == b:
            return 0
        self.calls += 1
        self.phase_calls[self.phase] += 1
        return self.raw(a, b)

    def _majority_from(self, a, b, lt, gt, asked, k=None):
        """Continue an adaptive majority of k_max total asks.

        Early stop when the lead cannot be overturned by the remaining
        asks. Returns (sign, lt, gt, asked); sign 0 on a tie.
        """
        if k is None:
            k = self.k_max
        while asked < k:
            rem = k - asked
            if lt > gt + rem or gt > lt + rem:
                break
            r = self.ask(a, b)
            asked += 1
            if r < 0:
                lt += 1
            elif r > 0:
                gt += 1
            rem = k - asked
            if lt > gt + rem or gt > lt + rem:
                break
        if lt > gt:
            return -1, lt, gt, asked
        if gt > lt:
            return 1, lt, gt, asked
        return 0, lt, gt, asked

    def _continue_tally(self, a, b, lt, gt):
        """Continue a prior tally (lt for a<b, gt for b<a) to a k_max majority.

        Prior asks count toward the k_max budget. If the prior tally
        already used k_max or more asks, it is decided as it stands;
        a tie then gets one more ask at a time until it is broken or
        k_max further asks are used (then sign 0).
        """
        asked = lt + gt
        if asked < self.k_max:
            return self._majority_from(a, b, lt, gt, asked)
        extra = 0
        while lt == gt and extra < self.k_max:
            r = self.ask(a, b)
            extra += 1
            asked += 1
            if r < 0:
                lt += 1
            elif r > 0:
                gt += 1
        if lt > gt:
            return -1, lt, gt, asked
        if gt > lt:
            return 1, lt, gt, asked
        return 0, lt, gt, asked

    def vote(self, a, b, lt=0, gt=0, asked=0):
        """Noisy-mode vote with the locked rule and budget sort_k.

        Returns (sign, lt, gt, asked).
        """
        k = self.sort_k
        if self.rule == "majority":
            return self._majority_from(a, b, lt, gt, asked, k)
        # escalate: ensure two asks; accept two agreeing strict answers
        while asked < min(2, k):
            r = self.ask(a, b)
            asked += 1
            if r < 0:
                lt += 1
            elif r > 0:
                gt += 1
        if k == 1:
            return (-1 if lt > gt else 1 if gt > lt else 0), lt, gt, asked
        if (lt == 2 and gt == 0) or (gt == 2 and lt == 0):
            return (-1 if lt else 1), lt, gt, asked
        if lt > 0 and gt > 0:
            self.disagreements += 1  # trigger 1
        return self._majority_from(a, b, lt, gt, asked, k)

    # ---- graph edits --------------------------------------------------
    def _record(self, a, b, sign, lt, gt, asked):
        if sign < 0:
            self.g.add(a, b, lt, gt, asked)
            return -1
        if sign > 0:
            self.g.add(b, a, gt, lt, asked)
            return 1
        self.tie_votes += 1
        return 0

    def _switch_to_noisy(self):
        if self.mode == "noisy":
            return
        self.mode = "noisy"
        saved = self.phase
        self.phase = "retro"
        for (u, v) in list(self.single_edges):
            if not self.g.has(u, v):
                continue
            m = self.g.meta[(u, v)]
            if m["asks"] != 1:
                continue
            r = self.ask(u, v)
            if r < 0:
                m["support"] += 1
                m["asks"] += 1
                continue
            lt, gt = 1, 0
            if r > 0:
                gt += 1
                self.disagreements += 1  # trigger 1
            sign, lt, gt, asked = self._majority_from(u, v, lt, gt, 2)
            if sign > 0:
                # trigger 3: the majority contradicts an accepted edge
                self.g.remove(u, v)
                self.reversals += 1
                self._insert_with_repair(v, u, gt, lt, asked)
            else:
                m["support"], m["against"], m["asks"] = lt, gt, asked
        self.single_edges = []
        self.phase = saved

    def _insert_with_repair(self, u, v, support, against, asks):
        """Insert u->v; on a would-be cycle (trigger 2) repair the path.

        Returns True if the graph changed.
        """
        if not self.g.reaches(v, u):
            if self.g.reaches(u, v) and self.g.has(u, v):
                m = self.g.meta[(u, v)]
                m["support"] += support
                m["against"] += against
                m["asks"] += asks
                return False
            self.g.add(u, v, support, against, asks)
            return True
        self.cycles += 1
        saved = self.phase
        self.phase = "repair"
        changed = False
        new_meta = {"support": support, "against": against, "asks": asks, "idx": 10**12}
        reasked = set()
        rounds = 0
        while self.g.reaches(v, u):
            rounds += 1
            self.repair_rounds += 1
            if rounds > self.n:
                self.leftover_conflicts += 1
                self.phase = saved
                return changed  # new edge dropped, graph stays acyclic
            path = self.g.path(v, u)
            edges = list(zip(path, path[1:]))
            for (x, y) in edges:
                if (x, y) in reasked or not self.g.has(x, y):
                    continue
                reasked.add((x, y))
                m = self.g.meta[(x, y)]
                if self.repair_mode == "continue":
                    s0, a0 = m["support"], m["against"]
                    if (x, y) == (v, u):
                        # the conflicting evidence is about this same pair
                        a0 += support
                        s0 += against
                    sign, lt, gt, asked = self._continue_tally(x, y, s0, a0)
                else:
                    sign, lt, gt, asked = self._majority_from(x, y, 0, 0, 0)
                    lt += m["support"]
                    gt += m["against"]
                    asked += m["asks"]
                if sign > 0:
                    self.g.remove(x, y)
                    self.reversals += 1
                    changed = True
                    # reversed edge y->x keeps only if acyclic now
                    if not self.g.reaches(x, y):
                        self.g.add(y, x, gt, lt, asked)
                    else:
                        self.revocations += 1
                else:
                    m["support"], m["against"], m["asks"] = lt, gt, asked
            if not self.g.reaches(v, u):
                break
            path = self.g.path(v, u)
            cand = [(self.g.meta[(x, y)], (x, y)) for x, y in zip(path, path[1:])]
            cand.append((new_meta, None))
            weakest = min(cand, key=lambda t: weakest_key(t[0]))
            if weakest[1] is None:
                # the new evidence is the weakest edge: revoke it
                self.revocations += 1
                self.false_alarms += 1
                self.phase = saved
                return changed
            self.g.remove(*weakest[1])
            self.revocations += 1
            changed = True
        if not self.g.has(u, v):
            self.g.add(u, v, support, against, asks)
        self.phase = saved
        return True

    # ---- comparators --------------------------------------------------
    def cmp_sort(self, a, b):
        if a == b:
            return 0
        q = self.g.query(a, b)
        if q == "lt":
            return -1
        if q == "gt":
            return 1
        self.decisions += 1
        if self.mode == "noisy":
            sign, lt, gt, asked = self.vote(a, b)
            return self._record(a, b, sign, lt, gt, asked)
        double = self.decisions <= self.probe or self.decisions % self.spot_every == 0
        r1 = self.ask(a, b)
        lt = 1 if r1 < 0 else 0
        gt = 1 if r1 > 0 else 0
        if not double:
            if r1 == 0:
                self.tie_votes += 1
                return 0
            out = self._record(a, b, -1 if r1 < 0 else 1, lt, gt, 1)
            self.single_edges.append((a, b) if r1 < 0 else (b, a))
            return out
        r2 = self.ask(a, b)
        if r2 < 0:
            lt += 1
        elif r2 > 0:
            gt += 1
        if (lt == 2 or gt == 2):
            return self._record(a, b, -1 if lt else 1, lt, gt, 2)
        if lt and gt:
            self.disagreements += 1  # trigger 1
            self._switch_to_noisy()
            self.phase = "sort"
        sign, lt, gt, asked = self._majority_from(a, b, lt, gt, 2, self.sort_k)
        return self._record(a, b, sign, lt, gt, asked)

    def cmp_resort(self, a, b):
        if a == b:
            return 0
        q = self.g.query(a, b)
        if q == "lt":
            return -1
        if q == "gt":
            return 1
        sign, lt, gt, asked = self.vote(a, b)
        return self._record(a, b, sign, lt, gt, asked)

    def _resort(self, order):
        saved = self.phase
        self.phase = "resort"
        self.resorts += 1
        if self.resort_algo == "merge":
            out = merge_sort(order, self.cmp_resort)
        else:
            out = binary_insertion_sort(order, self.cmp_resort)
        self.phase = saved
        return out

    # ---- driver -------------------------------------------------------
    def run(self, items):
        items = list(items)
        self.n = len(items)
        for x in items:
            self.g._node(x)
        self.phase = "sort"
        order = merge_sort(items, self.cmp_sort)
        if self.mode == "noisy" and self.audit:
            if self.reversals:
                order = self._resort(order)
            self.phase = "audit"
            checked = set()
            for _ in range(max(1, self.n)):
                changed = False
                fresh = 0
                for i in range(len(order) - 1):
                    x, y = order[i], order[i + 1]
                    if (x, y) in checked:
                        continue
                    checked.add((x, y))
                    fresh += 1
                    q = self.g.query(x, y)
                    if q != "lt":
                        changed = True
                        continue
                    r = self.ask(x, y)
                    if r < 0:
                        if self.g.has(x, y):
                            m = self.g.meta[(x, y)]
                            m["support"] += 1
                            m["asks"] += 1
                        continue
                    if r == 0:
                        continue
                    self.conflicts += 1  # trigger 3
                    if self._insert_with_repair(y, x, 1, 0, 1):
                        changed = True
                    self.phase = "audit"
                if changed:
                    order = self._resort(order)
                    self.phase = "audit"
                if not changed or fresh == 0:
                    break
        if not self.g.is_acyclic():
            raise RuntimeError("graph has a cycle after repair")
        stats = V5Stats(
            calls=self.calls,
            sort_calls=self.phase_calls["sort"],
            retro_calls=self.phase_calls["retro"],
            audit_calls=self.phase_calls["audit"],
            repair_calls=self.phase_calls["repair"],
            resort_calls=self.phase_calls["resort"],
            decisions=self.decisions,
            disagreements=self.disagreements,
            conflicts=self.conflicts,
            cycles=self.cycles,
            revocations=self.revocations,
            reversals=self.reversals,
            repair_rounds=self.repair_rounds,
            leftover_conflicts=self.leftover_conflicts,
            false_alarms=self.false_alarms,
            resorts=self.resorts,
            clean=(self.mode == "clean"),
            tie_votes=self.tie_votes,
        )
        return order, stats


def adaptive_audit_sort(items, compare, **params):
    return AdaptiveAuditSorter(compare, **params).run(items)
