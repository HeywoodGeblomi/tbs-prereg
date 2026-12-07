# TUNE_RESULTS_v5 (tuning seeds 400-429 only)

Source rows: tune_rows_v5.json (4320 rows). Plan: TUNE_PLAN.md (sha256 in TUNE_LOG.md).
Scored aggregation = arithmetic mean of 30 per-seed values, unrounded. Median and max are reported only.
Bars (PREREG r3): S1 exact 1.00 at p=0 all n; C1 mean calls/rawQS <= 1.50 at p=0 each n; C2 mean Kendall <= 0.0166 at n=256 p=0.10; C3 mean calls/rawQS <= 2.50 at n=256 p=0.10.

## Scored-bar table (means; PASS/FAIL on unrounded means)

| method | S1 (exact p=0, 16/64/256) | C1 n=16 | C1 n=64 | C1 n=256 | C2 KD n=256 p=.10 | C3 n=256 p=.10 | all four |
|---|---|---|---|---|---|---|---|
| quicksort_raw (reported only) | 1.00/1.00/1.00 PASS | 1.0000 | 1.0000 | 1.0000 PASS | 0.16135 FAIL | 1.0000 PASS | no |
| majority_k5 (reported only) | 1.00/1.00/1.00 PASS | 2.7359 | 2.4651 | 2.3811 FAIL | 0.01370 PASS | 3.0053 FAIL | no |
| escalate_k5_v4 (reported only) | 1.00/1.00/1.00 PASS | 1.8240 | 1.6434 | 1.5874 FAIL | 0.02474 FAIL | 2.1615 PASS | no |
| batch_reask_v21_REPORTED_ONLY (reported only) | 1.00/1.00/1.00 PASS | 0.0962 | 0.1101 | 0.1156 PASS | 0.11275 FAIL | 11.0776 FAIL | no |
| A_aa_e5_cont_bins | 1.00/1.00/1.00 PASS | 1.2515 | 1.0424 | 0.9947 PASS | 0.01001 PASS | 2.4844 PASS | **YES** |
| B_aa_e5_cont_merge | 1.00/1.00/1.00 PASS | 1.2515 | 1.0424 | 0.9947 PASS | 0.01081 PASS | 2.6247 FAIL | no |
| C_aa_e5_fresh_bins | 1.00/1.00/1.00 PASS | 1.2515 | 1.0424 | 0.9947 PASS | 0.00324 PASS | 2.6261 FAIL | no |
| D_aa_e53_cont_bins | 1.00/1.00/1.00 PASS | 1.2515 | 1.0424 | 0.9947 PASS | 0.01439 PASS | 2.4748 PASS | **YES** |
| E_aa_m5_cont_bins | 1.00/1.00/1.00 PASS | 1.2515 | 1.0424 | 0.9947 PASS | 0.00847 PASS | 3.2186 FAIL | no |
| F_aa_e75_cont_bins | 1.00/1.00/1.00 PASS | 1.2515 | 1.0424 | 0.9947 PASS | 0.00532 PASS | 2.5645 FAIL | no |
| A_s8 | 1.00/1.00/1.00 PASS | 1.1547 | 0.9423 | 0.8959 PASS | 0.01015 PASS | 2.4903 PASS | **YES** |
| D_s8 | 1.00/1.00/1.00 PASS | 1.1547 | 0.9423 | 0.8959 PASS | 0.01564 PASS | 2.4761 PASS | **YES** |

## Reported-only spread for the scored cells (median / max over 30 seeds)

| method | C1 n=16 med/max | C1 n=64 med/max | C1 n=256 med/max | C2 KD med/max | C3 med/max |
|---|---|---|---|---|---|
| quicksort_raw | 1.0000 / 1.0000 | 1.0000 / 1.0000 | 1.0000 / 1.0000 | 0.15708 / 0.23006 | 1.0000 / 1.0000 |
| majority_k5 | 2.7245 / 3.2927 | 2.4671 / 2.9228 | 2.3713 / 2.6286 | 0.01397 / 0.03134 | 2.9971 / 3.1684 |
| escalate_k5_v4 | 1.8163 / 2.1951 | 1.6448 / 1.9486 | 1.5809 / 1.7524 | 0.02253 / 0.05119 | 2.1497 / 2.2777 |
| batch_reask_v21_REPORTED_ONLY | 0.0971 / 0.1220 | 0.1098 / 0.1318 | 0.1160 / 0.1272 | 0.11190 / 0.13238 | 11.0337 / 11.8165 |
| A_aa_e5_cont_bins | 1.2551 / 1.5122 | 1.0431 / 1.2347 | 0.9908 / 1.0979 | 0.00967 / 0.02270 | 2.4625 / 2.7033 |
| B_aa_e5_cont_merge | 1.2551 / 1.5122 | 1.0431 / 1.2347 | 0.9908 / 1.0979 | 0.01094 / 0.02632 | 2.5727 / 3.0441 |
| C_aa_e5_fresh_bins | 1.2551 / 1.5122 | 1.0431 / 1.2347 | 0.9908 / 1.0979 | 0.00248 / 0.01244 | 2.6059 / 2.8536 |
| D_aa_e53_cont_bins | 1.2551 / 1.5122 | 1.0431 / 1.2347 | 0.9908 / 1.0979 | 0.01268 / 0.03536 | 2.4702 / 2.6790 |
| E_aa_m5_cont_bins | 1.2551 / 1.5122 | 1.0431 / 1.2347 | 0.9908 / 1.0979 | 0.00783 / 0.01961 | 3.2123 / 3.3985 |
| F_aa_e75_cont_bins | 1.2551 / 1.5122 | 1.0431 / 1.2347 | 0.9908 / 1.0979 | 0.00388 / 0.01737 | 2.5566 / 2.7685 |
| A_s8 | 1.1531 / 1.3902 | 0.9435 / 1.1158 | 0.8922 / 0.9888 | 0.01003 / 0.02270 | 2.4752 / 2.7076 |
| D_s8 | 1.1531 / 1.3902 | 0.9435 / 1.1158 | 0.8922 / 0.9888 | 0.01592 / 0.02984 | 2.4632 / 2.6790 |

## Full grid (reported; means; not scored except the cells above)

| n | p | method | exact rate | mean KD | mean calls | mean calls/rawQS |
|---|---|---|---|---|---|---|
| 16 | 0.00 | quicksort_raw | 1.00 | 0.00000 | 51.0 | 1.0000 |
| 16 | 0.00 | majority_k5 | 1.00 | 0.00000 | 137.6 | 2.7359 |
| 16 | 0.00 | escalate_k5_v4 | 1.00 | 0.00000 | 91.7 | 1.8240 |
| 16 | 0.00 | batch_reask_v21_REPORTED_ONLY | 1.00 | 0.00000 | 4.8 | 0.0962 |
| 16 | 0.00 | A_aa_e5_cont_bins | 1.00 | 0.00000 | 62.9 | 1.2515 |
| 16 | 0.00 | B_aa_e5_cont_merge | 1.00 | 0.00000 | 62.9 | 1.2515 |
| 16 | 0.00 | C_aa_e5_fresh_bins | 1.00 | 0.00000 | 62.9 | 1.2515 |
| 16 | 0.00 | D_aa_e53_cont_bins | 1.00 | 0.00000 | 62.9 | 1.2515 |
| 16 | 0.00 | E_aa_m5_cont_bins | 1.00 | 0.00000 | 62.9 | 1.2515 |
| 16 | 0.00 | F_aa_e75_cont_bins | 1.00 | 0.00000 | 62.9 | 1.2515 |
| 16 | 0.00 | A_s8 | 1.00 | 0.00000 | 58.1 | 1.1547 |
| 16 | 0.00 | D_s8 | 1.00 | 0.00000 | 58.1 | 1.1547 |
| 16 | 0.05 | quicksort_raw | 0.03 | 0.08528 | 48.3 | 1.0000 |
| 16 | 0.05 | majority_k5 | 1.00 | 0.00000 | 144.9 | 3.0332 |
| 16 | 0.05 | escalate_k5_v4 | 0.93 | 0.00083 | 100.8 | 2.1081 |
| 16 | 0.05 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.08583 | 126.3 | 2.6656 |
| 16 | 0.05 | A_aa_e5_cont_bins | 0.90 | 0.00167 | 109.9 | 2.2901 |
| 16 | 0.05 | B_aa_e5_cont_merge | 0.90 | 0.00167 | 109.9 | 2.2893 |
| 16 | 0.05 | C_aa_e5_fresh_bins | 0.90 | 0.00167 | 111.4 | 2.3228 |
| 16 | 0.05 | D_aa_e53_cont_bins | 0.93 | 0.00111 | 107.8 | 2.2490 |
| 16 | 0.05 | E_aa_m5_cont_bins | 0.93 | 0.00111 | 137.7 | 2.8649 |
| 16 | 0.05 | F_aa_e75_cont_bins | 0.93 | 0.00111 | 111.6 | 2.3291 |
| 16 | 0.05 | A_s8 | 0.73 | 0.01361 | 99.1 | 2.0719 |
| 16 | 0.05 | D_s8 | 0.77 | 0.01306 | 97.3 | 2.0356 |
| 16 | 0.10 | quicksort_raw | 0.00 | 0.14667 | 46.2 | 1.0000 |
| 16 | 0.10 | majority_k5 | 0.57 | 0.01167 | 152.7 | 3.3349 |
| 16 | 0.10 | escalate_k5_v4 | 0.47 | 0.02250 | 110.2 | 2.4011 |
| 16 | 0.10 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.13361 | 196.3 | 4.2604 |
| 16 | 0.10 | A_aa_e5_cont_bins | 0.70 | 0.01056 | 130.0 | 2.8363 |
| 16 | 0.10 | B_aa_e5_cont_merge | 0.70 | 0.01056 | 130.5 | 2.8463 |
| 16 | 0.10 | C_aa_e5_fresh_bins | 0.90 | 0.00306 | 137.3 | 3.0003 |
| 16 | 0.10 | D_aa_e53_cont_bins | 0.70 | 0.01083 | 127.2 | 2.7779 |
| 16 | 0.10 | E_aa_m5_cont_bins | 0.70 | 0.01250 | 163.3 | 3.5590 |
| 16 | 0.10 | F_aa_e75_cont_bins | 0.83 | 0.00583 | 134.4 | 2.9346 |
| 16 | 0.10 | A_s8 | 0.67 | 0.01194 | 128.4 | 2.7964 |
| 16 | 0.10 | D_s8 | 0.67 | 0.01250 | 124.9 | 2.7236 |
| 16 | 0.20 | quicksort_raw | 0.00 | 0.25722 | 43.6 | 1.0000 |
| 16 | 0.20 | majority_k5 | 0.03 | 0.09333 | 161.3 | 3.7150 |
| 16 | 0.20 | escalate_k5_v4 | 0.07 | 0.09000 | 124.4 | 2.8649 |
| 16 | 0.20 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.19639 | 267.0 | 6.1568 |
| 16 | 0.20 | A_aa_e5_cont_bins | 0.13 | 0.04944 | 160.8 | 3.7032 |
| 16 | 0.20 | B_aa_e5_cont_merge | 0.17 | 0.05000 | 159.8 | 3.6824 |
| 16 | 0.20 | C_aa_e5_fresh_bins | 0.40 | 0.03083 | 188.3 | 4.3479 |
| 16 | 0.20 | D_aa_e53_cont_bins | 0.13 | 0.09917 | 140.4 | 3.2398 |
| 16 | 0.20 | E_aa_m5_cont_bins | 0.10 | 0.05583 | 186.8 | 4.3012 |
| 16 | 0.20 | F_aa_e75_cont_bins | 0.30 | 0.03833 | 173.3 | 4.0036 |
| 16 | 0.20 | A_s8 | 0.13 | 0.05500 | 157.8 | 3.6330 |
| 16 | 0.20 | D_s8 | 0.13 | 0.10472 | 137.9 | 3.1825 |
| 64 | 0.00 | quicksort_raw | 1.00 | 0.00000 | 371.8 | 1.0000 |
| 64 | 0.00 | majority_k5 | 1.00 | 0.00000 | 910.0 | 2.4651 |
| 64 | 0.00 | escalate_k5_v4 | 1.00 | 0.00000 | 606.7 | 1.6434 |
| 64 | 0.00 | batch_reask_v21_REPORTED_ONLY | 1.00 | 0.00000 | 40.7 | 0.1101 |
| 64 | 0.00 | A_aa_e5_cont_bins | 1.00 | 0.00000 | 384.8 | 1.0424 |
| 64 | 0.00 | B_aa_e5_cont_merge | 1.00 | 0.00000 | 384.8 | 1.0424 |
| 64 | 0.00 | C_aa_e5_fresh_bins | 1.00 | 0.00000 | 384.8 | 1.0424 |
| 64 | 0.00 | D_aa_e53_cont_bins | 1.00 | 0.00000 | 384.8 | 1.0424 |
| 64 | 0.00 | E_aa_m5_cont_bins | 1.00 | 0.00000 | 384.8 | 1.0424 |
| 64 | 0.00 | F_aa_e75_cont_bins | 1.00 | 0.00000 | 384.8 | 1.0424 |
| 64 | 0.00 | A_s8 | 1.00 | 0.00000 | 347.9 | 0.9423 |
| 64 | 0.00 | D_s8 | 1.00 | 0.00000 | 347.9 | 0.9423 |
| 64 | 0.05 | quicksort_raw | 0.00 | 0.08535 | 341.3 | 1.0000 |
| 64 | 0.05 | majority_k5 | 0.57 | 0.00180 | 956.2 | 2.8115 |
| 64 | 0.05 | escalate_k5_v4 | 0.43 | 0.00362 | 666.4 | 1.9591 |
| 64 | 0.05 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.06938 | 1964.5 | 5.7683 |
| 64 | 0.05 | A_aa_e5_cont_bins | 0.77 | 0.00063 | 743.7 | 2.1867 |
| 64 | 0.05 | B_aa_e5_cont_merge | 0.80 | 0.00030 | 750.9 | 2.2084 |
| 64 | 0.05 | C_aa_e5_fresh_bins | 0.97 | 0.00003 | 754.3 | 2.2185 |
| 64 | 0.05 | D_aa_e53_cont_bins | 0.90 | 0.00119 | 730.7 | 2.1490 |
| 64 | 0.05 | E_aa_m5_cont_bins | 0.83 | 0.00165 | 1003.3 | 2.9500 |
| 64 | 0.05 | F_aa_e75_cont_bins | 0.97 | 0.00003 | 750.7 | 2.2078 |
| 64 | 0.05 | A_s8 | 0.77 | 0.00069 | 749.0 | 2.2031 |
| 64 | 0.05 | D_s8 | 0.83 | 0.00217 | 736.9 | 2.1676 |
| 64 | 0.10 | quicksort_raw | 0.00 | 0.15432 | 325.2 | 1.0000 |
| 64 | 0.10 | majority_k5 | 0.13 | 0.01490 | 1001.9 | 3.0891 |
| 64 | 0.10 | escalate_k5_v4 | 0.00 | 0.02075 | 722.7 | 2.2281 |
| 64 | 0.10 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.11506 | 2732.0 | 8.4116 |
| 64 | 0.10 | A_aa_e5_cont_bins | 0.13 | 0.00828 | 837.9 | 2.5842 |
| 64 | 0.10 | B_aa_e5_cont_merge | 0.13 | 0.00961 | 848.7 | 2.6177 |
| 64 | 0.10 | C_aa_e5_fresh_bins | 0.57 | 0.00207 | 881.1 | 2.7164 |
| 64 | 0.10 | D_aa_e53_cont_bins | 0.13 | 0.01027 | 826.4 | 2.5478 |
| 64 | 0.10 | E_aa_m5_cont_bins | 0.30 | 0.00693 | 1084.9 | 3.3443 |
| 64 | 0.10 | F_aa_e75_cont_bins | 0.43 | 0.00329 | 865.6 | 2.6690 |
| 64 | 0.10 | A_s8 | 0.17 | 0.01076 | 832.0 | 2.5657 |
| 64 | 0.10 | D_s8 | 0.10 | 0.01303 | 821.2 | 2.5318 |
| 64 | 0.20 | quicksort_raw | 0.00 | 0.26151 | 302.0 | 1.0000 |
| 64 | 0.20 | majority_k5 | 0.00 | 0.09322 | 1083.4 | 3.5927 |
| 64 | 0.20 | escalate_k5_v4 | 0.00 | 0.10671 | 812.1 | 2.6933 |
| 64 | 0.20 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.19755 | 3692.1 | 12.2516 |
| 64 | 0.20 | A_aa_e5_cont_bins | 0.00 | 0.07303 | 1017.4 | 3.3746 |
| 64 | 0.20 | B_aa_e5_cont_merge | 0.00 | 0.07664 | 1026.1 | 3.4033 |
| 64 | 0.20 | C_aa_e5_fresh_bins | 0.03 | 0.04225 | 1228.9 | 4.0774 |
| 64 | 0.20 | D_aa_e53_cont_bins | 0.00 | 0.09701 | 947.1 | 3.1420 |
| 64 | 0.20 | E_aa_m5_cont_bins | 0.00 | 0.07012 | 1236.5 | 4.1013 |
| 64 | 0.20 | F_aa_e75_cont_bins | 0.00 | 0.05731 | 1119.7 | 3.7131 |
| 64 | 0.20 | A_s8 | 0.00 | 0.07348 | 1021.8 | 3.3891 |
| 64 | 0.20 | D_s8 | 0.00 | 0.09613 | 947.2 | 3.1422 |
| 256 | 0.00 | quicksort_raw | 1.00 | 0.00000 | 2187.6 | 1.0000 |
| 256 | 0.00 | majority_k5 | 1.00 | 0.00000 | 5181.4 | 2.3811 |
| 256 | 0.00 | escalate_k5_v4 | 1.00 | 0.00000 | 3454.3 | 1.5874 |
| 256 | 0.00 | batch_reask_v21_REPORTED_ONLY | 1.00 | 0.00000 | 251.6 | 0.1156 |
| 256 | 0.00 | A_aa_e5_cont_bins | 1.00 | 0.00000 | 2164.5 | 0.9947 |
| 256 | 0.00 | B_aa_e5_cont_merge | 1.00 | 0.00000 | 2164.5 | 0.9947 |
| 256 | 0.00 | C_aa_e5_fresh_bins | 1.00 | 0.00000 | 2164.5 | 0.9947 |
| 256 | 0.00 | D_aa_e53_cont_bins | 1.00 | 0.00000 | 2164.5 | 0.9947 |
| 256 | 0.00 | E_aa_m5_cont_bins | 1.00 | 0.00000 | 2164.5 | 0.9947 |
| 256 | 0.00 | F_aa_e75_cont_bins | 1.00 | 0.00000 | 2164.5 | 0.9947 |
| 256 | 0.00 | A_s8 | 1.00 | 0.00000 | 1949.5 | 0.8959 |
| 256 | 0.00 | D_s8 | 1.00 | 0.00000 | 1949.5 | 0.8959 |
| 256 | 0.05 | quicksort_raw | 0.00 | 0.08970 | 1995.7 | 1.0000 |
| 256 | 0.05 | majority_k5 | 0.13 | 0.00203 | 5448.6 | 2.7366 |
| 256 | 0.05 | escalate_k5_v4 | 0.00 | 0.00566 | 3798.1 | 1.9076 |
| 256 | 0.05 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.07234 | 15713.7 | 7.8869 |
| 256 | 0.05 | A_aa_e5_cont_bins | 0.37 | 0.00138 | 4154.1 | 2.0867 |
| 256 | 0.05 | B_aa_e5_cont_merge | 0.37 | 0.00092 | 4285.1 | 2.1532 |
| 256 | 0.05 | C_aa_e5_fresh_bins | 0.80 | 0.00029 | 4211.0 | 2.1154 |
| 256 | 0.05 | D_aa_e53_cont_bins | 0.17 | 0.00151 | 4090.5 | 2.0546 |
| 256 | 0.05 | E_aa_m5_cont_bins | 0.37 | 0.00088 | 5718.5 | 2.8724 |
| 256 | 0.05 | F_aa_e75_cont_bins | 0.57 | 0.00061 | 4179.4 | 2.0995 |
| 256 | 0.05 | A_s8 | 0.33 | 0.00059 | 4163.5 | 2.0914 |
| 256 | 0.05 | D_s8 | 0.17 | 0.00155 | 4101.0 | 2.0600 |
| 256 | 0.10 | quicksort_raw | 0.00 | 0.16135 | 1907.5 | 1.0000 |
| 256 | 0.10 | majority_k5 | 0.00 | 0.01370 | 5727.5 | 3.0053 |
| 256 | 0.10 | escalate_k5_v4 | 0.00 | 0.02474 | 4119.4 | 2.1615 |
| 256 | 0.10 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.11275 | 21113.9 | 11.0776 |
| 256 | 0.10 | A_aa_e5_cont_bins | 0.00 | 0.01001 | 4734.1 | 2.4844 |
| 256 | 0.10 | B_aa_e5_cont_merge | 0.00 | 0.01081 | 5000.7 | 2.6247 |
| 256 | 0.10 | C_aa_e5_fresh_bins | 0.03 | 0.00324 | 5004.1 | 2.6261 |
| 256 | 0.10 | D_aa_e53_cont_bins | 0.00 | 0.01439 | 4716.5 | 2.4748 |
| 256 | 0.10 | E_aa_m5_cont_bins | 0.00 | 0.00847 | 6134.2 | 3.2186 |
| 256 | 0.10 | F_aa_e75_cont_bins | 0.00 | 0.00532 | 4887.1 | 2.5645 |
| 256 | 0.10 | A_s8 | 0.00 | 0.01015 | 4745.6 | 2.4903 |
| 256 | 0.10 | D_s8 | 0.00 | 0.01564 | 4719.0 | 2.4761 |
| 256 | 0.20 | quicksort_raw | 0.00 | 0.27519 | 1761.7 | 1.0000 |
| 256 | 0.20 | majority_k5 | 0.00 | 0.09884 | 6184.4 | 3.5134 |
| 256 | 0.20 | escalate_k5_v4 | 0.00 | 0.11915 | 4651.9 | 2.6426 |
| 256 | 0.20 | batch_reask_v21_REPORTED_ONLY | 0.00 | 0.19617 | 27475.1 | 15.6101 |
| 256 | 0.20 | A_aa_e5_cont_bins | 0.00 | 0.09128 | 5797.5 | 3.2931 |
| 256 | 0.20 | B_aa_e5_cont_merge | 0.00 | 0.09801 | 5827.0 | 3.3100 |
| 256 | 0.20 | C_aa_e5_fresh_bins | 0.00 | 0.05654 | 7151.1 | 4.0623 |
| 256 | 0.20 | D_aa_e53_cont_bins | 0.00 | 0.11669 | 5411.2 | 3.0734 |
| 256 | 0.20 | E_aa_m5_cont_bins | 0.00 | 0.08021 | 7047.7 | 4.0039 |
| 256 | 0.20 | F_aa_e75_cont_bins | 0.00 | 0.07746 | 6372.3 | 3.6190 |
| 256 | 0.20 | A_s8 | 0.00 | 0.09120 | 5799.7 | 3.2943 |
| 256 | 0.20 | D_s8 | 0.00 | 0.11982 | 5385.2 | 3.0587 |

## Audit diagnostics at n=256, p=0.10 (means per seed, v5 configs)

| method | disagreements | conflicts | cycles | reversals | revocations | false alarms | repair rounds | leftover conflicts | resorts | clean runs |
|---|---|---|---|---|---|---|---|---|---|---|
| A_aa_e5_cont_bins | 329.1 | 52.6 | 52.6 | 18.6 | 34.4 | 34.4 | 52.6 | 0.00 | 2.3 | 0/30 |
| B_aa_e5_cont_merge | 348.9 | 55.0 | 55.0 | 19.9 | 35.6 | 35.5 | 55.0 | 0.00 | 2.6 | 0/30 |
| C_aa_e5_fresh_bins | 337.6 | 57.4 | 57.4 | 26.1 | 31.8 | 31.7 | 57.4 | 0.00 | 2.8 | 0/30 |
| D_aa_e53_cont_bins | 351.3 | 79.8 | 79.8 | 42.7 | 37.8 | 37.6 | 79.8 | 0.00 | 3.4 | 0/30 |
| E_aa_m5_cont_bins | 1.7 | 38.7 | 38.7 | 6.5 | 32.6 | 32.6 | 38.7 | 0.00 | 1.4 | 0/30 |
| F_aa_e75_cont_bins | 333.8 | 54.7 | 54.7 | 22.9 | 32.1 | 32.1 | 54.7 | 0.00 | 2.6 | 0/30 |
| A_s8 | 329.8 | 52.9 | 53.0 | 18.8 | 34.4 | 34.4 | 53.0 | 0.00 | 2.2 | 0/30 |
| D_s8 | 351.4 | 79.7 | 79.8 | 42.6 | 37.8 | 37.6 | 79.8 | 0.00 | 3.4 | 0/30 |

## Noise-detection misses (runs that stayed clean at p>0; reported)

- A_aa_e5_cont_bins: n=16 p=0.05: 5/30, n=16 p=0.10: 1/30
- B_aa_e5_cont_merge: n=16 p=0.05: 5/30, n=16 p=0.10: 1/30
- C_aa_e5_fresh_bins: n=16 p=0.05: 5/30, n=16 p=0.10: 1/30
- D_aa_e53_cont_bins: n=16 p=0.05: 5/30, n=16 p=0.10: 1/30
- E_aa_m5_cont_bins: n=16 p=0.05: 5/30, n=16 p=0.10: 1/30
- F_aa_e75_cont_bins: n=16 p=0.05: 5/30, n=16 p=0.10: 1/30
- A_s8: n=16 p=0.05: 10/30, n=16 p=0.10: 2/30, n=16 p=0.20: 1/30
- D_s8: n=16 p=0.05: 10/30, n=16 p=0.10: 2/30, n=16 p=0.20: 1/30

## Selection (rule fixed in TUNE_PLAN.md)

- D_aa_e53_cont_bins: min relative margin 1.01%
- D_s8: min relative margin 0.96%
- A_aa_e5_cont_bins: min relative margin 0.63%
- A_s8: min relative margin 0.39%

**Proposed primary: D_aa_e53_cont_bins** (largest minimum relative margin).
## Margin check for the qualifiers (reported only; normal approximation, not a bar)

n=256, p=0.10 cells, SE = sd/sqrt(30):

| config | C3 mean | C3 sd | C3 z to 2.50 | seeds > 2.50 | C2 mean | C2 sd | C2 z to 0.0166 | seeds > 0.0166 |
|---|---|---|---|---|---|---|---|---|
| D_aa_e53_cont_bins | 2.4748 | 0.0969 | 1.42 | 12/30 | 0.01439 | 0.00835 | 1.45 | 11/30 |
| D_s8 | 2.4761 | 0.0978 | 1.34 | 11/30 | 0.01564 | 0.00790 | 0.67 | 14/30 |
| A_aa_e5_cont_bins | 2.4844 | 0.1076 | 0.80 | 12/30 | 0.01001 | 0.00487 | 7.41 | 2/30 |
| A_s8 | 2.4903 | 0.1085 | 0.49 | 13/30 | 0.01015 | 0.00511 | 6.91 | 3/30 |

C1 is not close for any v5 config (n=16 mean 1.2515, SE 0.027; max seed 1.512 is reported only).
Rough, assuming independence and no selection bias: D passes both C2 and C3 on fresh seeds with
probability about 0.86; A about 0.79. The pick among four qualifiers adds some winner's-curse bias.

## Notes
- Every v5 config shares the same p=0 path (clean mode), so S1/C1 values are identical across
  configs with the same probe/spot_every.
- E (rule=majority) shows low "disagreements" because the majority rule does not increment that
  counter inside votes (only escalate does); its other audit counters are correct. Reported only.
- "cycles" equals "conflicts" here: every audit contradiction closes a cycle with the implied path.
- n=16 noise detection can miss: some runs at p=0.05/0.10 stayed in clean mode (one ask per pair, no
  audit). Not a scored cell; listed above.
- batch_reask (v2.1, reported only) at p=0 shows ~0.10x because each listwise batch counts as 1 call
  under r3; its p=0.10 noise is the listwise adjacent-swap model, not pairwise flips.
- Development used only discarded smoke seed 898 (see TUNE_PLAN.md disclosure).
