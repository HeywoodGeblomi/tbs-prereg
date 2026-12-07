"""Reported-only batch_reask (v2.1 merge-head fix). Copy of batch_reask_v21_runner.py
logic with an explicit seed-set argument: --seeds tune (400-429) or --seeds gate (500-529).

Run with cwd = v21_copy (byte-identical copy of tbs_proto_v2_1 code).
Prints JSON rows: n, p, seed, variant, pairwise, listwise, out.
Listwise noise (adjacent-swap model, salt 303) is a different noise model
from pairwise flips and stays labeled separately.
"""
import json
import sys

sys.path.insert(0, ".")
from bench import _shuffled, run_batch_reask  # noqa: E402

if len(sys.argv) != 3 or sys.argv[1] != "--seeds" or sys.argv[2] not in ("tune", "gate"):
    raise SystemExit("usage: batch_reask_v21_gate_runner.py --seeds tune|gate")
SEEDS = tuple(range(400, 430)) if sys.argv[2] == "tune" else tuple(range(500, 530))

N_LIST = (16, 64, 256)
P_LIST = (0.0, 0.05, 0.10, 0.20)

rows = []
for n in N_LIST:
    for p in P_LIST:
        for seed in SEEDS:
            items = _shuffled(n, seed)
            import bench
            orig = bench._metrics
            cap = {}

            def grab(out, pw, lw, note="", extra=None):
                cap["out"] = list(out)
                cap["pw"] = pw
                cap["lw"] = lw
                return orig(out, pw, lw, note, extra)

            bench._metrics = grab
            run_batch_reask(items, p, seed, verify=False, weighted=False)
            bench._metrics = orig
            rows.append(dict(n=n, p=p, seed=seed, variant="batch_reask",
                             pairwise=cap["pw"], listwise=cap["lw"], out=cap["out"]))
json.dump(rows, sys.stdout)
