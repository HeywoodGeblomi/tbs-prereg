"""v4 tuning runner. Seeds 100-129 only. Does not run the gate seeds.

Writes TUNE_RESULTS.md to a path argument. No LLM or network calls.
"""

from __future__ import annotations

import argparse
import datetime
import tempfile
from pathlib import Path

from run_grid import VARIANTS, agg, render_grid_table, run_grid
from settings import N_LIST, P_LIST, TUNE_SEEDS


def default_output_path():
    return Path(tempfile.gettempdir()) / "tbs_proto_v4_TUNE_RESULTS.md"


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description="v4 tuning runner, seeds 100-129 only. No LLM calls. No gate seeds."
    )
    p.add_argument(
        "output",
        nargs="?",
        default=str(default_output_path()),
        help="Writable output path. Default is under the system temp directory.",
    )
    return p.parse_args(argv)


def main(argv=None):
    if set(TUNE_SEEDS) & set(range(300, 330)):
        raise RuntimeError("tune_run must not include gate seeds 300-329")
    args = parse_args(argv)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = run_grid(TUNE_SEEDS, variants=VARIANTS)
    generated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S ET")
    lines = [
        "# tbs_proto_v4 tuning results",
        "",
        f"Generated: {generated_at}",
        "Tuning only. Seeds 100-129. Gate seeds 300-329 were not used.",
        f"Grid: n={list(N_LIST)}, p={list(P_LIST)}, "
        f"seeds={TUNE_SEEDS[0]}-{TUNE_SEEDS[-1]} ({len(TUNE_SEEDS)} seeds).",
        "Seeding follows v3 bench.py: shuffle with Random(seed); "
        "majority/escalate noise salt 202; raw quicksort noise salt 101.",
        "No LLM or paid API calls were made.",
        "",
        render_grid_table(
            rows, VARIANTS, N_LIST, P_LIST, "Cell means, tuning seeds 100-129"
        ),
        "## Headline slices",
        "",
    ]
    for n, p in ((256, 0.0), (256, 0.05), (256, 0.10), (256, 0.20)):
        lines.append(f"### n={n}, p={p:.2f}")
        lines.append("")
        lines.append("| method | exact_rate | mean Kendall dist | calls / raw QS |")
        lines.append("| --- | ---: | ---: | ---: |")
        for method in ("quicksort_raw",) + VARIANTS:
            a = agg(rows, n, p, method)
            lines.append(
                f"| {method} | {a['exact_rate']:.2f} | {a['mean_dist']:.4f} "
                f"| {a['mean_rel_qs']:.3f} |"
            )
        lines.append("")
    text = "\n".join(lines) + "\n"
    out_path.write_text(text)
    print(text)
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
