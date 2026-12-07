"""Build TUNE_RESULTS_v5.md from tune_rows_v5.json (no new runs)."""
import json
import statistics as st

from candidates import ALL_V5, CANDIDATES, SWEEP

D = json.load(open("tune_rows_v5.json"))
rows = D["rows"]
assert D["seeds"] == list(range(400, 430))
METHODS = ["quicksort_raw", "majority_k5", "escalate_k5_v4", "batch_reask_v21_REPORTED_ONLY"] + list(ALL_V5)
N, P = (16, 64, 256), (0.0, 0.05, 0.10, 0.20)


def cell(m, n, p):
    s = [r for r in rows if r["method"] == m and r["n"] == n and r["p"] == p]
    assert len(s) == 30, (m, n, p, len(s))
    return s


def agg(m, n, p):
    s = cell(m, n, p)
    ra = [r["ratio"] for r in s]
    kd = [r["kd"] for r in s]
    return dict(exact=sum(r["exact"] for r in s) / 30, rmean=st.fmean(ra), rmed=st.median(ra), rmax=max(ra),
                kmean=st.fmean(kd), kmed=st.median(kd), kmax=max(kd), calls=st.fmean([r["calls"] for r in s]),
                s=s)


BARS = dict(C1=1.50, C2=0.0166, C3=2.50)
out = ["# TUNE_RESULTS_v5 (tuning seeds 400-429 only)", "",
       f"Source rows: tune_rows_v5.json ({len(rows)} rows). Plan: TUNE_PLAN.md (sha256 in TUNE_LOG.md).",
       "Scored aggregation = arithmetic mean of 30 per-seed values, unrounded. Median and max are reported only.",
       "Bars (PREREG r3): S1 exact 1.00 at p=0 all n; C1 mean calls/rawQS <= 1.50 at p=0 each n; "
       "C2 mean Kendall <= 0.0166 at n=256 p=0.10; C3 mean calls/rawQS <= 2.50 at n=256 p=0.10.", ""]
out += ["## Scored-bar table (means; PASS/FAIL on unrounded means)", "",
        "| method | S1 (exact p=0, 16/64/256) | C1 n=16 | C1 n=64 | C1 n=256 | C2 KD n=256 p=.10 | C3 n=256 p=.10 | all four |",
        "|---|---|---|---|---|---|---|---|"]
summary = {}
for m in METHODS:
    s1 = [agg(m, n, 0.0)["exact"] for n in N]
    c1 = [agg(m, n, 0.0)["rmean"] for n in N]
    a = agg(m, 256, 0.10)
    c2, c3 = a["kmean"], a["rmean"]
    ok = dict(S1=all(x == 1.0 for x in s1), C1=all(x <= BARS["C1"] for x in c1), C2=c2 <= BARS["C2"], C3=c3 <= BARS["C3"])
    allok = all(ok.values())
    summary[m] = dict(s1=s1, c1=c1, c2=c2, c3=c3, ok=ok, all=allok)
    tag = "" if m in ALL_V5 else " (reported only)"
    pf = lambda b: "PASS" if b else "FAIL"
    out.append(f"| {m}{tag} | {'/'.join(f'{x:.2f}' for x in s1)} {pf(ok['S1'])} | "
               + " | ".join(f"{x:.4f}" for x in c1) + f" {pf(ok['C1'])} | {c2:.5f} {pf(ok['C2'])} | {c3:.4f} {pf(ok['C3'])} | "
               + ("**YES**" if allok else "no") + " |")
out.append("")
out += ["## Reported-only spread for the scored cells (median / max over 30 seeds)", "",
        "| method | C1 n=16 med/max | C1 n=64 med/max | C1 n=256 med/max | C2 KD med/max | C3 med/max |",
        "|---|---|---|---|---|---|"]
for m in METHODS:
    parts = []
    for n in N:
        a = agg(m, n, 0.0)
        parts.append(f"{a['rmed']:.4f} / {a['rmax']:.4f}")
    a = agg(m, 256, 0.10)
    parts.append(f"{a['kmed']:.5f} / {a['kmax']:.5f}")
    parts.append(f"{a['rmed']:.4f} / {a['rmax']:.4f}")
    out.append(f"| {m} | " + " | ".join(parts) + " |")
out.append("")
out += ["## Full grid (reported; means; not scored except the cells above)", "",
        "| n | p | method | exact rate | mean KD | mean calls | mean calls/rawQS |", "|---|---|---|---|---|---|---|"]
for n in N:
    for p in P:
        for m in METHODS:
            a = agg(m, n, p)
            out.append(f"| {n} | {p:.2f} | {m} | {a['exact']:.2f} | {a['kmean']:.5f} | {a['calls']:.1f} | {a['rmean']:.4f} |")
out.append("")
out += ["## Audit diagnostics at n=256, p=0.10 (means per seed, v5 configs)", "",
        "| method | disagreements | conflicts | cycles | reversals | revocations | false alarms | repair rounds | leftover conflicts | resorts | clean runs |",
        "|---|---|---|---|---|---|---|---|---|---|---|"]
for m in ALL_V5:
    s = cell(m, 256, 0.10)
    f = lambda k: st.fmean([r[k] for r in s])
    out.append(f"| {m} | {f('disagreements'):.1f} | {f('conflicts'):.1f} | {f('cycles'):.1f} | {f('reversals'):.1f} | "
               f"{f('revocations'):.1f} | {f('false_alarms'):.1f} | {f('repair_rounds'):.1f} | {f('leftover_conflicts'):.2f} | "
               f"{f('resorts'):.1f} | {sum(r['clean'] for r in s)}/30 |")
out.append("")
# small-n noise detection miss (reported)
out += ["## Noise-detection misses (runs that stayed clean at p>0; reported)", ""]
for m in ALL_V5:
    parts = []
    for n in N:
        for p in P[1:]:
            c = sum(r["clean"] for r in cell(m, n, p))
            if c:
                parts.append(f"n={n} p={p:.2f}: {c}/30")
    out.append(f"- {m}: " + (", ".join(parts) if parts else "none"))
out.append("")
# selection
qual = [m for m in ALL_V5 if summary[m]["all"]]
out += ["## Selection (rule fixed in TUNE_PLAN.md)", ""]
if not qual:
    out.append("**None qualifies.** No pre-listed v5 config meets S1, C1 (all n), C2 and C3 on tuning seeds 400-429. "
               "Bars are not changed and no further configs were run.")
    # nearest, information only: smallest max relative overshoot
    def over(m):
        s = summary[m]
        vals = [(x - 1.5) / 1.5 for x in s["c1"]] + [(s["c2"] - 0.0166) / 0.0166, (s["c3"] - 2.5) / 2.5]
        return max(vals) if s["ok"]["S1"] else 9e9
    near = min(ALL_V5, key=over)
    out.append(f"Nearest (information only, not a proposal): {near}, worst relative overshoot {over(near)*100:.1f}%.")
else:
    def margin(m):
        s = summary[m]
        return min([(1.5 - x) / 1.5 for x in s["c1"]] + [(0.0166 - s["c2"]) / 0.0166, (2.5 - s["c3"]) / 2.5])
    order = sorted(qual, key=lambda m: (-margin(m), summary[m]["c3"], list(ALL_V5).index(m)))
    for m in order:
        out.append(f"- {m}: min relative margin {margin(m)*100:.2f}%")
    out.append(f"\n**Proposed primary: {order[0]}** (largest minimum relative margin).")
out.append("")
open("TUNE_RESULTS_v5.md", "w").write("\n".join(out))
json.dump({m: {k: v for k, v in summary[m].items()} for m in METHODS}, open("tune_summary_v5.json", "w"), indent=1)
print("\n".join(out[:20]))
print("qualifying:", qual)
