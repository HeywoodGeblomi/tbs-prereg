# ADDENDUM_coverage_v5: coverage addendum for the TBS v5 pre-registration

Written 2026-12-07 (EST). Folder: v5/ in https://github.com/HeywoodGeblomi/tbs-prereg (branch main).

## 1. Why this addendum exists

The original lock, LOCK_v5.txt, lists sha256 values for PREREG_v5.md, the gate
runner and 9 helper files. Two imported code sources were not listed in
LOCK_v5.txt or in PREREG_v5.md: the top-level `preference_graph.py` and the
folder `v21_copy/`. This addendum records their sha256 values so the full code
set can be checked. It does not change the plan, the bars, the primary config or
any locked file.

## 2. Newly covered files (sha256, relative paths, sorted)

```
d4fd7f2bd9a9f0be7655cb59f17869622dbf682404e45a8625287c07ce687552  preference_graph.py
a4bb8bf267bb88997208341177154b3aeee7f05bf6fe5b0726851dfcf7a34250  v21_copy/adapters.py
12bd17761da4c819dc2376532fa4eb69b454fd076bda95c7240ad2455e1bc1d1  v21_copy/bench.py
bd760042b9ec800db1457e6e6310a13d90148870b235002886868280ba587940  v21_copy/metrics.py
cce6fdfb922781d4cf00002af307eb58d85eb3f86096d27d9c92439ec69f9ce5  v21_copy/mocks.py
66768cbaa44e65caf55557ad67d60754961b3bcf550eace6a9bd453e8ad46891  v21_copy/preference_graph.py
cae0cf4507a8c6883746f94df8ec1d48ab4243bfdb1adae0b97663027a98bd32  v21_copy/sorters.py
f67d481e042c4d1f76aa5e95ec24336644be5283699c8db710b4ac48dd6124b6  v21_copy/test_tbs_proto.py
46f7e6dd93ef93aab38deea13a110ea019969752bd395c644e93c494da216f05  v21_copy/v2_settings.py
a980d6dd6cb0ce6557816d225eb7a36145fa0d5ab959881971016c5746b01e57  v21_copy/vote.py
f62f96d8a4e243c1ce45c2db828418eaf53bc556f6903ce154af08610d8bee62  v21_copy/weighted.py
```

## 3. The original locked files are unchanged

LOCK_v5.txt  sha256 2d51cc46032a746439f4d5898d26a9fb746a9ee0205fe38e93d57d9cadd53080
PREREG_v5.md sha256 1d74b8dab97d1bd677491553310a85bed7ba0f88ce3a5fd32b8e06a2a73caa8e
gate_run_v5.py sha256 36367fbe30fd6f6ccf4eca74df5e45436afa1d9e2e2274b2a37e5dacab6487c4

LOCK_v5.txt, PREREG_v5.md and gate_run_v5.py are unchanged: not edited, not
re-added, not re-encoded. The same is true of the original receipt
LOCK_v5.txt.ots (sha256 75735708bcd3dbbcacf690c23319f995ec30c437b051ede8e256ea0a04bcb738),
published as the base64 text copy v5/LOCK_v5.txt.ots.b64.

## 4. Original stamp commit

The original LOCK_v5.txt stamp was first published in commit
0387a42026c5642b323e41ff5f89a114005f32a5 (2026-12-07 15:20:55 EST), which added
v5/PREREG_v5.md, v5/gate_run_v5.py, v5/LOCK_v5.txt and v5/LOCK_v5.txt.ots.b64.

## 5. Effective complete pre-registration time

Per Blam: the effective complete pre-registration time is the time of the final
push (the push of this addendum and its OTS receipt) plus this addendum's own
OpenTimestamps stamp, and it is valid only if seeds 500-529 stay untouched until
all pushes, the stamp, and a clean public tamper check are done.

This file cannot record its own commit hash or its own stamp time; both are
reported separately with the receipt ADDENDUM_coverage_v5.md.ots(.b64).

## 6. Commits that published the remaining 50 v5 files

These 13 normal commits on main follow 0387a420 as fast-forward descendants
(no force-push, no history rewrite, no new branch). Times are committer times.

1. b557ab9f926a3438c0df76ba911f58c49c4a9bb5  (2026-12-07 16:47:49 EST)  CHANGELOG_v5_tune.md, LOCK_LIST_DRAFT_v5.md, OTS_VERIFICATION_v5.md, SHA256SUMS
2. dfa0139647deb45525a921974bbd22614402998e  (2026-12-07 16:48:02 EST)  TEST_LOG_v5_tune.txt, TUNE_LOG.md, TUNE_PLAN.md, TUNE_RESULTS_v5.md
3. 5ffb6daa1e1ba9c99ddc721125155bb31f3c03e3  (2026-12-07 16:48:51 EST)  analyze_tune.py, baseline.py, batch_reask_v21_gate_runner.py, batch_reask_v21_runner.py
4. 3bee6a228dc492192f9cdd319df23865e05511e6  (2026-12-07 16:49:00 EST)  candidates.py, metrics.py, metrics_v5.py, mocks.py
5. fea2869c16facbf30e28315f7c584369d14f435e  (2026-12-07 16:49:14 EST)  preference_graph.py, run_tune.py, selfcheck/REPRO_TUNING_v5.md, selfcheck/SELFCHECK_v5_lock_prep.md
6. af82b69851d2238003a47e241cdcd7b32c2c800f  (2026-12-07 16:50:19 EST)  settings.py, smoke898.py, sort.py, sort_v5.py
7. f167661c197e372febc86193fa8b20a0a6b2c59c  (2026-12-07 16:50:34 EST)  test_v5.py, tune_rows_v5.json, tune_summary_v5.json, v21_copy/adapters.py
8. 39be3f6bf55e08399cc3223313e71803cdfaf1b6  (2026-12-07 16:51:57 EST)  v21_copy/bench.py, v21_copy/metrics.py, v21_copy/mocks.py, v21_copy/preference_graph.py
9. 4d511c5d05f3056b43ddc98eb7ee183c43fa770d  (2026-12-07 16:52:07 EST)  v21_copy/sorters.py, v21_copy/test_tbs_proto.py, v21_copy/v2_settings.py, v21_copy/vote.py
10. 973a2d1a9e38b2ace81e693e97096b2540dc04ec  (2026-12-07 16:52:22 EST)  v21_copy/weighted.py, v4_base/__init__.py, v4_base/baseline.py, v4_base/gate_run.py
11. 81a14bfd345b6b4cb353f6f04158c56f39627ec0  (2026-12-07 16:52:35 EST)  v4_base/metrics.py, v4_base/mocks.py, v4_base/preference_graph.py, v4_base/run_grid.py
12. 07ae1c54824b75b346a065604917cb97391cf737  (2026-12-07 16:52:48 EST)  v4_base/settings.py, v4_base/sort.py, v4_base/test_tbs_proto.py, v4_base/tune_run.py
13. 3250ad412a5947cb17ca8e6956cef0f4f60bfba7  (2026-12-07 16:53:02 EST)  v4_base/vote.py, vote.py

Count: 50 files (49 from the local tbs_v5_tune folder plus the staged
OTS_VERIFICATION_v5.md, which exists only in the push staging copy and not in
the local folder). The raw binary LOCK_v5.txt.ots is not on GitHub; its base64
copy from commit 0387a420 is.

## 7. How to check

    sha256sum -c <(sed -n '/^## 2/,/^## 3/p' ADDENDUM_coverage_v5.md | grep -E '^[0-9a-f]{64}  ')
    ots info ADDENDUM_coverage_v5.md.ots
    ots verify ADDENDUM_coverage_v5.md.ots
