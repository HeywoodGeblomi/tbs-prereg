"""Unit tests for the v5 tuning tree. Uses only fixed inputs and smoke seed 898."""

import random
import subprocess
import sys
import unittest

from baseline import quicksort_raw, shuffled, quicksort_cmp, majority_cmp
from metrics_v5 import score
from mocks import consistent_cmp, make_noisy_cmp
from settings import check_seed, TUNE_SEEDS, SMOKE_SEED
import settings
from sort_v5 import AdaptiveAuditSorter, WGraph, adaptive_audit_sort, weakest_key
import candidates


def counting(fn):
    box = [0]

    def c(a, b):
        box[0] += 1
        return fn(a, b)

    return c, box


def inputs():
    rng = random.Random(SMOKE_SEED)
    out = [[], [0], [1, 0], list(range(16)), list(range(16))[::-1]]
    for n in (5, 16, 64, 256):
        a = list(range(n))
        rng.shuffle(a)
        out.append(a)
    return out


class TestExactAtP0(unittest.TestCase):
    def test_all_candidates_exact_p0(self):
        for name, params in candidates.ALL_V5.items():
            for items in inputs():
                o, s = adaptive_audit_sort(items, consistent_cmp, **params)
                self.assertEqual(o, sorted(items), name)
                self.assertTrue(s.clean)
                self.assertEqual(s.audit_calls + s.repair_calls + s.resort_calls, 0)

    def test_baselines_exact_p0(self):
        for items in inputs():
            o, _ = quicksort_raw(items, consistent_cmp)
            self.assertEqual(o, sorted(items))
            for name in candidates.BASELINES:
                o, _ = candidates.run_baseline(name, items, consistent_cmp)
                self.assertEqual(o, sorted(items), name)


class TestCallCounting(unittest.TestCase):
    def test_stats_calls_equal_raw_invocations(self):
        for p in (0.0, 0.1, 0.2):
            for params in candidates.ALL_V5.values():
                items = shuffled(64, SMOKE_SEED)
                cmp = consistent_cmp if p == 0 else make_noisy_cmp(p, random.Random(SMOKE_SEED + 202))
                c, box = counting(cmp)
                o, s = adaptive_audit_sort(items, c, **params)
                self.assertEqual(s.calls, box[0])
                self.assertEqual(
                    s.calls,
                    s.sort_calls + s.retro_calls + s.audit_calls + s.repair_calls + s.resort_calls,
                )

    def test_clean_mode_count_formula(self):
        # p=0: one ask per decision, plus one for the first `probe`
        # decisions and every spot_every-th decision.
        for params in candidates.ALL_V5.values():
            items = shuffled(256, SMOKE_SEED)
            o, s = adaptive_audit_sort(items, consistent_cmp, **params)
            d = s.decisions
            pr, se = params["probe"], params["spot_every"]
            extra = sum(1 for i in range(1, d + 1) if i <= pr or i % se == 0)
            self.assertEqual(s.calls, d + extra)

    def test_quicksort_self_compare_not_counted(self):
        c, box = counting(consistent_cmp)
        o, calls = quicksort_raw([3, 1, 2, 0], c)
        self.assertEqual(calls, box[0])
        _, calls1 = quicksort_raw([7], c)
        self.assertEqual(calls1, 0)

    def test_baseline_calls_equal_raw_invocations(self):
        items = shuffled(64, SMOKE_SEED)
        for name in candidates.BASELINES:
            c, box = counting(make_noisy_cmp(0.1, random.Random(SMOKE_SEED + 202)))
            _, calls = candidates.run_baseline(name, items, c)
            self.assertEqual(calls, box[0], name)

    def test_method_calls_include_listwise(self):
        self.assertEqual(candidates.method_calls(pairwise=10, listwise=3), 13)
        self.assertEqual(candidates.method_calls(pairwise=0, listwise=5), 5)


class TestTies(unittest.TestCase):
    def test_zero_cmp_vote_has_no_direction(self):
        s = AdaptiveAuditSorter(lambda a, b: 0, k_max=5)
        s.n = 2
        s.mode = "noisy"
        sign, lt, gt, asked = s.vote(0, 1)
        self.assertEqual(sign, 0)
        self.assertEqual(s._record(0, 1, sign, lt, gt, asked), 0)
        self.assertEqual(s.g.query(0, 1), "unknown")
        self.assertEqual(s.tie_votes, 1)

    def test_all_zero_sort_returns_permutation(self):
        items = shuffled(16, SMOKE_SEED)
        o, st = adaptive_audit_sort(items, lambda a, b: 0)
        self.assertEqual(sorted(o), sorted(items))

    def test_even_tally_continue(self):
        # prior tally 3-3 (>= k_max asks): one more ask at a time breaks the tie
        s = AdaptiveAuditSorter(consistent_cmp, k_max=5)
        sign, lt, gt, asked = s._continue_tally(0, 1, 3, 3)
        self.assertEqual(sign, -1)
        self.assertEqual(asked, 7)
        self.assertEqual(s.calls, 1)

    def test_odd_kmax_strict_cannot_tie(self):
        rng = random.Random(SMOKE_SEED)
        s = AdaptiveAuditSorter(make_noisy_cmp(0.4, rng), k_max=5)
        for _ in range(200):
            sign, *_ = s._majority_from(0, 1, 0, 0, 0)
            self.assertNotEqual(sign, 0)

    def test_kendall_permutation_and_nonpermutation(self):
        self.assertEqual(score([0, 1, 2], 3)["kd"], 0.0)
        self.assertEqual(score([2, 1, 0], 3)["kd"], 1.0)
        self.assertAlmostEqual(score([1, 0, 2], 3)["kd"], 1 / 3)
        for bad in ([0, 1], [0, 0, 2], [0, 1, 3], [0, 1, 2, 3]):
            r = score(bad, 3)
            self.assertFalse(r["exact"])
            self.assertEqual(r["kd"], 1.0)

    def test_weakest_key_order(self):
        a = {"support": 2, "against": 0, "asks": 2, "idx": 1}
        b = {"support": 1, "against": 0, "asks": 1, "idx": 2}
        c = {"support": 1, "against": 0, "asks": 1, "idx": 3}
        self.assertEqual(min([a, b, c], key=weakest_key), c)
        d = {"support": 3, "against": 1, "asks": 4, "idx": 0}
        self.assertEqual(min([a, d], key=weakest_key), a)


class TestRepair(unittest.TestCase):
    def test_wrong_edge_is_reversed(self):
        s = AdaptiveAuditSorter(consistent_cmp, k_max=5, repair_mode="continue")
        s.n = 3
        s.g.add(1, 0, 1, 0, 1)  # wrong single-ask edge 1<0
        changed = s._insert_with_repair(0, 1, 1, 0, 1)
        self.assertTrue(changed)
        self.assertEqual(s.g.query(0, 1), "lt")
        self.assertEqual(s.reversals, 1)
        self.assertTrue(s.g.is_acyclic())

    def test_false_alarm_revokes_new_evidence(self):
        s = AdaptiveAuditSorter(consistent_cmp, k_max=5, repair_mode="fresh")
        s.n = 3
        s.g.add(0, 1, 2, 0, 2)
        s.g.add(1, 2, 2, 0, 2)
        changed = s._insert_with_repair(2, 0, 1, 0, 1)  # false evidence 2<0
        self.assertFalse(changed)
        self.assertEqual(s.false_alarms, 1)
        self.assertEqual(s.g.query(0, 2), "lt")

    def test_noisy_runs_are_permutations_and_acyclic(self):
        for params in candidates.ALL_V5.values():
            for p in (0.1, 0.2, 0.4):
                items = shuffled(64, SMOKE_SEED)
                srt = AdaptiveAuditSorter(make_noisy_cmp(p, random.Random(SMOKE_SEED + 202)), **params)
                o, st = srt.run(items)
                self.assertEqual(sorted(o), sorted(items))
                self.assertTrue(srt.g.is_acyclic())

    def test_acyclicity_is_runtime_error(self):
        src = open("sort_v5.py").read()
        self.assertIn('raise RuntimeError("graph has a cycle after repair")', src)
        self.assertNotIn("assert ", src)
        g = WGraph()
        g.add(0, 1, 1, 0, 1)
        with self.assertRaises(RuntimeError):
            g.add(1, 0, 1, 0, 1)

    def test_runs_under_python_O(self):
        r = subprocess.run(
            [sys.executable, "-O", "-c",
             "from sort_v5 import WGraph\n"
             "g=WGraph(); g.add(0,1,1,0,1)\n"
             "try:\n g.add(1,0,1,0,1)\nexcept RuntimeError:\n print('ok')\n"],
            capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "ok")


class TestSeedGuard(unittest.TestCase):
    def test_gate_seeds_refused(self):
        for s in (500, 515, 529):
            with self.assertRaises(RuntimeError):
                check_seed(s)
        with self.assertRaises(RuntimeError):
            check_seed(300)
        check_seed(400)
        check_seed(429)
        check_seed(898)

    def test_no_gate_seed_constant(self):
        self.assertFalse(hasattr(settings, "GATE_SEEDS"))
        self.assertEqual(TUNE_SEEDS, tuple(range(400, 430)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
