"""Fixed grid and salts for v4 tuning and the gate. Not tuned here."""

# Same grid and noise salts as v3 bench.py, so numbers are comparable.
N_LIST = (16, 64, 256)
P_LIST = (0.0, 0.05, 0.10, 0.20)
QS_NOISE_SALT = 101
MAJ_NOISE_SALT = 202
K_MAX = 5

# v4 tuning only. These were v3's held-out seeds; they are not used as a gate.
TUNE_SEEDS = tuple(range(100, 130))  # 100-129 inclusive

# Fresh gate seeds. Not used for tuning, not run until after PREREG and the stamp.
GATE_SEEDS = tuple(range(300, 330))  # 300-329 inclusive
