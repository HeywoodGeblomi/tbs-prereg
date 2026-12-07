"""v5 gate runner. Confirmatory (gate) seeds 500-529. Primary: D_aa_e53_cont_bins.

Local file only. Nothing here is a stamp, a push, or a gate authorization.

Usage
  python3 gate_run_v5.py --reproduce-tuning OUTDIR
      Runs seeds 400-429 only (never 500-529) and checks that every per-seed
      value for every method matches tune_rows_v5.json exactly.
  python3 gate_run_v5.py --gate OUTDIR
      Runs the confirmatory seeds 500-529. Only after the pre-start steps in
      PREREG_v5.md (lock, OTS stamp with confirmed Bitcoin attestation,
      public push, Test-E check) and Blam's explicit yes.

Before ANY seed is touched, the runner verifies (hard RuntimeError on failure):
  1. sha256(PREREG_v5.md) == the PREREG_V5_SHA256 pinned in LOCK_v5.txt.
  2. sha256(this file)    == the "Gate runner sha256" line inside PREREG_v5.md.
  3. sha256 of every code file listed in the PREREG_v5.md code-hash table
     equals the listed value.
  4. The primary config in candidates.py equals PRIMARY_CONFIG below, and its
     canonical JSON sha256 equals the "Primary config sha256" line in
     PREREG_v5.md.
Bars are hardcoded below exactly as in PREREG_v5_DRAFT_r3 / PREREG_v5.md.
Scored aggregation: arithmetic mean of the 30 per-seed values, unrounded.
Mock comparator only; no network, no paid calls.
"""

from __future__ import annotations

import hashlib
import json
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

PREREG_FILE = "PREREG_v5.md"
# The PREREG_v5.md hash cannot be pinned inside this file: PREREG_v5.md lists this
# file's hash, so a circular dependency would result. It is pinned in the separate
# lock record LOCK_v5.txt ("PREREG_V5_SHA256=<hex>"), which is the file to stamp.
LOCK_FILE = "LOCK_v5.txt"


def pinned_prereg_sha256():
    p = HERE / LOCK_FILE
    if not p.exists():
        raise RuntimeError(f"{LOCK_FILE} not found; refusing to run")
    vals = [ln.split("=", 1)[1].strip() for ln in p.read_text().splitlines()
            if ln.startswith("PREREG_V5_SHA256=")]
    if len(vals) != 1:
        raise RuntimeError(f"expected exactly one PREREG_V5_SHA256= line in {LOCK_FILE}; refusing")
    return vals[0]

PRIMARY_NAME = "D_aa_e53_cont_bins"
PRIMARY_CONFIG = {
    "audit": True,
    "k_max": 5,
    "probe": 8,
    "repair_mode": "continue",
    "resort_algo": "binsert",
    "rule": "escalate",
    "sort_k": 3,
    "spot_every": 4,
}

GATE_SEEDS = tuple(range(500, 530))   # confirmatory seeds 500-529 inclusive
TUNE_SEEDS = tuple(range(400, 430))   # reproduction check only
N_LIST = (16, 64, 256)
P_LIST = (0.0, 0.05, 0.10, 0.20)

# Bars (unchanged from r3). Pass on the unrounded mean.
S1_EXACT = 1.0
C1_CAP = 1.50
C2_CAP = 0.0166
C3_CAP = 2.50

CODE_FILES = ("baseline.py", "mocks.py", "sort.py", "vote.py", "sort_v5.py",
              "candidates.py", "metrics_v5.py", "settings.py", "batch_reask_v21_gate_runner.py")

REPORTED_ONLY_BASELINES = ("majority_k5", "escalate_k5_v4")
BATCH_REASK = "batch_reask_v21_REPORTED_ONLY"

DIAG = ("disagreements", "conflicts", "cycles", "revocations", "reversals",
        "repair_rounds", "leftover_conflicts", "false_alarms", "resorts", "clean")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def config_sha256(cfg: dict) -> str:
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _prereg_lines():
    p = HERE / PREREG_FILE
    if not p.exists():
        raise RuntimeError(f"{PREREG_FILE} not found; refusing to run")
    return p, p.read_text().splitlines()


def _find_value(lines, prefix):
    vals = [ln.split(":", 1)[1].strip().strip("`") for ln in lines if ln.strip().startswith(prefix)]
    if len(vals) != 1:
        raise RuntimeError(f"expected exactly one '{prefix}' line in {PREREG_FILE}, found {len(vals)}")
    return vals[0]


def verify_integrity(expected_prereg_sha256=None):
    """Refuse unless PREREG_v5.md, this runner, code files and config all match."""
    expected = pinned_prereg_sha256() if expected_prereg_sha256 is None else expected_prereg_sha256
    if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise RuntimeError("pinned PREREG_v5 sha256 is not set; refusing to run")
    p, lines = _prereg_lines()
    actual = sha256_file(p)
    if actual != expected:
        raise RuntimeError(f"{PREREG_FILE} sha256 {actual} != pinned {expected}; refusing to run")
    lock_listed = None
    for ln in (HERE / LOCK_FILE).read_text().splitlines():
        parts = ln.split()
        if len(parts) == 2 and parts[1] == Path(__file__).resolve().name and len(parts[0]) == 64:
            lock_listed = parts[0]
    listed_runner = _find_value(lines, "- Gate runner sha256:")
    me = sha256_file(Path(__file__).resolve())
    if me != listed_runner:
        raise RuntimeError(f"gate runner sha256 {me} != listed in {PREREG_FILE} {listed_runner}; refusing")
    if lock_listed is None or lock_listed != me:
        raise RuntimeError(f"gate runner sha256 {me} not matched in {LOCK_FILE}; refusing")
    for name in CODE_FILES:
        ok = any(ln.split() == [sha256_file(HERE / name), name]
                 for ln in (HERE / LOCK_FILE).read_text().splitlines())
        if not ok:
            raise RuntimeError(f"{name} hash not matched in {LOCK_FILE}; refusing")
    checked = {}
    for name in CODE_FILES:
        listed = None
        for ln in lines:
            cells = [c.strip().strip("`") for c in ln.split("|")]
            if len(cells) >= 4 and cells[1] == name and len(cells[2]) == 64:
                listed = cells[2]
                break
        if listed is None:
            raise RuntimeError(f"code hash for {name} not listed in {PREREG_FILE}; refusing")
        got = sha256_file(HERE / name)
        if got != listed:
            raise RuntimeError(f"{name} sha256 {got} != listed {listed}; refusing")
        checked[name] = got
    from candidates import ALL_V5
    if ALL_V5.get(PRIMARY_NAME) != PRIMARY_CONFIG:
        raise RuntimeError("candidates.py primary config differs from the runner's PRIMARY_CONFIG; refusing")
    listed_cfg = _find_value(lines, "- Primary config sha256:")
    if config_sha256(PRIMARY_CONFIG) != listed_cfg:
        raise RuntimeError("primary config sha256 differs from the one in PREREG_v5.md; refusing")
    return {"prereg": actual, "runner": me, "code": checked, "config": listed_cfg}


def run_seeds(seeds):
    from baseline import majority_cmp, quicksort_cmp, quicksort_raw, shuffled
    from candidates import ALL_V5, method_calls, run_baseline
    from metrics_v5 import score
    from sort_v5 import adaptive_audit_sort

    seeds = tuple(seeds)
    is_gate = set(seeds) <= set(GATE_SEEDS)
    is_tune = set(seeds) <= set(TUNE_SEEDS)
    if not (is_gate or is_tune) or len(seeds) != 30:
        raise RuntimeError("seeds must be exactly 400-429 or 500-529")
    rows = []
    for n in N_LIST:
        for p in P_LIST:
            for seed in seeds:
                items = shuffled(n, seed)
                qo, qc = quicksort_raw(items, quicksort_cmp(p, seed))
                sc = score(qo, n)
                rows.append(dict(n=n, p=p, seed=seed, method="quicksort_raw", calls=qc,
                                 qs_calls=qc, ratio=1.0, kd=sc["kd"], exact=sc["exact"]))
                for name in REPORTED_ONLY_BASELINES:
                    o, c = run_baseline(name, items, majority_cmp(p, seed))
                    sc = score(o, n)
                    rows.append(dict(n=n, p=p, seed=seed, method=name, calls=c,
                                     qs_calls=qc, ratio=c / qc, kd=sc["kd"], exact=sc["exact"]))
                # primary first, then the other v5 configs as reported-only
                order = [PRIMARY_NAME] + [k for k in ALL_V5 if k != PRIMARY_NAME]
                for name in order:
                    params = PRIMARY_CONFIG if name == PRIMARY_NAME else ALL_V5[name]
                    o, st = adaptive_audit_sort(items, majority_cmp(p, seed), **params)
                    sc = score(o, n)
                    c = method_calls(st.calls, 0)
                    r = dict(n=n, p=p, seed=seed, method=name, calls=c, qs_calls=qc,
                             ratio=c / qc, kd=sc["kd"], exact=sc["exact"])
                    d = st.as_dict()
                    r.update({k: d[k] for k in DIAG})
                    rows.append(r)
    br = subprocess.run([sys.executable, str(HERE / "batch_reask_v21_gate_runner.py")] +
                        (["--seeds", "gate"] if is_gate else ["--seeds", "tune"]),
                        cwd=str(HERE / "v21_copy"), capture_output=True, text=True, check=True)
    qs_by = {(r["n"], r["p"], r["seed"]): r["qs_calls"] for r in rows if r["method"] == "quicksort_raw"}
    for b in json.loads(br.stdout):
        if b["seed"] not in seeds:
            raise RuntimeError("batch_reask returned a seed outside the requested set")
        sc = score(b["out"], b["n"])
        qc = qs_by[(b["n"], b["p"], b["seed"])]
        c = method_calls(b["pairwise"], b["listwise"])
        rows.append(dict(n=b["n"], p=b["p"], seed=b["seed"], method=BATCH_REASK,
                         calls=c, pairwise=b["pairwise"], listwise=b["listwise"], qs_calls=qc,
                         ratio=c / qc, kd=sc["kd"], exact=sc["exact"]))
    if sorted({r["seed"] for r in rows}) != sorted(seeds):
        raise RuntimeError("unexpected seeds in rows")
    return rows


def cell(rows, m, n, p):
    s = [r for r in rows if r["method"] == m and r["n"] == n and r["p"] == p]
    if len(s) != 30:
        raise RuntimeError(f"cell {m} n={n} p={p} has {len(s)} seeds, expected 30")
    return s


def evaluate_primary(rows):
    m = PRIMARY_NAME
    res = []
    s1 = [sum(1 for r in cell(rows, m, n, 0.0) if r["exact"]) / 30 for n in N_LIST]
    res.append(("S1_exact_p0", all(x == S1_EXACT for x in s1),
                "exact " + " / ".join(repr(x) for x in s1)))
    c1 = [statistics.fmean([r["ratio"] for r in cell(rows, m, n, 0.0)]) for n in N_LIST]
    res.append(("C1_cost_p0", all(x <= C1_CAP for x in c1),
                "mean calls/rawQS " + " / ".join(repr(x) for x in c1) + f" (cap {C1_CAP})"))
    s = cell(rows, m, 256, 0.10)
    c2 = statistics.fmean([r["kd"] for r in s])
    res.append(("C2_acc_p10", c2 <= C2_CAP, f"mean Kendall {c2!r} (cap {C2_CAP})"))
    c3 = statistics.fmean([r["ratio"] for r in s])
    res.append(("C3_cost_p10", c3 <= C3_CAP, f"mean calls/rawQS {c3!r} (cap {C3_CAP})"))
    return res, all(ok for _, ok, _ in res)


def methods_in(rows):
    out = []
    for r in rows:
        if r["method"] not in out:
            out.append(r["method"])
    return out


def render(rows, checks, overall, seed_label, integ):
    L = [f"# TBS v5 results ({seed_label})", "",
         f"Primary (scored): {PRIMARY_NAME}. All other methods are reported only.",
         f"PREREG_v5.md sha256 {integ['prereg']}; gate runner sha256 {integ['runner']}.",
         "Scored aggregation: arithmetic mean of 30 per-seed values, unrounded. Median/max reported only.",
         "", "## PASS/FAIL (primary only)", ""]
    for cid, ok, detail in checks:
        L.append(f"- {'PASS' if ok else 'FAIL'} {cid}: {detail}")
    L += ["", f"## Overall: {'PASS' if overall else 'FAIL'}", "",
          "## Full grid, means (reported; scored cells are S1/C1 at p=0, C2/C3 at n=256 p=0.10 for the primary)", "",
          "| n | p | method | exact rate | mean KD | mean calls | mean calls/rawQS | median calls/rawQS | max calls/rawQS | median KD | max KD |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    ms = methods_in(rows)
    for n in N_LIST:
        for p in P_LIST:
            for m in ms:
                s = cell(rows, m, n, p)
                ra = [r["ratio"] for r in s]
                kd = [r["kd"] for r in s]
                tag = " (PRIMARY)" if m == PRIMARY_NAME else ""
                L.append(f"| {n} | {p:.2f} | {m}{tag} | {sum(r['exact'] for r in s)/30:.2f} | "
                         f"{statistics.fmean(kd):.5f} | {statistics.fmean([r['calls'] for r in s]):.1f} | "
                         f"{statistics.fmean(ra):.4f} | {statistics.median(ra):.4f} | {max(ra):.4f} | "
                         f"{statistics.median(kd):.5f} | {max(kd):.5f} |")
    L += ["", "Audit diagnostics for the primary at n=256, p=0.10 (means):"]
    s = cell(rows, PRIMARY_NAME, 256, 0.10)
    L.append(", ".join(f"{k}={statistics.fmean([float(r[k]) for r in s]):.2f}" for k in DIAG))
    L.append("")
    return "\n".join(L)


def reproduce_tuning(outdir: Path, integ):
    rows = run_seeds(TUNE_SEEDS)
    ref = json.load(open(HERE / "tune_rows_v5.json"))["rows"]
    key = lambda r: (r["n"], r["p"], r["seed"], r["method"])
    refd = {key(r): r for r in ref}
    mism = 0
    fields = ("calls", "qs_calls", "ratio", "kd", "exact") + DIAG
    for r in rows:
        q = refd.get(key(r))
        if q is None:
            mism += 1
            continue
        for f in fields:
            if f in q and r.get(f) != q[f]:
                mism += 1
                print("MISMATCH", key(r), f, r.get(f), q[f])
    checks, overall = evaluate_primary(rows)
    txt = render(rows, checks, overall, "reproduction on tuning seeds 400-429; NOT the gate", integ)
    txt += f"\nPer-seed comparison with tune_rows_v5.json: {len(rows)} rows compared, {mism} mismatches.\n"
    (outdir / "REPRO_TUNING_v5.md").write_text(txt)
    print(txt)
    return 0 if mism == 0 else 1


def main(argv):
    if len(argv) != 3 or argv[1] not in ("--gate", "--reproduce-tuning"):
        print(__doc__)
        return 2
    integ = verify_integrity()  # before any seed is touched
    outdir = Path(argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    if argv[1] == "--reproduce-tuning":
        return reproduce_tuning(outdir, integ)
    rows = run_seeds(GATE_SEEDS)
    checks, overall = evaluate_primary(rows)
    (outdir / "GATE_RESULTS_v5.json").write_text(json.dumps({"seeds": list(GATE_SEEDS), "rows": rows}))
    (outdir / "GATE_RESULTS_v5.md").write_text(render(rows, checks, overall, "gate seeds 500-529", integ))
    print(render(rows, checks, overall, "gate seeds 500-529", integ))
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
