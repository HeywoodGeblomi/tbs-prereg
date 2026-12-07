"""Pre-listed v5 tuning candidates (see TUNE_PLAN.md). Fixed before any tuning run."""

from sort import noisy_sort  # v4 sort.py, byte-identical copy

_BASE = dict(k_max=5, sort_k=5, rule="escalate", repair_mode="continue",
             resort_algo="binsert", probe=8, spot_every=4, audit=True)


def _v(**kw):
    d = dict(_BASE)
    d.update(kw)
    return d


CANDIDATES = {
    "A_aa_e5_cont_bins": _v(),
    "B_aa_e5_cont_merge": _v(resort_algo="merge"),
    "C_aa_e5_fresh_bins": _v(repair_mode="fresh"),
    "D_aa_e53_cont_bins": _v(sort_k=3),
    "E_aa_m5_cont_bins": _v(rule="majority"),
    "F_aa_e75_cont_bins": _v(k_max=7, sort_k=5),
}

SWEEP = {
    "A_s8": _v(spot_every=8),
    "D_s8": _v(sort_k=3, spot_every=8),
}

ALL_V5 = dict(CANDIDATES)
ALL_V5.update(SWEEP)

# Reported-only baselines (not scored, cannot be primary).
BASELINES = ("majority_k5", "escalate_k5_v4")


def run_baseline(name, items, cmp_fn):
    if name == "majority_k5":
        o, s = noisy_sort(items, cmp_fn, k_max=5, mode="majority")
    elif name == "escalate_k5_v4":
        o, s = noisy_sort(items, cmp_fn, k_max=5, mode="escalate")
    else:
        raise ValueError(name)
    return o, s.calls


def method_calls(pairwise, listwise=0):
    """PREREG r3: pairwise raw asks plus listwise batch calls (each = 1)."""
    return pairwise + listwise
