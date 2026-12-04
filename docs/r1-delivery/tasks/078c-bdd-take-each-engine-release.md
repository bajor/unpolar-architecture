---
id: "078c-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: ["078c"]
verifies: "078c"
status: Planned
---
# 078c-bdd. Gherkin scenarios for 078c: Take each engine release in the app

**[user requirement, 2026-12-04 UTC]** Show with Gherkin scenarios that the
merged task [078c](078c-take-each-engine-release.md) moves the app's
DecisionKit pin to each newer release, merges a MINOR release only when every
gate passes on the floor devices, and leaves a MAJOR or failing release
unmerged, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 078c](078c-take-each-engine-release.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-078c`.

- **B1.** Given a new MINOR fixture release, when `unpolar-pin-bump` runs and
  every gate passes on the floor devices, then the change merges with no
  human step (`@device`).
- **B2.** Given a new MAJOR fixture release, when the bump change builds, then
  the protected-path block holds it for a maintainer.
- **B3.** Given a MINOR fixture release whose engine breaks PERF-01 on the
  floor iPhone, when the bump change builds, then it is not merged and a
  finding names PERF-01 (`@device`).
- **B4.** Given no release newer than the pin, when `unpolar-pin-bump` runs,
  then it makes no commit and no change.
- **B5.** Given an open bump change and a newer release, when
  `unpolar-pin-bump` runs, then it adds one commit to the same branch.

## Architecture scenarios

- **A1.** Given a bump diff that also touches a file other than the
  DecisionKit requirement and its resolved entry, when `policy-gate` runs,
  then the block returns (PIN-01).
- **A2.** Given a tag that is older than the pin or not on the inference
  `main`, when `check-pins --bump` runs, then it fails.
- **A3.** Given the sites pin in `pnpm-lock.yaml`, when it moves, then the
  protected-path block holds it as before
  ([ADR-0052](../../adr/0052-engine-releases-flow-into-the-app.md)).

## Seeded deviations

On disposable branches:

- Let `check-pins --bump` ignore `contract/VERSION`: B2 fails.
- Merge a bump whose build is red: B3 fails.
- Add a feature file to a bump commit: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
