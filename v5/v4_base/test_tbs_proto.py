"""Plain-assert tests for tbs_proto_v4. Run: python3 test_tbs_proto.py"""

from __future__ import annotations

import random
import traceback

from metrics import is_exactly_sorted, kendall_stats
from mocks import consistent_cmp, make_noisy_cmp
from preference_graph import CycleRejected, PreferenceGraph
from sort import (
    GraphEscalateCmp,
    GraphMajorityCmp,
    merge_sort,
    noisy_sort,
    verify_adjacent,
)
from vote import K_MAX, MajorityVoter


def _assert(cond, msg=""):
    if not cond:
        raise AssertionError(msg or "assertion failed")


class CallCounter:
    def __init__(self, fn):
        self.fn = fn
        self.n = 0

    def __call__(self, a, b):
        self.n += 1
        return self.fn(a, b)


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


def test_graph_infers_transitive():
    g = PreferenceGraph()
    voter = MajorityVoter(consistent_cmp, k=K_MAX)
    c = GraphMajorityCmp(g, voter)
    _assert(c.cmp(1, 2) < 0)
    _assert(c.cmp(2, 3) < 0)
    _assert(c.cmp(1, 3) < 0)
    _assert(c.inferred == 1)
    # Two unknown pairs, each an early-stop majority of 3 consistent asks.
    _assert(voter.real_calls == 6)
    _assert(c.rejected == 0)


def test_known_pair_does_not_call_raw():
    g = PreferenceGraph()
    g.add_result(0, 1)
    g.add_result(1, 2)
    raw = CallCounter(consistent_cmp)
    voter = MajorityVoter(raw, k=K_MAX)
    c = GraphMajorityCmp(g, voter)
    _assert(c.cmp(2, 0) > 0)
    _assert(raw.n == 0)
    _assert(c.inferred == 1)


def test_first_wrong_edge_is_kept():
    """A first wrong pairwise edge cannot cycle yet, so it is kept."""
    g = PreferenceGraph()
    _assert(g.add_result(1, 0) == "added")
    _assert(g.add_result(0, 2) == "added")
    _assert(g.implies(1, 2))
    _assert(g.add_result(2, 1) == "rejected")
    _assert(g.implies(1, 0))


def test_merge_sorts_exactly_when_consistent():
    for n in (0, 1, 2, 7, 16, 64):
        for seed in (0, 1, 2):
            items = list(range(n))
            random.Random(seed).shuffle(items)
            order, stats = noisy_sort(items, consistent_cmp, k_max=5, verify=False)
            _assert(order == list(range(n)), f"n={n} seed={seed} got {order}")
            _assert(stats.calls >= 0)
            _assert(is_exactly_sorted(order))


def test_majority_vote_adaptive_and_correct():
    v = MajorityVoter(consistent_cmp, k=K_MAX)
    sign, lt, gt = v.vote(2, 5)
    _assert(sign < 0)
    _assert(lt > gt)
    _assert(v.real_calls == 3)
    _assert(v.n_early_stops == 1)
    _assert(v.n_reasks == 2)
    _assert(v.cmp(8, 1) > 0)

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
    _assert(v2.n_reasks == 4)


def test_verification_fixes_planted_inversion():
    planted = [0, 1, 3, 2, 4]
    voter = MajorityVoter(consistent_cmp, k=K_MAX)
    out, stat = verify_adjacent(planted, voter, max_passes=2)
    _assert(out == [0, 1, 2, 3, 4], f"got {out}")
    _assert(stat["swaps"] >= 1)
    order, stats = noisy_sort([0, 1, 3, 2, 4], consistent_cmp, verify=True)
    _assert(order == [0, 1, 2, 3, 4])
    _assert(stats.verify is True)
    _assert(stats.verify_passes >= 1)


def test_api_p0_sorts_exactly():
    for n in (1, 8, 32, 64):
        items = list(range(n))
        random.Random(n).shuffle(items)
        order, stats = noisy_sort(items, consistent_cmp)
        _assert(order == list(range(n)), f"n={n} got {order}")
        _assert(stats.verify is False)
        _assert(stats.verify_swaps == 0)


def test_api_stats_match_comparator_calls():
    raw = CallCounter(consistent_cmp)
    items = list(range(32))
    random.Random(0).shuffle(items)
    order, stats = noisy_sort(items, raw, k_max=5, verify=False)
    _assert(order == list(range(32)))
    _assert(stats.calls == raw.n, f"stats.calls={stats.calls} raw={raw.n}")
    _assert(stats.reasks == stats.calls - stats.votes)
    _assert(stats.votes > 0)
    _assert(stats.inferred >= 0)
    _assert(stats.calls == stats.votes + stats.reasks)

    raw2 = CallCounter(consistent_cmp)
    order2, stats2 = noisy_sort(items, raw2, k_max=5, verify=True)
    _assert(order2 == list(range(32)))
    _assert(stats2.calls == raw2.n)
    _assert(stats2.verify is True)
    _assert(stats2.calls > stats.calls)  # verify re-asks adjacents


def test_api_returns_sortstats_fields():
    order, stats = noisy_sort([2, 0, 1], consistent_cmp)
    _assert(order == [0, 1, 2])
    d = stats.as_dict()
    for key in (
        "calls",
        "inferred",
        "reasks",
        "votes",
        "early_stops",
        "rejected",
        "escalations",
        "k_max",
        "mode",
        "verify",
        "verify_swaps",
        "verify_passes",
    ):
        _assert(key in d, f"missing {key}")
    _assert(stats.k_max == 5)
    _assert(stats.mode == "majority")
    _assert(stats.escalations == 0)


def test_escalate_p0_two_asks_and_exact():
    """Consistent comparator: two asks per unknown pair, exact sort, no escalations."""
    for n in (1, 8, 16, 32, 64):
        items = list(range(n))
        random.Random(n).shuffle(items)
        raw = CallCounter(consistent_cmp)
        order, stats = noisy_sort(
            items, raw, k_max=5, verify=False, mode="escalate"
        )
        _assert(order == list(range(n)), f"n={n} got {order}")
        _assert(stats.mode == "escalate")
        _assert(stats.escalations == 0)
        _assert(stats.calls == raw.n)
        if n >= 2:
            _assert(stats.votes > 0)
            _assert(stats.reasks == stats.votes)
            _assert(stats.calls == 2 * stats.votes)
        # Cheaper than majority k=5, which asks 3 times when consistent.
        if n >= 8:
            raw_m = CallCounter(consistent_cmp)
            _o, maj = noisy_sort(items, raw_m, k_max=5, verify=False, mode="majority")
            _assert(stats.calls < maj.calls, f"n={n} esc={stats.calls} maj={maj.calls}")
            _assert(maj.calls * 2 == stats.calls * 3)


def test_escalate_disagreement_reasks():
    """Two disagreeing asks trigger a majority that includes both asks."""
    state = {"n": 0}

    def flip_first(a, b):
        state["n"] += 1
        true = consistent_cmp(a, b)
        if state["n"] == 1:
            return -true
        return true

    # Known pair is still inferred, no raw call.
    g2 = PreferenceGraph()
    g2.add_result(0, 1)
    g2.add_result(1, 2)
    raw2 = CallCounter(consistent_cmp)
    c2 = GraphEscalateCmp(g2, raw2, k_max=5)
    _assert(c2.cmp(2, 0) > 0)
    _assert(c2.inferred == 1)
    _assert(raw2.n == 0)

    # Unknown pair 0 vs 1: first ask flipped, second agrees with truth.
    g3 = PreferenceGraph()
    state["n"] = 0
    raw3 = CallCounter(flip_first)
    c3 = GraphEscalateCmp(g3, raw3, k_max=5)
    sign = c3.cmp(0, 1)
    _assert(sign < 0, f"expected recovered lt, got {sign}")
    _assert(c3.n_escalations == 1)
    _assert(c3.real_calls == raw3.n)
    # first wrong, second true: lt=1, gt=1 after 2. Continue.
    # after 3: lt=2 gt=1; after 4: lt=3 gt=1, rem=1, 3>1+1, stop at 4.
    _assert(c3.real_calls == 4)
    _assert(c3.n_reasks == 3)
    _assert(g3.implies(0, 1))


def test_escalate_skip_verify_if_clean():
    items = list(range(16))
    random.Random(1).shuffle(items)
    raw = CallCounter(consistent_cmp)
    order, stats = noisy_sort(
        items,
        raw,
        k_max=5,
        verify=True,
        mode="escalate",
        skip_verify_if_clean=True,
    )
    _assert(order == list(range(16)))
    _assert(stats.escalations == 0)
    _assert(stats.verify is False)
    _assert(stats.verify_passes == 0)
    _assert(stats.calls == raw.n)
    _assert(stats.reasks == stats.votes)
    _assert(stats.calls == 2 * stats.votes)

    raw2 = CallCounter(consistent_cmp)
    order2, stats2 = noisy_sort(
        items,
        raw2,
        k_max=5,
        verify=True,
        mode="escalate",
        skip_verify_if_clean=False,
    )
    _assert(order2 == list(range(16)))
    _assert(stats2.verify is True)
    _assert(stats2.calls > stats.calls)


def test_escalate_stats_match_calls():
    raw = CallCounter(consistent_cmp)
    items = list(range(32))
    random.Random(0).shuffle(items)
    order, stats = noisy_sort(items, raw, k_max=5, mode="escalate")
    _assert(order == list(range(32)))
    _assert(stats.calls == raw.n)
    _assert(stats.calls == stats.votes + stats.reasks)
    _assert(stats.escalations == 0)


def test_invalid_mode_and_k():
    try:
        noisy_sort([1, 0], consistent_cmp, k_max=0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
    try:
        noisy_sort([1, 0], consistent_cmp, mode="nope")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def run_all():
    tests = [
        test_transitivity_and_query,
        test_cycle_rejection,
        test_diamond,
        test_graph_infers_transitive,
        test_known_pair_does_not_call_raw,
        test_first_wrong_edge_is_kept,
        test_merge_sorts_exactly_when_consistent,
        test_majority_vote_adaptive_and_correct,
        test_verification_fixes_planted_inversion,
        test_api_p0_sorts_exactly,
        test_api_stats_match_comparator_calls,
        test_api_returns_sortstats_fields,
        test_escalate_p0_two_asks_and_exact,
        test_escalate_disagreement_reasks,
        test_escalate_skip_verify_if_clean,
        test_escalate_stats_match_calls,
        test_invalid_mode_and_k,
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
