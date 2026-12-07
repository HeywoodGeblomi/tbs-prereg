"""v5 tuning settings. Grid and salts fixed by PREREG_v5_DRAFT_r3. Not tuned.

Only tuning seeds 400-429 are defined here. Gate seeds are deliberately
NOT defined in this tuning tree.
"""

N_LIST = (16, 64, 256)
P_LIST = (0.0, 0.05, 0.10, 0.20)
QS_NOISE_SALT = 101   # raw quicksort
MAJ_NOISE_SALT = 202  # every sort method (v4 name kept so baseline.py is byte-identical)
LISTWISE_NOISE_SALT = 303  # batch_reask listwise noise (v2.1), reported only
K_MAX = 5

TUNE_SEEDS = tuple(range(400, 430))  # 400-429 inclusive
SMOKE_SEED = 898  # discarded smoke seed per PREREG r3
FORBIDDEN_SEEDS = range(500, 530)  # gate seeds; never generated here


def check_seed(seed):
    if seed in FORBIDDEN_SEEDS:
        raise RuntimeError(f"seed {seed} is a v5 gate seed; refusing")
    if seed not in TUNE_SEEDS and seed != SMOKE_SEED:
        raise RuntimeError(f"seed {seed} is not a tuning or smoke seed")
