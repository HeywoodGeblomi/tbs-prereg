# CHANGELOG tbs_v5_tune

## 2026-12-07 ET - v5 lock prep (local only)

- Blam chose the primary in his own words at 2:34 PM ET: "D. (my choice, final, because honesty is our saving grace.)" Primary = D_aa_e53_cont_bins (sort_k=3; A uses sort_k=5).
- Added PREREG_v5.md: names D, records Blam's quote and time, copies the frozen r3 rules verbatim (lines 21-479 of PREREG_v5_DRAFT_r3.md, sha256 e7cc8765...c77228), fills the lock list with D's exact config, gives the tuning record and honest caveats, and lists the gate runner hash and code hashes. Bars unchanged. Write-protected (444).
- Added gate_run_v5.py: confirmatory runner for seeds 500-529 (`--gate`), plus `--reproduce-tuning` for 400-429. Scores only D; all other methods reported only. Refuses before any seed unless PREREG_v5.md matches the pin in LOCK_v5.txt, and the runner, code files and primary config match what PREREG_v5.md and LOCK_v5.txt list. Write-protected (444). Not run on 500-529.
- Added batch_reask_v21_gate_runner.py (reported-only batch_reask with an explicit tune/gate seed-set argument; the earlier batch_reask_v21_runner.py is unchanged).
- Added LOCK_v5.txt: local lock record pinning PREREG_v5.md, the runner and code hashes. Not stamped, not pushed.
- Added selfcheck/ (reproduction report and self-check summary) and this CHANGELOG.
- No OTS stamp, Bitcoin step, GitHub push or other external action. Frozen folders tbs_proto_v4 and tbs_v5_prereg_draft_frozen_r3 untouched.
