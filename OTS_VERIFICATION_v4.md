# TBS v4 lock: OpenTimestamps Bitcoin attestation

File timestamped: LOCK_v4.txt, sha256 dcfa153dbd2a184cee034f3623521fb1370950fd80a00e573a5b240309425ea6
Proof: LOCK_v4.txt.upgraded.ots, sha256 471a978dfbf8cd6dc6d7723b2b8ea18bed26747e7b25026e37bfa85962f3ad89 (2017 bytes).
The proof is stored here as base64 text in LOCK_v4.txt.upgraded.ots.b64. To restore it, run `base64 -d LOCK_v4.txt.upgraded.ots.b64 > LOCK_v4.txt.upgraded.ots`, then check its sha256 against the value above.

- Bitcoin block height: 977856
- Block hash: 00000000000000000000b8bf3e3b97c55228f1a61f996835574f22aed91272b0
- Merkle root: fa98bd9a7f78cc9eeca902803040575623b9f8507dff88496e4f18db1b38c62c
- Block header time: 2026-11-27 21:28:15 UTC

Caveat: the block time (21:28:15Z) is about 12 minutes after the v4 gate started (21:16:36Z). This anchor proves the lock existed by 21:28:15Z. It does not prove the rules came before the gate. That ordering rests on the GitHub server-side push time (21:15:24Z) of commit 0808ee5b70c335fc13c16c41f98b58149f70c205.

Verify: LOCK_v4.txt is now in this repo. Put it next to the proof, then run these in order:

1. `base64 -d LOCK_v4.txt.upgraded.ots.b64 > LOCK_v4.txt.upgraded.ots`
2. `echo "471a978dfbf8cd6dc6d7723b2b8ea18bed26747e7b25026e37bfa85962f3ad89  LOCK_v4.txt.upgraded.ots" | sha256sum -c`
3. `ots verify LOCK_v4.txt.upgraded.ots -f LOCK_v4.txt`
