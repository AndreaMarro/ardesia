# Corpus reconciliation — first isolated increment (4 December 2026)

Base: `4e9a37eb120b2bd4a4c8876f5dc52d6471cfd7aa`. Product and R1.1 remain separate. No catalog, register, scientific verifier, model, proof pin, publication, or runtime changes.

Observed on historical [run 45980368706](https://github.com/AndreaMarro/ardesia/actions/runs/45980368706/job/140442436391): 1805 tests, 37 failures and 40 errors; later steps skipped. The final advanced base has no complete positive run. The old run belongs to 744ff81f, not the current candidate.

This increment corrects three concrete dependency/contract mismatches, without excluding tests:
- checkout .github along with officina-di-fisica so the existing visibility workflow and schema already committed to the branch are available;
- eight historical independent-review test files covering 150 C3/C4/C5 questions: the current package differs after section reconciliation. The original science test must consume the exact original bytes; verify the existing section certificate and both candidate and historical identities before selecting the historic fixture. The original science, mutation and Git comparisons are retained; current canonical validate_batch still checks the certificate, current package, integration and browser evidence.
- V2 isolated-reference tests now use the actual V2 realm/pilot/clock contract, with explicit V1 negative; no tolerance or hash guards weakened.

Remaining: runtime-epoch-specific reports and consumer observations need exact historic fixture replay and new current-candidate evidence; missing reader plan needs recovery/verified reconstruction, not invented provenance; full current registry co-existence, browser and release replay. No acceptance or publication is inferred. This branch is not a PR into production. The workflow retains every existing test and gate; its branch-specific push starts a full diagnostic replay. A passing historical test does not grant current-runtime credit.
