"""v2.1 local mock benchmark. No LLM calls.

Writes to an output path argument. Default is under the system temp
directory, never this folder.
"""

from __future__ import annotations

import argparse
import datetime
import math
import random
import tempfile
from pathlib import Path

from adapters import CountingComparator, CountingListwise
from metrics import is_exactly_sorted, kendall_stats
from mocks import consistent_cmp, consistent_listwise, make_noisy_cmp, make_noisy_listwise
from preference_graph import PreferenceGraph
from sorters import RawCounter, merge_sort, quicksort, transitive_batch_sort
from v2_settings import (
    BATCH_M,
    HELDOUT_SEEDS,
    K_MAX,
    LISTWISE_NOISE_SALT,
    N_LIST,
    P_LIST,
    PAIRWISE_NOISE_SALT,
    QS_NOISE_SALT,
    SEEDS,
    VERIFY_PASSES,
)
from vote import MajorityVoter
from weighted import (
    MajorityGraphComparator,
    ReaskListwise,
    WeightedComparator,
    WeightedPreferenceGraph,
    verify_adjacent,
)


def pairwise_rejection_count(comparator):
    """Count pairwise wrapper rejections once.

    Kept so v1_1's tests still pass. Do not add comparator.rejected to
    graph.n_rejected.
    """
    return comparator.rejected


def default_bench_output_path():
    return Path(tempfile.gettempdir()) / "tbs_proto_v2_1_BENCHMARKS.md"


def _noise_pair(p, seed, salt):
    if p == 0:
        return consistent_cmp
    return make_noisy_cmp(p, random.Random(seed + salt))


def _noise_list(p, seed, salt):
    if p == 0:
        return consistent_listwise
    return make_noisy_listwise(p, random.Random(seed + salt))


def _shuffled(n, seed):
    items = list(range(n))
    random.Random(seed).shuffle(items)
    return items


def _metrics(out, pairwise_calls, listwise_calls, note="", extra=None):
    ks = kendall_stats(out)
    row = {
        "exact": is_exactly_sorted(out) and sorted(out) == list(range(len(out))),
        "tau": ks["tau"],
        "discordant": ks["discordant"],
        "distance_normalized": ks["distance_normalized"],
        "pairwise_calls": pairwise_calls,
        "listwise_calls": listwise_calls,
        "note": note,
    }
    if extra:
        row.update(extra)
    return row


def run_quicksort_raw(items, p, seed):
    raw = RawCounter(_noise_pair(p, seed, QS_NOISE_SALT))
    out = quicksort(items, raw.cmp)
    return _metrics(out, raw.real_calls, 0, "v1_1-style raw QS")


def run_merge_sort_graph(items, p, seed):
    g = PreferenceGraph()
    c = CountingComparator(g, _noise_pair(p, seed, PAIRWISE_NOISE_SALT))
    out = merge_sort(items, c.cmp)
    return _metrics(out, c.real_calls, 0, f"v1_1-style merge; acyclic={g.is_acyclic()}")


def run_transitive_batch_m8(items, p, seed):
    g = PreferenceGraph()
    lw = CountingListwise(g, _noise_list(p, seed, LISTWISE_NOISE_SALT))
    out = transitive_batch_sort(items, lw, m=BATCH_M)
    return _metrics(
        out,
        0,
        lw.real_calls,
        f"v1_1 partial-accept batch; skipped={lw.skipped_batches} rejected={lw.rejected}",
    )


def run_majority_merge(items, p, seed, verify=False):
    g = PreferenceGraph()
    voter = MajorityVoter(_noise_pair(p, seed, PAIRWISE_NOISE_SALT), k=K_MAX)
    c = MajorityGraphComparator(g, voter)
    out = merge_sort(items, c.cmp)
    extra = {"repairs": 0, "verify_swaps": 0}
    if verify:
        out, vstat = verify_adjacent(out, voter, plain_graph=g, max_passes=VERIFY_PASSES)
        extra["verify_swaps"] = vstat["swaps"]
    return _metrics(
        out,
        voter.real_calls,
        0,
        f"majority k={K_MAX} verify={verify}; early_stops={voter.n_early_stops}",
        extra,
    )


def run_weighted_merge(items, p, seed, verify=False):
    wg = WeightedPreferenceGraph()
    voter = MajorityVoter(_noise_pair(p, seed, PAIRWISE_NOISE_SALT), k=K_MAX)
    c = WeightedComparator(wg, voter)
    out = merge_sort(items, c.cmp)
    wg.audit_length2(voter)
    out = wg.g.topological_order(out)
    extra = {
        "repairs": wg.n_repairs,
        "verify_swaps": 0,
        "audit_pairs": wg.n_audit_pairs,
        "path_reasks": wg.n_path_reasks,
    }
    if verify:
        out, vstat = verify_adjacent(out, voter, weighted=wg, max_passes=VERIFY_PASSES)
        extra["verify_swaps"] = vstat["swaps"]
        extra["repairs"] = wg.n_repairs
    return _metrics(
        out,
        voter.real_calls,
        0,
        f"weighted audit+repair verify={verify}; repairs={wg.n_repairs} acyclic={wg.is_acyclic()}",
        extra,
    )


def run_batch_reask(items, p, seed, verify=False, weighted=False):
    voter = MajorityVoter(_noise_pair(p, seed, PAIRWISE_NOISE_SALT), k=K_MAX)
    if weighted:
        wg = WeightedPreferenceGraph()
        lw = ReaskListwise(
            wg.g, _noise_list(p, seed, LISTWISE_NOISE_SALT), voter, weighted=wg
        )
    else:
        wg = None
        g = PreferenceGraph()
        lw = ReaskListwise(g, _noise_list(p, seed, LISTWISE_NOISE_SALT), voter, weighted=None)
    out = transitive_batch_sort(items, lw, m=BATCH_M)
    extra = {
        "repairs": 0 if wg is None else wg.n_repairs,
        "verify_swaps": 0,
        "pairwise_reasks": lw.pairwise_reasks,
        "conflict_batches": lw.conflict_batches,
    }
    if weighted:
        wg.audit_length2(voter)
        out = wg.g.topological_order(out)
        extra["repairs"] = wg.n_repairs
        extra["audit_pairs"] = wg.n_audit_pairs
    if verify:
        out, vstat = verify_adjacent(
            out,
            voter,
            weighted=wg,
            plain_graph=(None if weighted else lw.graph),
            max_passes=VERIFY_PASSES,
        )
        extra["verify_swaps"] = vstat["swaps"]
        if weighted:
            extra["repairs"] = wg.n_repairs
    return _metrics(
        out,
        voter.real_calls,
        lw.real_listwise_calls,
        f"batch re-ask weighted={weighted} verify={verify}; "
        f"conflicts={lw.conflict_batches} pair_reasks={lw.pairwise_reasks}",
        extra,
    )


METHODS = [
    ("quicksort_raw", lambda it, p, s: run_quicksort_raw(it, p, s)),
    ("merge_sort_graph", lambda it, p, s: run_merge_sort_graph(it, p, s)),
    ("transitive_batch_m8", lambda it, p, s: run_transitive_batch_m8(it, p, s)),
    ("majority_merge", lambda it, p, s: run_majority_merge(it, p, s, verify=False)),
    ("majority_merge_verify", lambda it, p, s: run_majority_merge(it, p, s, verify=True)),
    ("weighted_merge", lambda it, p, s: run_weighted_merge(it, p, s, verify=False)),
    ("weighted_merge_verify", lambda it, p, s: run_weighted_merge(it, p, s, verify=True)),
    ("batch_reask", lambda it, p, s: run_batch_reask(it, p, s, verify=False, weighted=False)),
    ("batch_reask_verify", lambda it, p, s: run_batch_reask(it, p, s, verify=True, weighted=False)),
    ("batch_reask_weighted_verify", lambda it, p, s: run_batch_reask(it, p, s, verify=True, weighted=True)),
]

# Pre-registered pairing for "calls relative to v1_1's same methods".
# Each v2 method is compared to one v1_1-style method run in this same
# grid (same n, p, seed). Pairwise methods use pairwise call ratios;
# listwise methods use listwise call ratios. Methods that use both
# report both ratios.
REL_PAIRWISE = {
    "quicksort_raw": "quicksort_raw",
    "merge_sort_graph": "merge_sort_graph",
    "majority_merge": "merge_sort_graph",
    "majority_merge_verify": "merge_sort_graph",
    "weighted_merge": "merge_sort_graph",
    "weighted_merge_verify": "merge_sort_graph",
    "batch_reask": "merge_sort_graph",
    "batch_reask_verify": "merge_sort_graph",
    "batch_reask_weighted_verify": "merge_sort_graph",
}
REL_LISTWISE = {
    "transitive_batch_m8": "transitive_batch_m8",
    "batch_reask": "transitive_batch_m8",
    "batch_reask_verify": "transitive_batch_m8",
    "batch_reask_weighted_verify": "transitive_batch_m8",
}


def run_one(n, p, seed):
    items = _shuffled(n, seed)
    rows = []
    for name, fn in METHODS:
        m = fn(items, p, seed)
        m["n"] = n
        m["p"] = p
        m["seed"] = seed
        m["method"] = name
        rows.append(m)
    by_name = {r["method"]: r for r in rows}
    for r in rows:
        base_p = REL_PAIRWISE.get(r["method"])
        if base_p and by_name[base_p]["pairwise_calls"]:
            r["rel_pairwise"] = r["pairwise_calls"] / by_name[base_p]["pairwise_calls"]
        else:
            r["rel_pairwise"] = None
        base_l = REL_LISTWISE.get(r["method"])
        if base_l and by_name[base_l]["listwise_calls"]:
            r["rel_listwise"] = r["listwise_calls"] / by_name[base_l]["listwise_calls"]
        else:
            r["rel_listwise"] = None
        qs = by_name["quicksort_raw"]["pairwise_calls"]
        if qs:
            r["rel_qs_raw"] = r["pairwise_calls"] / qs
        else:
            r["rel_qs_raw"] = None
    return rows


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _agg(rows, n, p, method, seeds=None):
    sub = [r for r in rows if r["n"] == n and r["p"] == p and r["method"] == method]
    if seeds is not None:
        seedset = set(seeds)
        sub = [r for r in sub if r["seed"] in seedset]
    k = len(sub)
    if not k:
        return None
    def mean_defined(key):
        xs = [r[key] for r in sub if r.get(key) is not None]
        return _mean(xs) if xs else None
    return {
        "n": n,
        "p": p,
        "method": method,
        "k": k,
        "exact_rate": sum(1 for r in sub if r["exact"]) / k,
        "mean_tau": _mean([r["tau"] for r in sub]),
        "mean_dist": _mean([r["distance_normalized"] for r in sub]),
        "mean_pairwise": _mean([r["pairwise_calls"] for r in sub]),
        "mean_listwise": _mean([r["listwise_calls"] for r in sub]),
        "mean_rel_p": mean_defined("rel_pairwise"),
        "mean_rel_l": mean_defined("rel_listwise"),
        "mean_rel_qs": mean_defined("rel_qs_raw"),
        "n_exact": sum(1 for r in sub if r["exact"]),
    }


def _fmt_rel(x):
    return "—" if x is None else f"{x:.3f}"


def _means_table(lines, rows, seeds, methods, title):
    lines.append(title)
    lines.append("")
    lines.append(
        "| n | p | method | exact_rate | mean tau | mean Kendall dist | "
        "mean pairwise calls | mean listwise calls | "
        "calls / raw QS | calls / v1_1 merge | calls / v1_1 batch |"
    )
    lines.append(
        "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
    )
    for n in N_LIST:
        for p in P_LIST:
            for method in methods:
                a = _agg(rows, n, p, method, seeds=seeds)
                lines.append(
                    f"| {n} | {p:.2f} | {method} | {a['exact_rate']:.2f} "
                    f"| {a['mean_tau']:.4f} | {a['mean_dist']:.4f} "
                    f"| {a['mean_pairwise']:.1f} | {a['mean_listwise']:.1f} "
                    f"| {_fmt_rel(a['mean_rel_qs'])} | {_fmt_rel(a['mean_rel_p'])} "
                    f"| {_fmt_rel(a['mean_rel_l'])} |"
                )
    lines.append("")


def _focus_table(lines, rows, seeds, methods, title):
    lines.append(title)
    lines.append("")
    lines.append(
        "| method | exact_rate | mean tau | mean Kendall dist | "
        "mean pairwise calls | mean listwise calls | "
        "calls / raw QS | calls / v1_1 merge | calls / v1_1 batch |"
    )
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for method in methods:
        a = _agg(rows, 256, 0.10, method, seeds=seeds)
        lines.append(
            f"| {method} | {a['exact_rate']:.2f} | {a['mean_tau']:.4f} "
            f"| {a['mean_dist']:.4f} | {a['mean_pairwise']:.1f} "
            f"| {a['mean_listwise']:.1f} | {_fmt_rel(a['mean_rel_qs'])} "
            f"| {_fmt_rel(a['mean_rel_p'])} | {_fmt_rel(a['mean_rel_l'])} |"
        )
    lines.append("")


def _trend_table(lines, rows, seeds, methods, title):
    lines.append(title)
    lines.append("")
    lines.append(
        "| method | p | exact_rate | mean tau | mean Kendall dist | "
        "mean pairwise | mean listwise | calls / raw QS |"
    )
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for method in methods:
        for p in P_LIST:
            a = _agg(rows, 256, p, method, seeds=seeds)
            lines.append(
                f"| {method} | {p:.2f} | {a['exact_rate']:.2f} | {a['mean_tau']:.4f} "
                f"| {a['mean_dist']:.4f} | {a['mean_pairwise']:.1f} "
                f"| {a['mean_listwise']:.1f} | {_fmt_rel(a['mean_rel_qs'])} |"
            )
    lines.append("")


def render(rows, generated_at):
    lines = []
    lines.append("# tbs_proto_v2_1 benchmark")
    lines.append("")
    lines.append(f"Generated: {generated_at}")
    lines.append("Metrics, seeds, and the v2.1 changes were pre-registered in PREREG_v2_1.md before this run.")
    lines.append(
        f"Grid: n={list(N_LIST)}, p={list(P_LIST)}, "
        f"recorded seeds={list(SEEDS)}, held-out seeds=100-129, "
        f"k_max={K_MAX}, verify_passes={VERIFY_PASSES}, m={BATCH_M}."
    )
    lines.append("Algorithm settings are unchanged from v2. No parameter was tuned on any reported seed.")
    lines.append("No LLM or paid API calls were made.")
    lines.append(
        "Pairwise noise flips each raw answer independently with probability p. "
        "Listwise noise is a different model: adjacent swaps (probability p each, n passes) "
        "of the true order. Do not treat those as the same noise process."
    )
    lines.append("")
    methods = [name for name, _ in METHODS]
    _means_table(lines, rows, SEEDS, methods, "## Cell means, recorded seeds 0-4")
    _means_table(lines, rows, HELDOUT_SEEDS, methods, "## Cell means, held-out seeds 100-129")
    _focus_table(lines, rows, SEEDS, methods, "## Focus: p = 0.10, n = 256, recorded seeds 0-4")
    _focus_table(lines, rows, HELDOUT_SEEDS, methods, "## Focus: p = 0.10, n = 256, held-out seeds 100-129")
    _trend_table(lines, rows, SEEDS, methods, "## Trend across p, at n = 256, recorded seeds 0-4")
    _trend_table(lines, rows, HELDOUT_SEEDS, methods, "## Trend across p, at n = 256, held-out seeds 100-129")
    lines.append("## Per-run rows")
    lines.append("")
    lines.append(
        "| n | p | seed | group | method | exact | tau | Kendall dist | "
        "pairwise_calls | listwise_calls | rel_qs_raw | rel_v1_1_merge | rel_v1_1_batch | note |"
    )
    lines.append(
        "| --- | ---: | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"
    )
    recorded = set(SEEDS)
    for r in rows:
        group = "recorded" if r["seed"] in recorded else "held-out"
        lines.append(
            f"| {r['n']} | {r['p']:.2f} | {r['seed']} | {group} | {r['method']} "
            f"| {'yes' if r['exact'] else 'no'} | {r['tau']:.4f} "
            f"| {r['distance_normalized']:.4f} | {r['pairwise_calls']} "
            f"| {r['listwise_calls']} | {_fmt_rel(r['rel_qs_raw'])} "
            f"| {_fmt_rel(r['rel_pairwise'])} | {_fmt_rel(r['rel_listwise'])} "
            f"| {r['note']} |"
        )
    lines.append("")
    lines.append("## How to read the ratios")
    lines.append("")
    lines.append(
        "v1_1-style baselines (quicksort_raw, merge_sort_graph, transitive_batch_m8) "
        "were re-run on this same grid. "
        "calls / raw QS is pairwise calls divided by quicksort_raw on the same n, p, and seed "
        "(the paper's pairwise quicksort baseline). "
        "calls / v1_1 merge is pairwise calls divided by merge_sort_graph on the same cell. "
        "calls / v1_1 batch is listwise calls divided by transitive_batch_m8 on the same cell. "
        "Pairwise and listwise calls are different units and are not added together. "
        "Majority and repair methods make several raw pairwise asks per logical comparison, "
        "so ratios above 1 are expected. Most of the weighted method's extra cost is the "
        "length-2 audit, which is paid even at p=0."
    )
    lines.append("")
    return "\n".join(lines) + "\n"


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="v2.1 local mock TBS benchmark. No LLM calls.")
    p.add_argument(
        "output",
        nargs="?",
        default=str(default_bench_output_path()),
        help="Writable output path. Default is under the system temp directory, never this folder.",
    )
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    all_seeds = tuple(SEEDS) + tuple(HELDOUT_SEEDS)
    for n in N_LIST:
        for p in P_LIST:
            for seed in all_seeds:
                rows.extend(run_one(n, p, seed))
    generated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S ET")
    text = render(rows, generated_at)
    out_path.write_text(text)
    print(text)
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
