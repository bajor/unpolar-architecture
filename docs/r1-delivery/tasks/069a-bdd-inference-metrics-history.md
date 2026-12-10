---
id: "069a-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: []
verifies: "069a"
status: Merged
merged_into: "069a"
---
# 069a-bdd. Gherkin scenarios for 069a: Inference metrics history

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `069a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `069a`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [069a](069a-inference-metrics-history.md) records the inference
repository's metrics with the UTC time and the measured commit before every
push, that HIST-01 fails a stale or unsourced entry, and that no entry
compares models or judges their quality, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 069a](069a-inference-metrics-history.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-069a`.

- **B1.** Given a commit with no history entry naming it, when `make check`
  runs, then HIST-01 fails naming the missing entry.
- **B2.** Given a newest entry that names another commit, and separately one
  with a value that lacks its source or its threshold, when HIST-01 runs,
  then each fails naming the entry and the field.
- **B3.** Given a change to a measured path after the newest entry, when
  HIST-01 runs, then it fails; given only an evidence-only commit after the
  entry, then it passes.
- **B4.** Given two runs on one commit, when HIST-01 reads the history, then
  it keeps both entries, and both are valid.
- **B5.** Given an unavailable device, when a fresh session follows
  `metrics-history` before a push, then the entry records that device's
  values as blocked with no number, and the session stops instead of
  inventing one (`@agent`).

## Architecture scenarios

- **A1.** Given an entry, when its fields are read, then it names a host or
  device class and no device identifier, and holds runnability and
  performance numbers only, with no quality score and no comparison between
  models (HIST-01, [section 20](../../20-enforcement.md#203-gate-catalog)).
- **A2.** Given each envelope value an entry records, when its source is
  read, then it is the measurement record that `contract/profiles.yaml`
  cites for that value (BUDGET-03).
- **A3.** Given a fresh session in this repository, when it lists its
  skills, then it discovers `metrics-history`, which names the entry path
  and the command that produces each metric (`@agent`).

## Seeded deviations

On disposable branches:

- Accept an entry that names the parent commit: B2 fails.
- Replace a commit's earlier entry on a second run: B4 fails.
- Write the device's identifier into an entry: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
