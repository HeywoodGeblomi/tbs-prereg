# PREREG_v5

Final pre-registration for TBS v5, local only. Written 2026-12-07 ET.
Status: written and ready to lock. NOT stamped, NOT pushed, NOT a gate
authorization. No run on confirmatory seeds 500-529 has been made.

## Primary method (named by Blam)

Primary method: **D_aa_e53_cont_bins**

Blam's words, recorded 2026-12-07 at 2:34 PM ET:
> "D. (my choice, final, because honesty is our saving grace.)"

This is the same config that the selection rule fixed in TUNE_PLAN.md
(sha256 933e83198c424fc44cd730bd2464a642e71d6aa2607cac7e7dbf9abff2797016,
logged before any tuning-seed run) picked from tuning seeds 400-429.
Only D is scored. Every other method in the grid (quicksort_raw,
majority_k5, escalate_k5_v4, the other v5 configs A, B, C, E, F, A_s8,
D_s8, and batch_reask v2.1) is reported only and cannot replace D.

## Rules source

The rules below, from "## Why these bars" through "## Limits", are a
verbatim copy of the frozen rules document
`/workspace/link/tbs_v5_prereg_draft_frozen_r3/PREREG_v5_DRAFT_r3.md`,
sha256 e7cc87650f1a826aee85fde2b13c62feef9cf06e4688925beeae3d25aec77228
(r3 folder MANIFEST OVERALL
948f4f37eb1760859aaddac277ff7ec6663eb770ee9a3aedb98a19b8ca39dc8c).
Where the copied text says "draft" (for example "This file is not
locked", "No v5 tuning or gate has been run", "This draft does not name
a primary method"), that describes r3 at its own date. For this file,
the later sections "Primary configuration (locked values)",
"Tuning record", "Caveats" and "Gate runner" apply. Bars,
seeds, grid, aggregation, tie rules, raw-quicksort definition, audit
spec and timing rule are unchanged.

## Why these bars (v4 record, not a new claim)

v4 primary method was `escalate_k5`: ask twice, then majority up to 5
only if the two answers disagree. On gate seeds 300-329 it passed its
pre-registered bars and missed the earlier aims those bars had
loosened:

- C1 exact-sort 1.00 at p=0 (every n in {16, 64, 256}).
- C2 mean calls / raw quicksort 1.848 / 1.713 / 1.637, and 0.667 times
  `majority_k5`, against bars of 2.00 and 0.70.
- C3 mean Kendall distance 0.0075 <= 0.015 at n=256, p=0.05.
- C4 mean Kendall distance 0.0272 <= 0.050 at n=256, p=0.10.
- C5 mean calls / raw quicksort 2.179 <= 2.50 at n=256, p=0.10.

Test-E's check: C1 and C2 cannot fail by design under a consistent
comparator (two asks vs three gives 0.667 automatically). The evidence
in v4 is C3-C5. The earlier aims were <= 1.5x raw quicksort calls at
p=0, and Kendall distance <= 0.0166 at n=256, p=0.10. v4 missed both
(1.637x at n=256; 0.0272). `majority_k5` met the accuracy aim on that
gate (0.0163) at 3.034x raw quicksort. The noise-adaptive audit in v4
is partial: it re-asks on disagreement only, and does not repair or
revoke accepted edges. The v2.1 `batch_reask` merge-head fix is not in
v4.

v5 does not claim those missed aims will be met. It pre-declares them
as the scored bars, before tuning, and does not loosen them after
seeing data.

## Claim

On fresh gate seeds 500-529, a single primary method, chosen from
tuning seeds 400-429 only and named in the final PREREG before the
lock, meets every scored criterion below (S1, C1, C2, and C3). C3's
cap is 2.50 and is already set; it is not chosen from 400-429.

The full grid n in {16, 64, 256} x p in {0, 0.05, 0.10, 0.20} is
reported for every variant, whatever it shows. Variants that are not
the named primary, including `batch_reask` if it is in the grid, are
not scored against these bars.

These criteria do not claim parity with `majority_k5` accuracy, exact
sorts at p>0, or the paper's 12-20x savings.

## Pass criteria

No rescue: these bars are not changed after seeing tuning or the gate.
Overall PASS only if every scored criterion passes. A miss of any
amount is a FAIL.

- S1_exact_p0 (sanity, required): At p=0, for every n in {16, 64, 256},
  the primary method's exact-sort rate is 1.00, as the fraction of
  gate seeds 500-529. This can fail if the method or its
  implementation is wrong (the v2 `batch_reask` merge-head bug is
  the example). Under a correct comparison sort and a consistent
  comparator it should pass, so it is not evidence about cost or
  noisy accuracy.
- C1_cost_p0: At p=0, for every n in {16, 64, 256}, the primary
  method's mean calls / raw quicksort is <= 1.50, where that mean
  is the arithmetic mean over gate seeds 500-529 of the per-seed
  ratios. This is falsifiable and is not implied by asking twice.
  v4 `escalate_k5` recorded 1.848 / 1.713 / 1.637 on the v4 gate
  and would FAIL. A three-ask majority method at about 2.5x would
  also FAIL. The bar must hold at all three n values; n is not
  chosen after seeing data.
- C2_acc_p10: At n=256, p=0.10, the primary method's mean Kendall
  distance is <= 0.0166, where that mean is the arithmetic mean
  over gate seeds 500-529 of the per-seed distances. This is
  falsifiable. v4 `escalate_k5` recorded 0.0272 on the v4 gate
  and would FAIL.
- C3_cost_p10 (cap 2.50, accepted by Blam 2026-11-28 2:00 PM ET):
  At n=256, p=0.10, the primary method's mean calls / raw
  quicksort is <= 2.50, where that mean is the arithmetic mean
  over gate seeds 500-529 of the per-seed ratios vs raw pairwise
  quicksort. Same n, same noise level, and the same numeric cap
  as the already-published v4 C5 bar. This number is not fitted
  to a v5 run. On the v4 gate, `escalate_k5` recorded 2.179,
  which is under 2.50; `majority_k5` recorded 3.034, which is
  over 2.50. The cap's job is to stop a method from buying C2
  with unbounded asks. n is 256 only, matching v4 C5 and the C2
  cell; other n at p=0.10 are reported and not scored.

p=0.05 accuracy, p=0.10 cost at n other than 256, and all other
unscored cells are reported and are not scored. Median and max of
the same cells are reported and are not scored. The scored
aggregation is the arithmetic mean only.

## Why v4 C1 and C2 were replaced

v4 C1 (exact-sort at p=0) remains only as S1, labeled a sanity check.
v4 C2's 0.70 ratio vs `majority_k5` is dropped: at p=0, escalate asks
twice per unknown pair and majority asks three, so the ratio is 0.667
by construction. v4 C2's loose 2.00x raw-quicksort cap is replaced by
the 1.50x aim that v4 missed. The new C1 is a cost bar that a two-ask
or three-ask method can fail. v5 C3 (cap 2.50, accepted) reuses the
published v4 C5 bar rather than inventing a new p=0.10 cost number.

## Metrics

- exact-sort rate: fraction of the 30 gate seeds whose output is the
  unique ascending order of {0, 1, ..., n-1}.
- Kendall tau: (C - D) / C(n,2) against the true ascending order.
- Kendall distance (normalized): D / C(n,2). See Ties for the case
  where the output is not a permutation of {0..n-1}.
- method_calls on a seed: pairwise raw asks plus listwise batch calls
  (each listwise batch counts as 1). A majority of k asks counts as k
  pairwise calls. If a method uses no listwise batches, listwise
  calls are 0. This closes the v2/v2.1 bookkeeping hole in which
  `batch_reask` at p=0 showed calls / raw quicksort = 0.000 because
  only pairwise asks were in the numerator.
- calls / raw quicksort on a seed: method_calls / raw pairwise
  quicksort calls on the same n, p, and seed. Raw pairwise
  quicksort is defined in the section of that name below.
- Scored means: the arithmetic mean of the 30 per-seed values
  (exact-sort rate is the 30-seed fraction; cost and Kendall distance
  use the 30 per-seed numbers). Not the median, not the max, and not
  the ratio of sums unless that happens to match the mean of ratios.
- Pass tests use the unrounded mean. Display rounding is not used to
  pass. A mean of 1.501 vs 1.50, 2.51 vs 2.50, or 0.0167 vs 0.0166,
  is a FAIL.

## Ties

Vote ties, restated from the v2 docs (v4 PREREG does not restate
them). A vote is the sign of (asks for "a precedes b" minus asks
for "b precedes a") after at most k_max asks, with early stop when
one side's lead cannot be overturned by the remaining asks. A raw
cmp of 0 (equal) adds to neither side. With odd k_max and a strict
comparator, a finished vote cannot tie. If a tie occurs anyway
(raw zeros, or even k_max), that vote has no direction: no edge is
accepted from that vote, and the pair stays unknown until a later
audit trigger or a later vote. This is the v5 default unless the
final PREREG names a different locked tie rule.

Kendall ties. The ground-truth items are the unique labels
{0, 1, ..., n-1}, so the true order has no equal items. When the
output is a permutation of that set, a pair of distinct labels is
concordant if their relative order matches the true ascending
order and discordant if it is reversed. No pair is a Kendall tie.
C + D = C(n,2), Kendall distance is D / C(n,2), and Kendall tau is
(C - D) / C(n,2). That matches the v3/v4 metric on a permutation.

If the output is not a permutation of {0, 1, ..., n-1} (wrong
length, duplicates, missing items, or extra items): that seed's
exact-sort is 0, and its Kendall distance is 1.0, the maximum of
the normalized metric. This case is new in v5. The v3 and v4 docs
define exact-sort and Kendall distance on the unique ascending
order of {0..n-1} and do not say what to do if the output is not
a permutation.

## Raw pairwise quicksort

This baseline is defined here, not only by a reference to v3 or
v4. The v1 and v1_1 docs name it as pairwise Lomuto quicksort,
the local stand-in for the paper's QS 1 baseline. v3 and v4 use
it as `quicksort_raw`. The v4 docs do not restate the pivot,
the equals rule, or how a comparison is counted, so those parts
are written out below and are marked as new in v5 where the
earlier docs are silent. The frozen v4 implementation is
`/workspace/link/tbs_proto_v4/baseline.py`, sha256
`978dccf3688feb4fd9c9359b2c3f516d821131b13384e1d80602fd492c6f0b90`
(from PREREG_v4). The final PREREG will also pin the v5 baseline
file hash.

Algorithm (Lomuto, last-element pivot; pivot choice is new in
this write-up, not restated in the v4 docs):

- The input is a list of n items, a shuffle of {0..n-1} as under
  Seeding.
- To sort a subarray A[lo..hi], inclusive, stop if lo >= hi. The
  pivot is the last element, A[hi]. A write index i starts at lo.
  For each j from lo through hi-1, if cmp(A[j], A[hi]) is negative
  (A[j] should precede the pivot), swap A[i] with A[j] and then
  increment i. Then swap A[i] with A[hi]. Recurse on A[lo..i-1]
  and A[i+1..hi]. No random pivot, no median-of-three, no Hoare
  partition.

Comparator, counting, and equals (counting and equals rules are
new in this write-up, not restated in the v4 docs):

- The comparator is a three-way cmp: negative if a should precede
  b, positive if b should precede a, 0 if equal.
- If a and b are the same item, cmp returns 0 and that invocation
  is not counted as a call.
- Every other comparator invocation counts as one raw pairwise
  call.
- At p=0 the comparator is consistent: (a > b) - (a < b) on the
  integer labels. Distinct labels are never equal, so a consistent
  cmp does not return 0 on two different items.
- At p>0, raw quicksort uses `make_noisy_cmp(p, Random(seed+101))`.
  A flipped answer still counts as one call. If a cmp on two
  distinct items returns 0, Lomuto treats that as "not strictly
  preceding the pivot": the item stays on the right of the write
  index (the greater-or-equal side).

The scored cost ratio uses this baseline's counted calls on the
same n, p, and seed.

## Seeds and seeding convention

Already used in earlier TBS work, and not reused here: 0-4, 100-129,
200-229, 300-329, and the discarded v3_audit smoke seed 999.

Seeds below are confirmed.

- Tuning seeds: 400 through 429 inclusive (30 seeds). The primary
  method, and only the method (including the lock-list parameters
  that the method uses), may be chosen from these seeds. S1, C1,
  C2, and C3 (cap 2.50) are already set and are not chosen from
  these seeds.
- Gate seeds: 500 through 529 inclusive (30 seeds). Not used for
  tuning, for setting bars, or for choosing the method.
- A discarded smoke seed, if one is needed before the lock, is 898.
  It is not a tuning or gate seed.

Seeding matches v3 bench.py and v4: the input is a shuffle of
{0..n-1} with `random.Random(seed)`; at p=0 the comparator is
consistent; at p>0, sort methods use `make_noisy_cmp(p, Random(seed+202))`
and raw quicksort uses `make_noisy_cmp(p, Random(seed+101))`. Each
variant gets its own Random with that seed and salt.

## Finished noise-adaptive audit (spec only)

v4's audit is unfinished: it re-asks when two asks of the same pair
disagree, and it keeps an accepted edge even if later evidence
contradicts it. A first wrong edge that agrees with a second ask is
kept. This section is the v5 spec. It is not implementation.

Acceptance is provisional. An accepted edge may be revoked or
repaired.

Triggers. Any of the following starts an audit of the edges involved:

1. Disagreement between repeated asks of the same pair.
2. A new result that, with transitivity, would close a cycle.
3. A later ask that contradicts an accepted edge, or a path implied
   by accepted edges.
4. If an adjacent-verify suffix is on: an adjacent pair whose re-ask
   disagrees with the current order or graph.
5. If `batch_reask` is in the reported grid: a batch permutation that
   conflicts with the graph. No new edge from that dirty batch is
   kept until the conflict is resolved. If a merge-head pair is still
   unknown, it is asked through the voting comparator (the v2.1 fix),
   not treated as a tie that concatenates the runs.

Core audit triggers 1-3 cannot be dropped or disabled after tuning.
The final PREREG may add triggers, and may set numeric parameters of
triggers 1-3 (for example, how many repeated asks count as
disagreement). It may not drop or turn off triggers 1-3. Triggers 4
and 5 remain conditional on verify being on, or on `batch_reask`
being in the reported grid.

Repair and revocation, when a trigger fires:

- Re-ask the disputed direct edges with a majority budget of at most
  the method's k_max.
- If the re-ask majority flips an accepted edge, reverse it. If the
  cycle remains, drop (revoke) the weakest edge on the conflict path
  so the graph is acyclic. How "weakest" is chosen is a lock-list
  item; it is not left informal.
- After a reversal or revocation, drop implied edges that depended
  only on the removed edge, and recompute implied edges from what
  remains.
- Repair is capped at n rounds for a list of length n. That cap is a
  path-length bound, the same one pre-declared in v2. It is not tuned
  on v5 seeds.
- After repair, the graph must be acyclic. The check is a hard error
  (`RuntimeError`), not an `assert`, so it still runs under
  `python -O`.

Conflict-triggered repair adds no asks at p=0 when the comparator is
consistent, because no trigger fires. An always-on length-2
confirmation audit of every `u -> v -> w` path is a different method
(the v2 weighted audit). It may appear as a reported variant. It is
not the default, and if it is chosen as primary it still has to meet
C1_cost_p0 and C3_cost_p10 (in v2.1 that audit was costly at p=0).

Every scored v5 method must revoke or repair accepted edges when a
trigger fires. A method that only re-asks on disagreement and never
touches accepted edges does not meet this spec.

Each scored run reports counts of disagreements, cycles or conflicts,
revocations, reversals, repair rounds, and leftover conflicts.

This spec does not claim that repair will meet C2_acc_p10.

## batch_reask: reported only (decided)

Blam's decision: `batch_reask` (with the v2.1 merge-head fix) may
appear on the same grid, with the same call accounting, as a
reported comparison. It is not the primary method and is not scored
against S1, C1, C2, or C3. Tuning on 400-429 does not promote it to
a scored method.

Context, not a new measurement: the v2.1 fix (ask an unknown
merge-head through the voting comparator; acyclicity check is a
`RuntimeError`) is real, and it is not by itself an accuracy fix at
n=256, p=0.10. On the v2.1 held-out headline cell, `batch_reask`
mean Kendall distance was 0.1090 at 10.497x raw quicksort;
`batch_reask_verify` was 0.1023 at 11.402x;
`batch_reask_weighted_verify` was 0.0307 at 18.521x. All three miss
0.0166. Listwise noise and pairwise flip noise stay labeled
separately if the method is in the grid.

## Lock list (final PREREG)

The final `PREREG_v5.md` must name the primary method and lock every
parameter that affects asks or outputs. Anything not named is not
allowed to vary after the lock, and is not allowed to be chosen
after seeing gate seeds 500-529. Bars, n values, noise levels,
aggregation, and seeds are already set in this draft and are not
filled in from tuning.

Checklist. Values are filled in once tuning on 400-429 names the
primary. A blank at freeze time makes the lock invalid.

- Primary method name
- k_max
- Mode (for example escalate, majority, or another named mode)
- Escalation limits, if the mode escalates: how many asks before
  a majority is used, and the majority budget after disagreement
- Verify on or off; if on, `verify_passes`, and whether verify is
  skipped when the run is clean
- Majority early-stop rule
- Vote tie rule (default: the Ties section above)
- Audit triggers in force (core triggers 1-3 stay in force; the
  final PREREG may add triggers and may set numeric parameters of
  1-3, but may not drop or disable 1-3)
- Repair cap (already pre-declared: at most n rounds)
- Weakest-edge rule: the exact key or keys used to pick which
  conflict-path edge is dropped or reversed (v2 describes drop or
  reverse, but the key order must be named)
- Any other audit threshold that changes an ask or an output
- Raw-quicksort algorithm (defined above) and the locked baseline
  file hash
- Seeding salts (already set: sort-method 202, raw quicksort 101)
- Hashes of every locked code file
- Any other parameter that changes a comparator ask or an output
  item

## Gate-timing rule

The v4 GitHub push (commit 0808ee5b, 21:15:15Z; hash-file d9b47085,
21:15:23Z) preceded gate start (21:16:36Z). The OpenTimestamps
Bitcoin attestation did not: block 977856 has header time 21:28:15Z,
12 minutes after the gate started. v5 does not repeat that order.

Clocks that count:

- GitHub: for each push, that push's public PushEvent `created_at`
  if one is published, or a GitHub API snapshot saved as JSON
  immediately after that push, together with the sha256 of that
  JSON. Repo-level `pushed_at` of `HeywoodGeblomi/tbs-prereg` is
  overwritten by later pushes, so it is not the only record, and
  the pre-gate and post-gate push times are logged separately.
  Git author dates and git committer dates do not count.
- Bitcoin: the block header time. That is what "attested time"
  means in the log.
- Gate start and gate end: local log times only. An outsider can
  check that the attested lock existed before the logged start,
  but cannot independently prove the run did not start earlier.
  File mtimes alone do not count.

All of the following must be done, verified, and logged before any
run on seeds 500-529:

1. Final `PREREG_v5.md` and `LOCK_v5.txt` are written and
   write-protected. The lock covers the final PREREG, the named
   primary method, every filled lock-list parameter, and the
   hashes of the locked code files.
2. `LOCK_v5.txt` is stamped with OpenTimestamps, then upgraded until
   a Bitcoin attestation is confirmed. The log names the block
   height, attestation block hash, merkle root, attested time
   (Bitcoin block header time), and the upgraded proof hash.
3. A public copy of the final PREREG (and the lock / hash file, as
   in v4) is pushed to `HeywoodGeblomi/tbs-prereg`. The log names
   the commit SHAs, records a re-download whose bytes match, and
   records the pre-gate push time separately: that push's
   PushEvent `created_at` if published, or a GitHub API snapshot
   saved as JSON immediately after the push, with the sha256 of
   that JSON. The pre-start check uses this pre-gate record, not a
   later repo-level `pushed_at`.
4. Test-E does an independent, read-only check that both anchors
   precede the logged gate-start time: the recorded pre-gate
   PushEvent `created_at` or hashed API snapshot, and the Bitcoin
   block header time, are both strictly earlier than the logged
   gate-start time. Test-E is a second check by one of Blam's
   bots, not an unaffiliated outsider.

After the gate run, the results and the gate log must be
OpenTimestamped and pushed to `HeywoodGeblomi/tbs-prereg` within
60 minutes of the logged gate end. Bitcoin confirmation of that
post-gate stamp may land later and is logged when it does. The
log records the local gate-start time, the local gate-end time,
the post-gate Bitcoin block header time when confirmed, and the
post-gate push time separately (that push's PushEvent
`created_at` if published, or a GitHub API snapshot saved as JSON
immediately after the push, with the sha256 of that JSON), so an
outsider has a public end anchor after the logged start. If the
60-minute bound is missed, the delay is recorded and the gate is
flagged in the record. That miss is not rescued, and it is not a
rewrite of the bars. It is distinct from a pre-start timing miss,
which makes the gate invalid. Test-E then checks the gate record,
read-only. The gate is not treated as valid until that check is
logged.

If any pre-start step is missing, still pending, or comes after
the logged gate start, the gate is invalid. It is not a PASS. The
run is not used to claim the bars. A later valid gate needs its
own lock, stamp, push, and log. Starting the gate after only the
GitHub push, while the Bitcoin attestation is still pending, is
not allowed.

No GitHub push, stamp, or gate is authorized by this draft.

## No rescue, and pre-stated failure outcomes

- Bars, seeds, aggregation, n values, and noise levels are not
  changed after seeing tuning or gate data.
- A near miss is a FAIL. Examples: mean calls / raw quicksort of
  1.51 at any scored n at p=0; mean calls / raw quicksort of 2.51
  at n=256, p=0.10; mean Kendall distance of 0.0167 at n=256,
  p=0.10; exact-sort rate of 29/30 at p=0. There is no rounding
  rescue, no "almost" pass, and no bar edit.
- If tuning on 400-429 shows no candidate meets the bars: the bars
  are not changed. Either the gate is not run, and that is
  recorded, or a named method is locked and the gate is run and
  recorded as FAIL. There is no third path that loosens or
  rewrites a bar.
- If S1, C1, C2, or C3 fails on seeds 500-529: overall FAIL. The
  record stands. A later version, if any, gets its own
  pre-registration.
- Dropping a scored n or p, swapping seeds, scoring a variant that
  was not the pre-declared primary, promoting reported-only
  `batch_reask` to a scored method after seeing data, or changing a
  lock-list parameter after the lock: the gate is invalid, not a
  PASS.
- If a pre-start timing step is missing, still pending, or comes
  after the logged gate start: the gate is invalid, not a PASS.
- If the post-gate OpenTimestamps stamp and push are later than
  60 minutes after the logged gate end: the delay is recorded and
  the gate is flagged in the record. This is not a rescue, and it
  is not a rewrite of the bars. It does not, by itself, change a
  PASS or FAIL on S1, C1, C2, or C3.
- Dropping or disabling core audit triggers 1-3 after tuning: the
  gate is invalid, not a PASS.

## Open questions for Blam

None. Blam accepted the C3 cap of 2.50 on 2026-11-28 at 2:00 PM ET.

## Limits

- Noise is independent pairwise flips, not real LLM errors, and not
  the listwise adjacent-swap model. If `batch_reask` is in the
  reported grid, the two noise models stay labeled separately.
- This is not the paper's Transitive Batched Sort, and it does not
  claim the paper's 12-20x savings.
- This draft does not name a primary method and does not claim the
  bars will be met.


## Primary configuration (locked values)

These are the values `candidates.py` and `sort_v5.py` ran for D on
tuning seeds 400-429. Canonical JSON of the config (sorted keys, no
spaces): `{"audit":true,"k_max":5,"probe":8,"repair_mode":"continue","resort_algo":"binsert","rule":"escalate","sort_k":3,"spot_every":4}`.

| lock-list item | locked value for D_aa_e53_cont_bins |
|---|---|
| Primary method name | D_aa_e53_cont_bins |
| k_max | 5 (retro-audit majority, repair re-asks, continue-tally budget) |
| Mode | escalate |
| Escalation limits | sort_k = 3 (A_aa_e5_cont_bins uses sort_k = 5). Ask twice; accept only if both answers are strict and agree; otherwise adaptive majority up to sort_k = 3 asks in total (one more ask after a 1-1 split). Repair and audit-path re-asks use k_max = 5. |
| Clean-mode sampling | probe = 8 (the first 8 unknown-pair decisions in the sort are asked twice); spot_every = 4 (every 4th decision is asked twice); every other decision is asked once. Any disagreement between two asks of a pair switches the run to noisy mode for the rest of the run. |
| Retro-audit on switch | each edge still accepted on a single ask gets one more ask; on disagreement, adaptive majority up to k_max = 5 in total (both earlier asks count); if that majority contradicts the accepted edge, the edge is removed and the reversed edge is inserted through the repair procedure. |
| Verify (adjacent audit) | on (audit = True). One ask per ordered adjacency (x, y) of the current order that has not been checked in that exact order; at most n rounds; skipped if the run stayed clean. If x -> y is not known (directly or by transitivity), no ask is made and the round is marked changed so a re-sort follows. An agreeing ask on an existing direct edge x -> y adds +1 support and +1 asks. A contradicting ask is inserted as y -> x through the repair procedure. |
| Majority early-stop rule | stop as soon as one side's lead exceeds the remaining asks in its budget |
| Vote tie rule | r3 default: sign 0, no edge, pair stays unknown. Continue-tally whose prior asks already reach k_max is decided as it stands; if tied, one more ask at a time until broken, at most k_max extra asks, then sign 0. |
| Audit triggers in force | 1 (repeat-ask disagreement), 2 (new result would close a cycle), 3 (ask contradicts an accepted edge or implied path), 4 (adjacent audit). Trigger 5 not applicable (batch_reask is reported only). Core triggers 1-3 are in force and cannot be dropped. |
| Repair procedure | shortest path v -> ... -> u by BFS (successors in ascending label order); each direct edge on the path re-asked at most once per conflict, repair_mode = continue: its prior support/against count toward k_max = 5, and the conflicting ask is added when the path edge is the same pair. If the re-ask majority flips the edge, it is removed and the reversed edge is added if acyclic, else revoked. |
| Repair cap | at most n rounds per conflict (pre-declared); on reaching the cap the new evidence is dropped and a leftover conflict is counted |
| Weakest-edge rule | among the direct edges on the conflict path plus the new evidence, the minimum of (support - against ascending, asks ascending, insertion index descending = most recent first); the new evidence counts as most recent |
| Re-sort | binary insertion sort (resort_algo = binsert) of the current order: insert left to right, binary search on [lo, hi), mid = (lo + hi) // 2, cmp < 0 goes left (stable). Graph-first; unknown pairs voted with the escalate rule at sort_k = 3. Runs after the sort if retro-audit reversals > 0, and after every adjacent-audit round that changed something. |
| Sort algorithm | top-down merge sort, mid = len // 2, cmp <= 0 takes the left item (same as v3/v4) |
| Acyclicity | hard RuntimeError check at the end of the run; adding an edge that would close a cycle raises RuntimeError |
| Raw quicksort | Lomuto, last-element pivot, as defined above; baseline.py is byte-identical to v4 |
| Seeding salts | sort methods 202, raw quicksort 101; input shuffle Random(seed). batch_reask listwise salt 303 (reported only) |
| Call counting | pairwise raw asks + listwise batch calls (each listwise batch = 1); D uses no listwise batches |
| Runtime | CPython 3.13.5 |

## Tuning record for D (seeds 400-429, means, unrounded)

| bar | value | bar limit | result |
|---|---|---|---|
| S1 exact rate p=0, n=16/64/256 | 1.00 / 1.00 / 1.00 | 1.00 | PASS |
| C1 mean calls/rawQS p=0, n=16/64/256 | 1.2515211295352757 / 1.0423823923053046 / 0.9946914117184832 | <= 1.50 | PASS |
| C2 mean Kendall n=256 p=0.10 | 0.014385212418300654 | <= 0.0166 | PASS |
| C3 mean calls/rawQS n=256 p=0.10 | 2.4748475048263665 | <= 2.50 | PASS |

Tuning results are not evidence for the gate. The gate uses fresh seeds
500-529 only.

## Caveats (stated before the gate)

- Thin margins. At n=256, p=0.10, D's C3 mean 2.4748 is about 1.4
  standard errors below 2.50 (sd 0.0969, SE 0.0177), and its C2 mean
  0.01439 is about 1.45 standard errors below 0.0166 (sd 0.00835,
  SE 0.00152). 12 of 30 tuning seeds were individually above 2.50 on
  C3, and 11 of 30 above 0.0166 on C2. A rough normal approximation
  that assumes independence and no selection bias gives about an 86%
  chance that D clears both C2 and C3 on fresh seeds.
- Winner's-curse risk. Four of the eight planned configs qualified on
  the tuning seeds, and D had the best minimum relative margin (1.01%)
  under the pre-set rule. Picking the best of several qualifiers makes
  the tuning margins look better than the gate is likely to show.
- Alternative with more accuracy room. A_aa_e5_cont_bins (sort_k = 5)
  met all four bars too, with C2 0.01001 but C3 2.4844 (about 0.8 SE
  below 2.50). Blam chose D.
- Design shaped on smoke seed 898. Code was developed and
  smoke-checked only on discarded smoke seed 898 and fixed unit-test
  inputs, before TUNE_PLAN.md was hashed. On seed 898 (n=256, p=0.10)
  the A-type design gave roughly 2.64x raw QS and Kendall 0.0064, and
  that observation shaped the candidate list.
- Small lists. At n=16, some noisy runs never detected noise and stayed
  in clean mode (D: 5/30 at p=0.05, 1/30 at p=0.10). These cells are
  not scored.
- Noise is independent pairwise flips from a mock comparator, not real
  model errors.

## Gate runner

- Gate runner sha256: 36367fbe30fd6f6ccf4eca74df5e45436afa1d9e2e2274b2a37e5dacab6487c4

The runner is `gate_run_v5.py`. `--gate` runs seeds 500-529;
`--reproduce-tuning` runs seeds 400-429 only and compares every
per-seed value with tune_rows_v5.json. It scores only D. Before any
seed is generated it refuses (RuntimeError) unless: sha256(PREREG_v5.md)
equals the PREREG_V5_SHA256 line in LOCK_v5.txt; its own sha256 equals
the "Gate runner sha256" line above and its LOCK_v5.txt entry; every
code file in the table below matches both this file and LOCK_v5.txt;
and the primary config in candidates.py equals the runner's
PRIMARY_CONFIG and the config hash below.

Why the PREREG hash is pinned in LOCK_v5.txt rather than inside the
runner: this file lists the runner's hash, so the runner cannot also
contain this file's hash. LOCK_v5.txt is the lock record that gets
OpenTimestamped and pushed (r3 step 1-3).

- Primary config sha256: 99ee7092cb449cd38a89b3065c175618569b113aecf373e9174327ead642c820

| code file | sha256 |
|---|---|
| baseline.py | 978dccf3688feb4fd9c9359b2c3f516d821131b13384e1d80602fd492c6f0b90 |
| mocks.py | 25ae531796142bbe12b179986a1cffd484742431083c4dfdfc803b17143e0bbb |
| sort.py | 2f8005acd5ad96bcdf9e3205e78bb1d328cf105a619c341fa1c97ba9a222f3ed |
| vote.py | 6d7fb369c18ee362f67a6dbe6396ecd43b9a9dc02c306e2eb0918ba1eeac2c21 |
| sort_v5.py | ba1e02ab9e38c2c1636006f7b92894604ac4fc5552cd559c0f7a790ba2e8f39f |
| candidates.py | 06f53c184ea55265601874cfd2b375796f6d7e44df8c61b186f28d65bab6e609 |
| metrics_v5.py | a01472fba43852411300f2ce0c17d84e815a8029c3b5e17c4cd04c4df2b5cc1f |
| settings.py | 41e2063aaf1cc8f22f82b2903366b51f792520ea4afbed5a95d80c357740b53b |
| batch_reask_v21_gate_runner.py | b574c1c23115e75a14bc3a1a946272410ca45051e2b226ae3b8d4103777e97d7 |

## Remaining steps (each needs Blam's separate explicit yes)

1. Write-protect the lock record LOCK_v5.txt.
2. OpenTimestamps stamp LOCK_v5.txt and upgrade until Bitcoin confirms.
3. Push the public copy to HeywoodGeblomi/tbs-prereg and record the
   pre-gate push time separately.
4. Test-E read-only check that both anchors precede the logged gate
   start.
5. Only then: `python3 gate_run_v5.py --gate OUTDIR`.
