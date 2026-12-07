"""Smoke run on discarded smoke seed 898 only (PREREG r3). Development check."""
import sys, time
from baseline import shuffled, quicksort_raw, quicksort_cmp, majority_cmp
from sort_v5 import adaptive_audit_sort
from metrics_v5 import score
from settings import check_seed, SMOKE_SEED
seed = SMOKE_SEED; check_seed(seed)
configs = eval(sys.argv[1])
for n in (16, 64, 256):
    for p in (0, 0.1):
        items = shuffled(n, seed); _, qc = quicksort_raw(items, quicksort_cmp(p, seed))
        for c in configs:
            o, s = adaptive_audit_sort(items, majority_cmp(p, seed), **c)
            sc = score(o, n)
            print(n, p, c, round(s.calls/qc, 3), round(sc['kd'], 4), "sort", s.sort_calls, "retro", s.retro_calls, "aud", s.audit_calls, "rep", s.repair_calls, "res", s.resort_calls, "conf", s.conflicts, "fa", s.false_alarms, "rev", s.reversals)
