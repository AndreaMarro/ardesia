APPROVE

The revision resolves the prior material findings:

- `_historical_science` now byte-freezes both science files and rejects formatting/key mutations.
- `_capture_receipt` binds the report, capture manifest, BASE `1351da1a`, runtime `6c14b612`, case count, changed images, and `publicationAuthorized: false`.
- The historical `d5963c823`/`1a3502` receipt is not rebound to the current capture.
- Evidence is checked before and after replay, including file identity, hashes, symlink rejection, runtime fingerprint, report, images, verifier, contract, source, and historical artifacts.
- The nine supplied tests specifically cover the original findings: raw-byte mutation, receipt mismatch/rehashed report, stale/mixed evidence, symlinks, race mutation, independent science failure, and no credit transfer.

Remaining limitations:

- This is a conservative before/after filesystem check, not an atomic filesystem snapshot or sandbox; a highly coordinated attacker could race outside observed windows.
- The supplied receipts are inspected data, not independently executed evidence here.
- No acceptance, publication, human-approval, release-gate, or historical replay credit is granted. The result only permits the narrow editorial wrapper to proceed to separate review and draft CI.

No code or tests were executed.