# TUNE_PLAN v5 (written before any run on tuning seeds 400-429)

Written 2026-11-28 ET by Link (executor). Rules: `/workspace/link/tbs_v5_prereg_draft_frozen_r3/PREREG_v5_DRAFT_r3.md`
(sha256 e7cc87650f1a826aee85fde2b13c62feef9cf06e4688925beeae3d25aec77228; MANIFEST OVERALL
948f4f37eb1760859aaddac277ff7ec6663eb770ee9a3aedb98a19b8ca39dc8c). Bars, seeds, grid, salts and
aggregation come from that file and are not changed here.

## Scope
- Seeds: tuning 400-429 only. Gate seeds 500-529 are not defined in this tree; `settings.check_seed`
  raises on them. Mock comparator only; no network, no push, no stamp.
- Grid: n in {16, 64, 256} x p in {0, 0.05, 0.10, 0.20}; every method on every cell.
- Seeding: input shuffle Random(seed); sort methods `make_noisy_cmp(p, Random(seed+202))`; raw QS
  `make_noisy_cmp(p, Random(seed+101))`; p=0 consistent. batch_reask listwise noise Random(seed+303)
  (v2.1 adjacent-swap model, labeled separately).

## Development disclosure (before this plan)
Code was developed and smoke-checked only on the discarded smoke seed 898 (PREREG r3) and on fixed
unit-test inputs. On seed 898 (n=256, p=0.10, single seed) the A-type design gave roughly 2.64x raw QS
and Kendall 0.0064; that observation shaped the candidate list below. No tuning seed was run before
this plan was hashed.

## Scored-eligible candidates (all: noise-adaptive audit, core triggers 1-3 in force, repair/revocation)
Common: probe=8 doubled decisions, then one ask per decision with every spot_every-th decision
doubled while clean; first disagreement -> noisy mode for good + retro-audit of single-ask edges;
noisy-mode vote rule with budget sort_k; adjacent audit (one ask per new adjacency, skipped if the
run stayed clean) with path repair (majority <= k_max), reversal, weakest-edge revocation
(key: margin asc, asks asc, most recent first), re-sort after changes, at most n rounds;
acyclicity RuntimeError.

| id | rule | k_max | sort_k | repair_mode | resort | probe | spot_every |
|---|---|---|---|---|---|---|---|
| A_aa_e5_cont_bins | escalate | 5 | 5 | continue | binsert | 8 | 4 |
| B_aa_e5_cont_merge | escalate | 5 | 5 | continue | merge | 8 | 4 |
| C_aa_e5_fresh_bins | escalate | 5 | 5 | fresh | binsert | 8 | 4 |
| D_aa_e53_cont_bins | escalate | 5 | 3 | continue | binsert | 8 | 4 |
| E_aa_m5_cont_bins | majority | 5 | 5 | continue | binsert | 8 | 4 |
| F_aa_e75_cont_bins | escalate | 7 | 5 | continue | binsert | 8 | 4 |

Small sweep (spot_every only): A_s8 = A with spot_every=8; D_s8 = D with spot_every=8.
Total 8 v5 configs. No other configs will be run on 400-429 for selection.

## Reported-only baselines (never primary)
quicksort_raw (v4 baseline.py, sha256 978dccf3...0b90), majority_k5 and escalate_k5_v4 (v4 sort.py,
byte-identical copy), batch_reask_v21_REPORTED_ONLY (byte-identical copy of v2.1 code, merge-head fix,
no verify, method_calls = pairwise + listwise).

## Metrics and bars (from PREREG r3, unchanged)
Per candidate: S1 exact-rate 1.00 at p=0 for n=16/64/256; C1 mean(calls/raw QS) <= 1.50 at p=0 for
each n; C2 mean Kendall distance <= 0.0166 at n=256, p=0.10; C3 mean(calls/raw QS) <= 2.50 at n=256,
p=0.10. Arithmetic mean over 30 seeds of per-seed values, unrounded. Non-permutation output: exact 0,
Kendall 1.0. Median and max reported only.

## Selection rule (fixed now)
1. Qualifying = meets S1, C1 (all three n), C2 and C3 on tuning means.
2. If several qualify: pick the one with the largest minimum relative margin over C1(16), C1(64),
   C1(256), C2, C3, where margin = (bar - value)/bar. Tie: fewer mean calls at n=256, p=0.10, then
   the earlier id in the table.
3. If none qualifies: report "none qualifies". No bar change, no extra configs. The nearest config
   may be named as information only; whether to lock any method and run the gate is Blam's call.

## Code hashes at plan time
978dccf3688feb4fd9c9359b2c3f516d821131b13384e1d80602fd492c6f0b90  baseline.py
06f53c184ea55265601874cfd2b375796f6d7e44df8c61b186f28d65bab6e609  candidates.py
a01472fba43852411300f2ce0c17d84e815a8029c3b5e17c4cd04c4df2b5cc1f  metrics_v5.py
25ae531796142bbe12b179986a1cffd484742431083c4dfdfc803b17143e0bbb  mocks.py
d4fd7f2bd9a9f0be7655cb59f17869622dbf682404e45a8625287c07ce687552  preference_graph.py
f0edce3e8b6972281adb9d163a8c0f08cd50db98708d2ccee424de9cefccec54  run_tune.py
243ca285a22e5080e489b08b3a612104467d5e95f94f7158722e928163ea5bd2  batch_reask_v21_runner.py
41e2063aaf1cc8f22f82b2903366b51f792520ea4afbed5a95d80c357740b53b  settings.py
2f8005acd5ad96bcdf9e3205e78bb1d328cf105a619c341fa1c97ba9a222f3ed  sort.py
ba1e02ab9e38c2c1636006f7b92894604ac4fc5552cd559c0f7a790ba2e8f39f  sort_v5.py
6d7fb369c18ee362f67a6dbe6396ecd43b9a9dc02c306e2eb0918ba1eeac2c21  vote.py
b04aacbb5d8e4983e46880e614c0bb34ad148cb934abe6de8685a90de84c9b3d  test_v5.py

Python 3.13.5
