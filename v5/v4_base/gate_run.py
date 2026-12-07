"""v4 gate runner. Seeds 300-329 only. Do not run until after PREREG and the stamp.

Pass criteria are hardcoded below from the 100-129 tuning record and
locked with this file. They are not changed after seeing gate data
(no rescue). No LLM or network calls.
"""

from __future__ import annotations

import argparse
import datetime
import tempfile
from pathlib import Path

from run_grid import VARIANTS, agg, fmt_rel, render_grid_table, run_grid
from settings import GATE_SEEDS, N_LIST, P_LIST

PRIMARY = "escalate_k5"

# Locked before the gate. Do not edit after seeing seeds 300-329.
CRITERIA = (
    {
        "id": "C1_exact_p0",
        "desc": (
            "At p=0, for every n in {16, 64, 256}, escalate_k5 exact-sort "
            "rate is 1.00."
        ),
    },
    {
        "id": "C2_overhead_p0",
        "desc": (
            "At p=0, for every n in {16, 64, 256}, escalate_k5 mean "
            "calls / raw quicksort is <= 2.00, and escalate_k5 mean calls "
            "are <= 0.70 times majority_k5 mean calls."
        ),
    },
    {
        "id": "C3_acc_p05",
        "desc": (
            "At n=256, p=0.05, escalate_k5 mean Kendall distance is <= 0.015."
        ),
    },
    {
        "id": "C4_acc_p10",
        "desc": (
            "At n=256, p=0.10, escalate_k5 mean Kendall distance is <= 0.050."
        ),
    },
    {
        "id": "C5_overhead_p10",
        "desc": (
            "At n=256, p=0.10, escalate_k5 mean calls / raw quicksort is <= 2.50."
        ),
    },
)


def default_output_path():
    return Path(tempfile.gettempdir()) / "tbs_proto_v4_GATE_RESULTS.md"


def evaluate(rows):
    results = []
    # C1
    c1_ok = True
    c1_detail = []
    for n in N_LIST:
        a = agg(rows, n, 0.0, PRIMARY)
        ok = a is not None and a["exact_rate"] == 1.0
        c1_ok = c1_ok and ok
        c1_detail.append(f"n={n} exact_rate={a['exact_rate']:.2f}")
    results.append((CRITERIA[0], c1_ok, "; ".join(c1_detail)))

    # C2
    c2_ok = True
    c2_detail = []
    for n in N_LIST:
        a = agg(rows, n, 0.0, PRIMARY)
        b = agg(rows, n, 0.0, "majority_k5")
        rel_ok = a["mean_rel_qs"] is not None and a["mean_rel_qs"] <= 2.00
        vs_ok = b["mean_calls"] > 0 and a["mean_calls"] <= 0.70 * b["mean_calls"]
        c2_ok = c2_ok and rel_ok and vs_ok
        ratio = a["mean_calls"] / b["mean_calls"] if b["mean_calls"] else None
        c2_detail.append(
            f"n={n} rel_qs={a['mean_rel_qs']:.3f} vs_k5={ratio:.3f}"
        )
    results.append((CRITERIA[1], c2_ok, "; ".join(c2_detail)))

    # C3
    a = agg(rows, 256, 0.05, PRIMARY)
    c3_ok = a is not None and a["mean_dist"] <= 0.015
    results.append((CRITERIA[2], c3_ok, f"mean_dist={a['mean_dist']:.4f}"))

    # C4
    a = agg(rows, 256, 0.10, PRIMARY)
    c4_ok = a is not None and a["mean_dist"] <= 0.050
    results.append((CRITERIA[3], c4_ok, f"mean_dist={a['mean_dist']:.4f}"))

    # C5
    a = agg(rows, 256, 0.10, PRIMARY)
    c5_ok = a is not None and a["mean_rel_qs"] is not None and a["mean_rel_qs"] <= 2.50
    results.append((CRITERIA[4], c5_ok, f"rel_qs={a['mean_rel_qs']:.3f}"))

    overall = all(ok for _c, ok, _d in results)
    return results, overall


def verdict(ok):
    return "PASS" if ok else "FAIL"


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description="v4 gate runner, seeds 300-329 only. No LLM calls."
    )
    p.add_argument(
        "output",
        nargs="?",
        default=str(default_output_path()),
        help="Writable output path. Default is under the system temp directory.",
    )
    return p.parse_args(argv)


def main(argv=None):
    if set(GATE_SEEDS) & set(range(100, 130)):
        raise RuntimeError("gate seeds must not overlap the tuning seeds")
    if tuple(GATE_SEEDS) != tuple(range(300, 330)):
        raise RuntimeError("gate seeds must be 300-329 inclusive")
    args = parse_args(argv)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = run_grid(GATE_SEEDS, variants=VARIANTS)
    checks, overall = evaluate(rows)
    generated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S ET")
    lines = [
        "# tbs_proto_v4 gate results",
        "",
        f"Generated: {generated_at}",
        "Metrics, criteria and seeds were pre-registered in PREREG_v4.md "
        "and locked before this run.",
        f"Primary method: {PRIMARY}.",
        f"Grid: n={list(N_LIST)}, p={list(P_LIST)}, "
        f"seeds={GATE_SEEDS[0]}-{GATE_SEEDS[-1]} ({len(GATE_SEEDS)} seeds).",
        "Seeding follows v3 bench.py: shuffle with Random(seed); "
        "majority/escalate noise salt 202; raw quicksort noise salt 101.",
        "No LLM or paid API calls were made.",
        "Criteria are not adjusted after seeing these results (no rescue).",
        "",
        render_grid_table(
            rows, VARIANTS, N_LIST, P_LIST, "Cell means, gate seeds 300-329"
        ),
        "## PASS/FAIL per criterion",
        "",
    ]
    for crit, ok, detail in checks:
        lines.append(f"- {verdict(ok)} {crit['id']}: {crit['desc']}")
        lines.append(f"  Observed: {detail}")
    lines.append("")
    lines.append(f"## Overall: {verdict(overall)}")
    lines.append("")
    text = "\n".join(lines) + "\n"
    out_path.write_text(text)
    print(text)
    print(f"wrote {out_path}")
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
