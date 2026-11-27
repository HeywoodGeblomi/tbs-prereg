# PREREG_v4

Locked before the OpenTimestamps stamp and before the gate. This file
is write-protected. Its sha256 is to be printed, and LOCK_v4.txt
stamped, before any run on seeds 300-329.

This is a local v4. Earlier versions are unchanged, including
`/workspace/link/tbs_proto_v3/` OVERALL
`782c00f7214d74c9c975980c79cc71978e23f78792164e7d77b1445315329b55`
and `/workspace/link/tbs_proto_v3_audit/` OVERALL
`c59a988d9ade20be5da7ae124c2d44fc8963495389a1c302aa4205bc442d3784`.

`metrics.py`, `mocks.py`, `preference_graph.py`, and `vote.py` are
byte-identical to the v3 SHA256SUMS entries.

## Sha256 of every code file

Filename-sorted.

```
8fb8fee474b24d2a227273f944baffaf79b3ac83b2f892fc4d06959584c86d86  __init__.py
978dccf3688feb4fd9c9359b2c3f516d821131b13384e1d80602fd492c6f0b90  baseline.py
637b75761fc4922977a911363985bf915e586d662161ac08ad4ff62d7d337201  gate_run.py
75cc18ffcfc887cd862c63d1a991df5557f82aab80e712c409bcda44c7426756  metrics.py
25ae531796142bbe12b179986a1cffd484742431083c4dfdfc803b17143e0bbb  mocks.py
d4fd7f2bd9a9f0be7655cb59f17869622dbf682404e45a8625287c07ce687552  preference_graph.py
1067bc307bc4399481f9f08918f791920c5a8aaa043feadb399315f7a956c797  run_grid.py
b779ab68c2396be7ea74b32ee8ea715095bcdf64fe44482488bea2d79680ef1d  settings.py
2f8005acd5ad96bcdf9e3205e78bb1d328cf105a619c341fa1c97ba9a222f3ed  sort.py
c8ec5f1f6a3b138e507359dc8c3e1c2642f9a3163c18a393bcd5142d7f2a8cf5  test_tbs_proto.py
ac01642c236dda04f7387aa4e12cadb80e29ebb75562855572b806594204eaa0  tune_run.py
6d7fb369c18ee362f67a6dbe6396ecd43b9a9dc02c306e2eb0918ba1eeac2c21  vote.py
```

Accompanying docs, also locked, not used to choose criteria after the
gate:

```
128716d6c2be4061c435e8e96c16d649fb4819810ec1e192d22b4af7293ad579  CHANGELOG.md
3f6a2412e1ce14e25e2f8a7405e624ecb698c6ce30ad55b96c3b8260f9c9e1ab  README.md
723bb1a5310c578d5f139d41a9702d1965c1a9fcc6bf098e6e6530f568284ff2  TUNE_RESULTS.md
```

## Claim and primary method

On fresh gate seeds 300-329, `escalate_k5` (`noisy_sort` with
`k_max=5`, `mode="escalate"`, verify off) cuts the p=0 call cost
relative to v3 `majority_k5` and meets the five criteria below.

The full grid n in {16, 64, 256} × p in {0, 0.05, 0.10, 0.20} is
reported for every variant, whatever it shows.

Primary method and the criteria were chosen from tuning seeds 100-129
only (see TUNE_RESULTS.md). Gate seeds 300-329 were not used for
tuning or for setting the bars.

## Pass criteria

No rescue: these bars are not changed after seeing the gate.

- C1_exact_p0: At p=0, for every n in {16, 64, 256}, escalate_k5
  exact-sort rate is 1.00.
- C2_overhead_p0: At p=0, for every n in {16, 64, 256}, escalate_k5
  mean calls / raw quicksort is ≤ 2.00, and escalate_k5 mean calls
  are ≤ 0.70 times majority_k5 mean calls.
- C3_acc_p05: At n=256, p=0.05, escalate_k5 mean Kendall distance
  is ≤ 0.015.
- C4_acc_p10: At n=256, p=0.10, escalate_k5 mean Kendall distance
  is ≤ 0.050.
- C5_overhead_p10: At n=256, p=0.10, escalate_k5 mean calls / raw
  quicksort is ≤ 2.50.

Overall PASS only if all five pass. Other variants are reported and
are not scored against these bars.

These criteria do not claim parity with majority_k5 accuracy, exact
sorts at p≥0.10, or the paper's 12-20× savings.

## Metrics

- exact-sort rate: fraction of seeds whose output is the unique
  ascending order of {0, 1, ..., n-1}.
- Kendall tau: (C − D) / C(n,2) against the true ascending order.
- Kendall distance (normalized): D / C(n,2).
- raw pairwise calls, and calls divided by raw pairwise quicksort on
  the same n, p, and seed.

## Seeds and seeding convention

Tuning seeds (already used, not the gate): 100 through 129 inclusive.

Gate seeds: 300 through 329 inclusive (30 seeds). These seeds were not
used in earlier versions and were not used to choose k, mode, or
criteria.

Seeding matches v3 bench.py: the input is a shuffle of {0..n-1} with
`random.Random(seed)`; at p=0 the comparator is consistent; at p>0,
sort methods use `make_noisy_cmp(p, Random(seed+202))` and raw
quicksort uses `make_noisy_cmp(p, Random(seed+101))`. Each variant
gets its own Random with that seed and salt.
