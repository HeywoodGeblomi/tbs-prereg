# Lock-list draft for final PREREG_v5.md (NOT locked, NOT frozen)

Proposed primary from tuning seeds 400-429 under the TUNE_PLAN.md selection rule:
**D_aa_e53_cont_bins**. Blam decides whether to lock it. Values below are exactly what
`candidates.py` + `sort_v5.py` ran.

| lock-list item (PREREG r3) | value |
|---|---|
| Primary method name | D_aa_e53_cont_bins (noise-adaptive audit, escalate sort budget 3, repair budget 5) |
| k_max | 5 (repair re-asks, retro-audit majority, continue-tally budget) |
| Mode | escalate (sort phase, clean-mode doubled asks, re-sort) |
| Escalation limits | 2 asks; accept only if both strict and agree; otherwise adaptive majority to sort_k=3 total asks (so 1 more ask after a 1-1 split) |
| Clean-mode (noise-adaptive) parameters | probe=8 (first 8 unknown-pair decisions asked twice); spot_every=4 (every 4th decision asked twice); otherwise 1 ask; first disagreement switches to noisy mode for the rest of the run |
| Retro-audit on switch | every edge still on a single ask gets 1 more ask; on disagreement adaptive majority to k_max=5 total (both asks count); a flipped majority reverses the edge via repair insert |
| Verify (adjacent audit) | ON; one ask per adjacency (x,y) not yet checked in that exact ordered adjacency; rounds capped at n; skipped when the run stayed clean (no disagreement ever); verify_passes = "until a round has no change or no new adjacency, max n" |
| Agreeing audit ask | adds +1 support and +1 asks to the direct edge x->y if it exists; nothing else |
| Majority early-stop rule | stop as soon as one side's lead exceeds the remaining asks in the budget |
| Vote tie rule | r3 default: sign 0, no edge, pair stays unknown. Continue-tally with >= k_max prior asks: one more ask at a time until broken, at most k_max extra, else sign 0 |
| Audit triggers in force | 1 (repeat-ask disagreement), 2 (would-close-cycle), 3 (ask contradicts accepted edge or implied path), 4 (adjacent audit). 5 not applicable |
| Repair procedure | shortest path v->...->u by BFS (successors visited in ascending label order); each direct edge on the path re-asked once per conflict with repair_mode=continue: prior support/against count toward k_max=5, and the conflicting ask is added when the path edge is the same pair; majority flips -> remove edge, add reversed edge if acyclic else revoke |
| Repair cap | at most n rounds per conflict (pre-declared); leftover -> new evidence dropped, counted |
| Weakest-edge rule | min over path edges + new evidence of key (support - against asc, asks asc, insertion index desc / most recent first); new evidence ranks as most recent |
| Re-sort | binary insertion sort over the current order (interval [lo,hi), mid=(lo+hi)//2, cmp<0 -> left), graph-first, unknown pairs voted with the escalate rule (sort_k=3); run after the sort if retro reversals > 0 and after every audit round with a change |
| Sort algorithm | top-down merge sort, mid=len//2, cmp<=0 takes left (same as v3/v4) |
| Acyclicity | hard RuntimeError check at end of run and on every add |
| Raw quicksort | Lomuto, last-element pivot per r3; baseline.py sha256 978dccf3688feb4fd9c9359b2c3f516d821131b13384e1d80602fd492c6f0b90 (byte-identical to v4) |
| Seeding salts | sort method 202, raw quicksort 101; shuffle Random(seed) |
| Runtime | CPython 3.13.5 (no hash-order dependence; sets are iterated only via sorted() in path search) |
| Hashes of locked code files | sort_v5.py ba1e02ab9e38c2c1636006f7b92894604ac4fc5552cd559c0f7a790ba2e8f39f; candidates.py 06f53c184ea55265601874cfd2b375796f6d7e44df8c61b186f28d65bab6e609; metrics_v5.py a01472fba43852411300f2ce0c17d84e815a8029c3b5e17c4cd04c4df2b5cc1f; settings.py 41e2063aaf1cc8f22f82b2903366b51f792520ea4afbed5a95d80c357740b53b; mocks.py 25ae531796142bbe12b179986a1cffd484742431083c4dfdfc803b17143e0bbb; baseline.py 978dccf3...0b90 |
| Still to write before lock | a v5 gate runner (not written; this tree defines no gate seeds) and its hash; settings must add gate seeds only in the locked gate tree |

Tuning values for D (means over 400-429): S1 1.00/1.00/1.00; C1 1.2515 / 1.0424 / 0.9947; C2 0.01439; C3 2.4748.

Caveat: `set` iteration in `WGraph.reaches`/`is_acyclic` affects only search order, not results;
`path` iterates successors in sorted order so the chosen repair path is deterministic.
