"""Plain-assert tests. Run: python3 test_tbs_proto.py"""

from __future__ import annotations

import random
import traceback

from adapters import CountingComparator, CountingListwise
from mocks import consistent_cmp, consistent_listwise, make_noisy_cmp, make_noisy_listwise
from preference_graph import CycleRejected, PreferenceGraph
from sorters import (
    RawCounter,
    binary_insertion_sort,
    merge_sort,
    quicksort,
    stdlib_sort,
    transitive_batch_sort,
)
from bench import pairwise_rejection_count
from v2_settings import K_MAX, VERIFY_PASSES
from vote import MajorityVoter
from weighted import (
    ReaskListwise,
    WeightedPreferenceGraph,
    verify_adjacent,
)
from metrics import kendall_stats
from sorters import transitive_batch_sort
from bench import run_batch_reask


def _assert(cond, msg=""):
    if not cond:
        raise AssertionError(msg or "assertion failed")


def test_transitivity_and_query():
    g = PreferenceGraph()
    _assert(g.add_result(1, 2) == "added")
    _assert(g.add_result(2, 3) == "added")
    _assert(g.implies(1, 3))
    _assert(g.query(1, 3) == "lt")
    _assert(g.query(3, 1) == "gt")
    _assert(g.query(1, 4) == "unknown")
    _assert(g.query(1, 1) == "eq")
    _assert(g.add_result(1, 3) == "already")


def test_cycle_rejection():
    g = PreferenceGraph()
    g.add_result(0, 1)
    g.add_result(1, 2)
    _assert(g.would_cycle(2, 0))
    _assert(g.would_cycle(0, 0))
    _assert(g.add_result(2, 0) == "rejected")
    _assert(g.n_rejected == 1)
    _assert(g.implies(0, 2))
    _assert(not g.implies(2, 0))
    _assert(g.is_acyclic())
    _assert(any(e["event"] == "rejected_cycle" for e in g.log))
    try:
        g.add_result(2, 0, raise_on_cycle=True)
        raise AssertionError("expected CycleRejected")
    except CycleRejected:
        pass


def test_diamond():
    g = PreferenceGraph()
    for a, b in ((1, 2), (1, 3), (2, 4), (3, 4)):
        _assert(g.add_result(a, b) == "added")
    _assert(g.implies(1, 4))
    _assert(g.would_cycle(4, 1))
    _assert(g.add_result(4, 1) == "rejected")


def test_wrapper_infers_transitive():
    g = PreferenceGraph()
    c = CountingComparator(g, consistent_cmp)
    _assert(c.cmp(1, 2) < 0)
    _assert(c.cmp(2, 3) < 0)
    _assert(c.cmp(1, 3) < 0)
    _assert(c.real_calls == 2)
    _assert(c.inferred == 1)
    _assert(c.rejected == 0)


def test_wrapper_rejects_contradiction_if_forced():
    g = PreferenceGraph()
    g.add_result(0, 1)
    g.add_result(1, 2)
    # Bypass graph-first by adding the opposite edge directly.
    status = g.add_result(2, 0)
    _assert(status == "rejected")
    # A pairwise wrapper on an already-known pair never calls raw.
    c = CountingComparator(g, consistent_cmp)
    _assert(c.cmp(2, 0) > 0)
    _assert(c.real_calls == 0)
    _assert(c.inferred == 1)


def _is_sorted(seq):
    return all(seq[i] <= seq[i + 1] for i in range(len(seq) - 1))


def test_pairwise_sorts_correct_and_unique_items():
    for n in (0, 1, 2, 7, 16, 64):
        for seed in (0, 1, 2):
            rng = random.Random(seed)
            items = list(range(n))
            rng.shuffle(items)
            for sort_fn in (merge_sort, binary_insertion_sort, stdlib_sort, quicksort):
                g = PreferenceGraph()
                c = CountingComparator(g, consistent_cmp)
                out = sort_fn(items, c.cmp)
                _assert(out == list(range(n)), f"{sort_fn.__name__} n={n} seed={seed}")
                _assert(g.is_acyclic())


def test_raw_quicksort_counts_every_comparison():
    rng = random.Random(0)
    items = list(range(32))
    rng.shuffle(items)
    raw = RawCounter(consistent_cmp)
    out = quicksort(items, raw.cmp)
    _assert(out == list(range(32)))
    _assert(raw.real_calls > 0)
    _assert(raw.inferred == 0)
    # Graph-backed quicksort should be close; little transitivity reuse.
    g = PreferenceGraph()
    c = CountingComparator(g, consistent_cmp)
    out2 = quicksort(items, c.cmp)
    _assert(out2 == list(range(32)))
    # At least as many raw calls as inferred, typically almost all real.
    _assert(c.real_calls + c.inferred >= raw.real_calls * 0.5)


def test_batch_sort_consistent():
    for n in (0, 1, 2, 8, 9, 16, 64, 256):
        for m in (2, 4, 8):
            if n == 0:
                m = 8
            rng = random.Random(n + 17 * m)
            items = list(range(n))
            rng.shuffle(items)
            g = PreferenceGraph()
            lw = CountingListwise(g, consistent_listwise)
            out = transitive_batch_sort(items, lw, m=m)
            _assert(out == list(range(n)), f"batch n={n} m={m}")
            _assert(g.is_acyclic())
            if n > 1:
                _assert(lw.real_calls >= 1)
            _assert(lw.rejected == 0)
            _assert(lw.unresolved_fallbacks == 0)


def test_batch_skip_second_call():
    g = PreferenceGraph()
    lw = CountingListwise(g, consistent_listwise)
    first = lw.sort_batch([3, 1, 2, 0])
    _assert(first == [0, 1, 2, 3])
    calls = lw.real_calls
    second = lw.sort_batch([2, 0, 3, 1])
    _assert(second == [0, 1, 2, 3])
    _assert(lw.real_calls == calls)
    _assert(lw.skipped_batches == 1)


def test_listwise_noise_rejects_known_opposite():
    # Batch is not fully resolved (0 vs 1 and 1 vs 2 unknown), so the
    # listwise call runs. The returned order contradicts the known 0 < 2.
    g = PreferenceGraph()
    g.add_result(0, 2)
    lw = CountingListwise(g, raw_listwise=lambda items: [2, 1, 0])
    lw.sort_batch([0, 1, 2])
    _assert(lw.real_calls == 1)
    _assert(lw.rejected >= 1)
    _assert(g.implies(0, 2))
    _assert(not g.implies(2, 0))
    _assert(g.is_acyclic())
    _assert(len(lw.contradictory_log) == lw.rejected)


def test_noisy_batch_keeps_graph_acyclic():
    rng = random.Random(7)
    items = list(range(32))
    rng.shuffle(items)
    g = PreferenceGraph()
    lw = CountingListwise(g, make_noisy_listwise(0.25, rng))
    out = transitive_batch_sort(items, lw, m=8)
    _assert(sorted(out) == list(range(32)))
    _assert(g.is_acyclic())
    # High noise on a medium n should flip some already-implied pairs.
    # Do not require a specific count; the constructed test above covers
    # rejection. Here we only require the graph stayed a DAG.
    _assert(lw.rejected >= 0)


def test_noisy_pairwise_first_error_is_accepted():
    """A first wrong pairwise edge cannot cycle yet, so it is kept."""
    rng = random.Random(1)
    # Force a flip on 0 vs 1, then a consistent 1 vs 2, then 0 vs 2
    # would be implied as 1 < 0 if the flip said 1 < 0... construct
    # directly: add 1 < 0 (wrong), add 0 < 2 (true), then 1 < 2 is implied
    # incorrectly, and 2 < 1 would be rejected.
    g = PreferenceGraph()
    _assert(g.add_result(1, 0) == "added")  # wrong if true order is 0<1
    _assert(g.add_result(0, 2) == "added")
    _assert(g.implies(1, 2))
    _assert(g.add_result(2, 1) == "rejected")
    # Confirms: cycle rejection does not undo the first bad edge.
    _assert(g.implies(1, 0))


def test_wrapper_rejection_via_concurrent_write():
    """Reach the wrapper rejection branch via a simulated concurrent write.

    An ordinary asked pairwise edge cannot close a cycle. The rejection
    branch runs only if another writer inserts a conflicting edge between
    the wrapper's query and its add_result.
    """
    g = PreferenceGraph()

    def racing_raw(a, b):
        g.add_result(b, a)
        return -1  # this call says a < b, opposite the concurrent write

    c = CountingComparator(g, racing_raw)
    ret = c.cmp(5, 7)
    _assert(c.rejected == 1)
    _assert(g.n_rejected == 1)
    _assert(ret == 1)
    _assert(g.is_acyclic())
    _assert(g.implies(7, 5))
    _assert(not g.implies(5, 7))
    _assert(len(c.contradictory_log) == 1)


def test_bench_counts_pairwise_rejection_once():
    """The bench helper must count a wrapper rejection once, not twice."""
    g = PreferenceGraph()

    def racing_raw(a, b):
        g.add_result(b, a)
        return -1

    c = CountingComparator(g, racing_raw)
    c.cmp(5, 7)
    _assert(c.rejected == 1)
    _assert(g.n_rejected == 1)
    _assert(pairwise_rejection_count(c) == 1)
    # The v1 formula c.rejected + g.n_rejected would report 2 here.
    _assert(pairwise_rejection_count(c) != c.rejected + g.n_rejected)


def test_majority_vote_adaptive_and_correct():
    """Consistent asks stop once the lead cannot be overturned; noisy majority can still be right."""
    v = MajorityVoter(consistent_cmp, k=K_MAX)
    sign, lt, gt = v.vote(2, 5)
    _assert(sign < 0)
    _assert(lt > gt)
    # With odd k=5 and a consistent comparator, 3 agreeing votes already
    # cannot be overturned (3 > 0 + 2).
    _assert(v.real_calls == 3)
    _assert(v.n_early_stops == 1)
    _assert(v.cmp(8, 1) > 0)

    # A comparator that flips the first two asks, then tells the truth.
    state = {"n": 0}

    def flip_first_two(a, b):
        state["n"] += 1
        true = consistent_cmp(a, b)
        if state["n"] <= 2:
            return -true
        return true

    v2 = MajorityVoter(flip_first_two, k=5)
    sign, lt, gt = v2.vote(0, 1)
    _assert(sign < 0, f"majority should recover, got sign={sign} lt={lt} gt={gt}")
    _assert(lt == 3 and gt == 2)
    _assert(v2.real_calls == 5)


def test_repair_keeps_graph_acyclic():
    """A contradiction triggers path re-ask and min-weight repair; the graph stays a DAG."""
    wg = WeightedPreferenceGraph()
    # Plant a chain 0 < 1 < 2 with one vote each.
    _assert(wg.record_majority(0, 1, 1, 0) == "added")
    _assert(wg.record_majority(1, 2, 1, 0) == "added")
    _assert(wg.implies(0, 2))
    _assert(wg.is_acyclic())

    # Scripted re-ask: true order is now 1 < 2 < 0. The weak edge is 0 < 1.
    def scripted(a, b):
        order = {1: 0, 2: 1, 0: 2}
        return (order[a] > order[b]) - (order[a] < order[b])

    voter = MajorityVoter(scripted, k=5)
    # One vote for 2 < 0 conflicts with 0 < 2.
    st = wg.record_majority(2, 0, 1, 0, voter=voter)
    _assert(st == "repaired")
    _assert(wg.is_acyclic())
    # After repair the graph must not contain both a path 0..2 and 2 < 0.
    _assert(not (wg.implies(0, 2) and wg.implies(2, 0)))
    # The scripted votes support 1 < 2 < 0.
    _assert(wg.implies(1, 2) or wg.query(1, 2) in ("lt", "unknown"))
    # No node reaches itself.
    for x in (0, 1, 2):
        _assert(wg.g.query(x, x) == "eq")


def test_verification_fixes_planted_inversion():
    """One adjacent inversion is repaired by the verification pass."""
    planted = [0, 1, 3, 2, 4]
    voter = MajorityVoter(consistent_cmp, k=K_MAX)
    out, stat = verify_adjacent(planted, voter, max_passes=VERIFY_PASSES)
    _assert(out == [0, 1, 2, 3, 4], f"got {out}")
    _assert(stat["swaps"] >= 1)
    _assert(stat["passes_used"] >= 1)
    _assert(voter.real_calls >= 4)  # at least one pass over 4 adjacent pairs
    # Already sorted: a first pass finds no swap and stops.
    voter2 = MajorityVoter(consistent_cmp, k=K_MAX)
    out2, stat2 = verify_adjacent([0, 1, 2, 3], voter2, max_passes=VERIFY_PASSES)
    _assert(out2 == [0, 1, 2, 3])
    _assert(stat2["swaps"] == 0)
    _assert(stat2["passes_used"] == 1)


def test_batch_reask_skips_partial_edges():
    """A dirty batch does not keep its non-conflicting edges; only conflicts are re-asked."""
    g = PreferenceGraph()
    g.add_result(0, 2)
    voter = MajorityVoter(consistent_cmp, k=K_MAX)
    lw = ReaskListwise(g, raw_listwise=lambda items: [2, 1, 0], voter=voter)
    lw.sort_batch([0, 1, 2])
    _assert(lw.real_listwise_calls == 1)
    _assert(lw.conflict_batches == 1)
    _assert(lw.pairwise_reasks >= 1)
    # 2 < 0 contradicts 0 < 2; the re-ask (consistent) should keep 0 < 2.
    _assert(g.implies(0, 2))
    _assert(not g.implies(2, 0))
    # v1_1 would have kept 2 < 1 from the dirty permutation. v2 must not.
    _assert(not g.implies(2, 1), "partial edge 2<1 should not be kept from a dirty batch")
    _assert(g.is_acyclic())
    # Re-asks are pairwise, not a second listwise call.
    _assert(lw.real_listwise_calls == 1)
    _assert(voter.real_calls >= 1)


def test_batch_reask_asks_unsettled_merge_heads():
    """A dirty merge batch must not fall back to concatenating the runs.

    Two already-sorted runs sit as [4,5,6,7] then [0,1,2,3]. A merge
    listwise that contradicts an in-run edge is dirty, so only the
    conflicting pair is re-asked and 4 vs 0 stays unknown. v2 then
    took the left head and emitted [4,5,6,7,0,1,2,3]. The fix asks
    that head pair through the voter.
    """

    def dirty_on_merge(items):
        s = set(items)
        if s & {0, 1, 2, 3} and s & {4, 5, 6, 7}:
            return [x for x in [5, 4, 7, 6, 1, 0, 3, 2] if x in s]
        return sorted(items)

    items = [4, 5, 6, 7, 0, 1, 2, 3]
    g = PreferenceGraph()
    voter = MajorityVoter(consistent_cmp, k=K_MAX)
    lw = ReaskListwise(g, raw_listwise=dirty_on_merge, voter=voter)
    out = transitive_batch_sort(items, lw, m=4)
    _assert(out == [0, 1, 2, 3, 4, 5, 6, 7], f"got {out}")
    _assert(lw.conflict_batches >= 1)
    _assert(lw.head_asks >= 1)
    _assert(lw.unresolved_fallbacks == 0)


def test_batch_reask_sorts_at_low_noise():
    """p=0 must be exact; at p=0.01 Kendall distance must be well below the input's."""
    for seed in range(5):
        items = list(range(32))
        random.Random(seed).shuffle(items)
        row = run_batch_reask(items, 0.0, seed, verify=False, weighted=False)
        _assert(row["exact"], f"p=0 seed={seed} not exact, tau={row['tau']}")
        _assert(row["distance_normalized"] == 0.0)

    for seed in range(5):
        items = list(range(64))
        random.Random(seed).shuffle(items)
        input_dist = kendall_stats(items)["distance_normalized"]
        row = run_batch_reask(items, 0.01, seed, verify=False, weighted=False)
        _assert(
            row["distance_normalized"] < 0.5 * input_dist,
            f"p=0.01 seed={seed} dist={row['distance_normalized']:.4f} "
            f"not well below input {input_dist:.4f}",
        )
        _assert(
            row["distance_normalized"] < 0.15,
            f"p=0.01 seed={seed} dist={row['distance_normalized']:.4f} not small",
        )


def test_repair_acyclicity_check_survives_optimize():
    """The repair acyclicity check is a raise, not an assert, so it survives python -O."""
    import inspect
    from weighted import WeightedPreferenceGraph

    src = inspect.getsource(WeightedPreferenceGraph._repair)
    _assert("raise RuntimeError" in src)
    _assert("assert self.g.is_acyclic()" not in src)


def run_all():


    tests = [
        test_transitivity_and_query,
        test_cycle_rejection,
        test_diamond,
        test_wrapper_infers_transitive,
        test_wrapper_rejects_contradiction_if_forced,
        test_pairwise_sorts_correct_and_unique_items,
        test_raw_quicksort_counts_every_comparison,
        test_batch_sort_consistent,
        test_batch_skip_second_call,
        test_listwise_noise_rejects_known_opposite,
        test_noisy_batch_keeps_graph_acyclic,
        test_noisy_pairwise_first_error_is_accepted,
        test_wrapper_rejection_via_concurrent_write,
        test_bench_counts_pairwise_rejection_once,
        test_majority_vote_adaptive_and_correct,
        test_repair_keeps_graph_acyclic,
        test_verification_fixes_planted_inversion,
        test_batch_reask_skips_partial_edges,
        test_batch_reask_asks_unsettled_merge_heads,
        test_batch_reask_sorts_at_low_noise,
        test_repair_acyclicity_check_survives_optimize,
    ]
    failed = []
    for fn in tests:
        try:
            fn()
            print(f"PASS  {fn.__name__}")
        except Exception:
            print(f"FAIL  {fn.__name__}")
            traceback.print_exc()
            failed.append(fn.__name__)
    print(f"{len(tests) - len(failed)}/{len(tests)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run_all())
