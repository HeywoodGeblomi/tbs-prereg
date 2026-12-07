# Self-checks for v5 lock prep (local, 2026-12-07 ET)

All mismatch tests ran on a scratch copy in /tmp/v5chk; the real folder was not modified.

1. Integrity, untouched copy: OK (PREREG 1d74b8dab97d..., runner 36367fbe30fd...).
2. PREREG_v5.md changed by one character: REFUSED (PREREG hash != pinned in LOCK_v5.txt).
3. LOCK_v5.txt PREREG_V5_SHA256 pin changed: REFUSED.
4. LOCK_v5.txt missing: REFUSED.
5. sort_v5.py changed: REFUSED (code hash not matched in LOCK_v5.txt).
6. gate_run_v5.py changed: REFUSED (runner hash != listed in PREREG_v5.md).
7. candidates.py D config changed to sort_k=5: REFUSED.
8. CLI `--gate` on a copy with PREREG tampered: REFUSED before run_seeds (run_seeds call count 0); no output directory created.

Tuning reproduction: `python3 gate_run_v5.py --reproduce-tuning <outdir>` on seeds 400-429 only.
4320 rows compared with tune_rows_v5.json, 0 mismatches (per-seed calls, qs_calls, ratio, kd, exact, audit diagnostics).
D on 400-429: S1 1.0/1.0/1.0; C1 1.2515211295352757 / 1.0423823923053046 / 0.9946914117184832;
C2 0.014385212418300654; C3 2.4748475048263665. Identical to the tuning record.

No run on seeds 500-529 was made. The runner's `--gate` mode was never invoked on an intact copy.
