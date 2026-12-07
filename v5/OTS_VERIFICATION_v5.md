# OTS verification note for LOCK_v5.txt (v5 pre-gate lock)

The OpenTimestamps proof is binary, and the GitHub connector that pushes
files writes text only, so the proof is stored here as a base64 text copy:
`LOCK_v5.txt.ots.b64`. Decode it first, then check the hash:

    base64 -d LOCK_v5.txt.ots.b64 > LOCK_v5.txt.ots
    echo "75735708bcd3dbbcacf690c23319f995ec30c437b051ede8e256ea0a04bcb738  LOCK_v5.txt.ots" | sha256sum -c
    echo "2d51cc46032a746439f4d5898d26a9fb746a9ee0205fe38e93d57d9cadd53080  LOCK_v5.txt" | sha256sum -c
    ots info LOCK_v5.txt.ots
    ots upgrade LOCK_v5.txt.ots
    ots verify LOCK_v5.txt.ots

Stamped 2026-12-07 14:58:17-14:58:19 EST with opentimestamps-client v0.8.0.
Submitted to calendars: https://a.pool.opentimestamps.org,
https://b.pool.opentimestamps.org, https://a.pool.eternitywall.com,
https://ots.btc.catallaxy.com.
Status at push time: PENDING. `ots info` shows four PendingAttestation
entries (alice.btc.calendar.opentimestamps.org,
finney.calendar.eternitywall.com, btc.calendar.catallaxy.com,
bob.btc.calendar.opentimestamps.org). No Bitcoin attestation yet.

The stamp was first published in commit 0387a42026c5642b323e41ff5f89a114005f32a5
(v5/PREREG_v5.md, v5/gate_run_v5.py, v5/LOCK_v5.txt, v5/LOCK_v5.txt.ots.b64).
The remaining v5 files, and ADDENDUM_coverage_v5.md with its own OTS receipt,
were pushed afterwards. The raw binary .ots files are not on GitHub (the push
tool writes text only); use the .ots.b64 copies.

This note is not part of the locked set in LOCK_v5.txt and is not hashed
by it.
