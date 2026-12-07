"""v5 tuning run on seeds 400-429 ONLY. Mock comparator; no network.

Usage: python3 run_tune.py OUTDIR
"""
import json
import statistics
import subprocess
import sys
import time

from baseline import majority_cmp, quicksort_cmp, quicksort_raw, shuffled
from candidates import ALL_V5, BASELINES, method_calls, run_baseline
from metrics_v5 import score
from settings import N_LIST, P_LIST, TUNE_SEEDS, check_seed
from sort_v5 import adaptive_audit_sort

DIAG = ("disagreements", "conflicts", "cycles", "revocations", "reversals",
        "repair_rounds", "leftover_conflicts", "false_alarms", "resorts", "clean")


def main(outdir):
    rows = []
    t0 = time.time()
    for n in N_LIST:
        for p in P_LIST:
            for seed in TUNE_SEEDS:
                check_seed(seed)
                items = shuffled(n, seed)
                qo, qc = quicksort_raw(items, quicksort_cmp(p, seed))
                sc = score(qo, n)
                rows.append(dict(n=n, p=p, seed=seed, method="quicksort_raw", calls=qc,
                                 qs_calls=qc, ratio=1.0, kd=sc["kd"], exact=sc["exact"]))
                for name in BASELINES:
                    o, c = run_baseline(name, items, majority_cmp(p, seed))
                    sc = score(o, n)
                    rows.append(dict(n=n, p=p, seed=seed, method=name, calls=c,
                                     qs_calls=qc, ratio=c / qc, kd=sc["kd"], exact=sc["exact"]))
                for name, params in ALL_V5.items():
                    o, st = adaptive_audit_sort(items, majority_cmp(p, seed), **params)
                    sc = score(o, n)
                    c = method_calls(st.calls, 0)
                    r = dict(n=n, p=p, seed=seed, method=name, calls=c, qs_calls=qc,
                             ratio=c / qc, kd=sc["kd"], exact=sc["exact"])
                    d = st.as_dict()
                    r.update({k: d[k] for k in DIAG})
                    rows.append(r)
    # batch_reask, reported only, separate process (v2.1 module names)
    br = subprocess.run([sys.executable, "../batch_reask_v21_runner.py"], cwd="v21_copy",
                        capture_output=True, text=True, check=True)
    qs_by = {(r["n"], r["p"], r["seed"]): r["qs_calls"] for r in rows if r["method"] == "quicksort_raw"}
    for b in json.loads(br.stdout):
        check_seed(b["seed"])
        sc = score(b["out"], b["n"])
        qc = qs_by[(b["n"], b["p"], b["seed"])]
        c = method_calls(b["pairwise"], b["listwise"])
        rows.append(dict(n=b["n"], p=b["p"], seed=b["seed"], method="batch_reask_v21_REPORTED_ONLY",
                         calls=c, pairwise=b["pairwise"], listwise=b["listwise"], qs_calls=qc,
                         ratio=c / qc, kd=sc["kd"], exact=sc["exact"]))
    seeds_seen = sorted({r["seed"] for r in rows})
    assert_ok = seeds_seen == list(TUNE_SEEDS)
    if not assert_ok:
        raise RuntimeError(f"unexpected seeds {seeds_seen}")
    with open(f"{outdir}/tune_rows_v5.json", "w") as f:
        json.dump({"seeds": seeds_seen, "elapsed_s": time.time() - t0, "rows": rows}, f)
    print("rows", len(rows), "seeds", seeds_seen[0], "-", seeds_seen[-1], "elapsed", round(time.time() - t0, 1))


if __name__ == "__main__":
    main(sys.argv[1])
