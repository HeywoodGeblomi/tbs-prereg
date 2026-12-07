"""v2.1 settings. Algorithm constants are unchanged from v2.

Recorded seeds stay 0-4. Held-out seeds 100-129 are for reporting only.
They are not used to choose k, thresholds, or any other setting.
"""

# Adaptive majority: at most K_MAX raw asks per pair, K_MAX odd.
# Stop when one side's lead cannot be overturned by the remaining asks.
# Binomial majority-error if all K_MAX asks are used, independent flips:
#   p=0.05: about 0.00116
#   p=0.10: about 0.00856
#   p=0.20: about 0.05792
# k=3 at p=0.20 is about 0.104, too high for n=256.
# k=7 at p=0.20 is about 0.033, only a modest gain for 40% more asks.
# k=5 is the pre-registered choice.
K_MAX = 5

# Adjacent verification: at most this many bubble passes.
# Each pass re-asks every adjacent pair (does not skip via the graph).
# Two passes fix a short inversion run; they will not fully repair a
# reversed list by themselves.
VERIFY_PASSES = 2

# Listwise batch size, same as v1_1.
BATCH_M = 8

# Repair: while a desired edge is blocked by a path, re-ask that path
# once and drop or reverse the weakest cycle edge. Cap rounds at n
# (a simple path has at most n-1 edges; this is a bound, not a tuned
# threshold).
def max_repair_rounds(n):
    return n

# Benchmark grid. Algorithm settings above are unchanged from v2.
N_LIST = (16, 64, 256)
P_LIST = (0.0, 0.05, 0.10, 0.20)
SEEDS = (0, 1, 2, 3, 4)  # recorded
HELDOUT_SEEDS = tuple(range(100, 130))  # pre-registered held-out, 100-129 inclusive

# Noise salts, kept aligned with v1_1 where the method overlaps:
# raw and graph quicksort share 101; other pairwise 202; listwise 303.
QS_NOISE_SALT = 101
PAIRWISE_NOISE_SALT = 202
LISTWISE_NOISE_SALT = 303
