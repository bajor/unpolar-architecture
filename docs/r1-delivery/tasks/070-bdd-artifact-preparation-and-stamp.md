---
id: "070-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["070"]
verifies: "070"
status: Planned
---
# 070-bdd. Gherkin scenarios for 070: Artifact preparation and the stamp

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [070](070-artifact-preparation-and-stamp.md) prepares an
artifact into the directory its caller names, and that a stamp mismatch in
any field yields `NeedsPreparation` without reading model bytes, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 070](070-artifact-preparation-and-stamp.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-070`; B2 and B3 also carry `@REQ-MODEL-ATOMIC`.

- **B1.** Given a tiny fixture model and a container directory the caller
  names, when `ModelPreparation` runs, then it verifies the digests, writes
  the artifacts there, runs the self-check and writes a stamp.
- **B2.** Given seven stamps, each differing from the caller's constants in
  exactly one field: the artifact digest, the app build number, the
  `ArtifactValidation` version, the OS build, the runtime version, the
  tokenizer version or `n_ubatch`, when each is compared, then each yields
  `NeedsPreparation` (MODEL-03).
- **B3.** Given an artifact with no stamp, when it is compared, then it
  yields `NeedsPreparation` and is never usable.
- **B4.** Given a fixture artifact whose digest does not match, and one
  whose option code fails the self-check, when preparation runs on each,
  then it writes no stamp and reports the failure.
- **B5.** Given a stamp that matches every constant, when it is compared,
  then the artifact is usable.

## Architecture scenarios

- **A1.** Given a stamp and the caller's constants, when they are compared
  with the model files removed from the container, then the outcome equals
  the outcome with the files present, so no model bytes are read.
- **A2.** Given a container directory the caller names, when preparation
  runs, then it writes only inside that directory.

## Seeded deviations

On disposable branches:

- Leave `n_ubatch` out of the comparison: B2 fails.
- Treat a missing stamp as a match: B3 fails.
- Read the model file to check its digest during the comparison: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1, A2 and the deviations above.
