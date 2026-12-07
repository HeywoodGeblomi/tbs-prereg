"""Shared grid runner for v4 tuning and the gate.

Seeding matches v3 bench.py: shuffle with Random(seed); majority/escalate
noise salt 202; raw quicksort noise salt 101.
This module does not choose seeds. Callers pass a seed tuple.
It never opens a network connection and makes no LLM calls.
"""

from __future__ import annotations

from baseline import majority_cmp, quicksort_cmp, quicksort_raw, shuffled
from metrics import is_exactly_sorted, kendall_stats
from settings import N_LIST, P_LIST
from sort import noisy_sort

# Variant names are fixed. Bodies are not tuned except by choosing among these.
VARIANTS = (
    "majority_k5",
    "majority_k3",
    "majority_k1",
    "escalate_k5",
    "escalate_k5_verify_dirty",
    "k1_verify5",
)


def run_variant(name, items, cmp_fn):
    if name == "majority_k5":
        return noisy_sort(items, cmp_fn, k_max=5, verify=False, mode="majority")
    if name == "majority_k3":
        return noisy_sort(items, cmp_fn, k_max=3, verify=False, mode="majority")
    if name == "majority_k1":
        return noisy_sort(items, cmp_fn, k_max=1, verify=False, mode="majority")
    if name == "escalate_k5":
        return noisy_sort(items, cmp_fn, k_max=5, verify=False, mode="escalate")
    if name == "escalate_k5_verify_dirty":
        return noisy_sort(
            items,
            cmp_fn,
            k_max=5,
            verify=True,
            verify_k_max=5,
            mode="escalate",
            skip_verify_if_clean=True,
        )
    if name == "k1_verify5":
        return noisy_sort(
            items,
            cmp_fn,
            k_max=1,
            verify=True,
            verify_k_max=5,
            mode="majority",
            skip_verify_if_clean=False,
        )
    raise ValueError(f"unknown variant {name}")


def metrics(out, calls):
    ks = kendall_stats(out)
    return {
        "exact": is_exactly_sorted(out) and sorted(out) == list(range(len(out))),
        "tau": ks["tau"],
        "distance_normalized": ks["distance_normalized"],
        "calls": calls,
    }


def _variant_row(name, items, p, seed, qs_calls, n):
    cmp_fn = majority_cmp(p, seed)
    order, stats = run_variant(name, items, cmp_fn)
    row = metrics(order, stats.calls)
    row.update(
        n=n,
        p=p,
        seed=seed,
        method=name,
        escalations=stats.escalations,
        inferred=stats.inferred,
        reasks=stats.reasks,
    )
    row["rel_qs"] = (stats.calls / qs_calls) if qs_calls else None
    return row


def run_one(n, p, seed, variants=VARIANTS):
    items = shuffled(n, seed)
    qs_out, qs_calls = quicksort_raw(items, quicksort_cmp(p, seed))
    qs = metrics(qs_out, qs_calls)
    qs.update(n=n, p=p, seed=seed, method="quicksort_raw", escalations=0)
    qs["rel_qs"] = 1.0 if qs_calls else None
    rows = [qs]
    for name in variants:
        rows.append(_variant_row(name, items, p, seed, qs_calls, n))
    return rows


def run_grid(seeds, variants=VARIANTS, n_list=N_LIST, p_list=P_LIST):
    rows = []
    for n in n_list:
        for p in p_list:
            for seed in seeds:
                rows.extend(run_one(n, p, seed, variants=variants))
    return rows


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def agg(rows, n, p, method):
    sub = [r for r in rows if r["n"] == n and r["p"] == p and r["method"] == method]
    if not sub:
        return None
    rels = [r["rel_qs"] for r in sub if r["rel_qs"] is not None]
    return {
        "k": len(sub),
        "exact_rate": sum(1 for r in sub if r["exact"]) / len(sub),
        "mean_tau": mean([r["tau"] for r in sub]),
        "mean_dist": mean([r["distance_normalized"] for r in sub]),
        "mean_calls": mean([r["calls"] for r in sub]),
        "mean_rel_qs": mean(rels) if rels else None,
        "mean_escalations": mean([r.get("escalations") or 0 for r in sub]),
    }


def fmt_rel(x):
    return "—" if x is None else f"{x:.3f}"


def render_grid_table(rows, variants, n_list, p_list, title):
    methods = ("quicksort_raw",) + tuple(variants)
    lines = [f"## {title}", ""]
    lines.append(
        "| n | p | method | exact_rate | mean tau | mean Kendall dist | "
        "mean calls | calls / raw QS | mean escalations |"
    )
    lines.append("| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for n in n_list:
        for p in p_list:
            for method in methods:
                a = agg(rows, n, p, method)
                lines.append(
                    f"| {n} | {p:.2f} | {method} | {a['exact_rate']:.2f} "
                    f"| {a['mean_tau']:.4f} | {a['mean_dist']:.4f} "
                    f"| {a['mean_calls']:.1f} | {fmt_rel(a['mean_rel_qs'])} "
                    f"| {a['mean_escalations']:.2f} |"
                )
    lines.append("")
    return "\n".join(lines)
