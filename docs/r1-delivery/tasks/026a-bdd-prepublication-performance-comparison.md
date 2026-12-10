---
id: "026a-bdd"
trail: C
repository: et/unpolar/unpolar
depends_on: []
verifies: "026a"
status: Merged
merged_into: "026a"
---
# 026a-bdd. Gherkin scenarios for 026a: Pre-publication performance comparison

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `026a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `026a`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [026a](026a-prepublication-performance-comparison.md) enforces
PERF-09 before publication and in CI with comparable physical evidence, and
fails reproducibly on the named defects, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 026a](026a-prepublication-performance-comparison.md) and the sources
  its Read first lists

## Behavior scenarios

Every scenario carries `@task-026a`; B1 and B2 also carry `@REQ-EFFICIENCY`.

- **B1.** Given pinned main and candidate builds, when
  `make check-r1-performance` compares them on each floor device, then each
  delivered case reports its delta against its device baseline under the
  noise handling of section 29.8 (`@device`).
- **B2.** Given a candidate with a seeded slowdown that stays under its hard
  cap, when the comparison runs, then it fails naming the case and the
  device (`@device`).
- **B3.** Given a stale baseline, an omitted device and a missing exploratory
  record, when the check runs, then each makes it nonpassing, naming the
  missing input.
- **B4.** Given repeated lifecycle transitions of the inert extension, when
  the indirect-risk exploration runs, then retained memory and message
  counts are recorded with the candidate's identities (`@device`).
- **B5.** Given a measurement that cannot be taken, when the record is
  written, then it is recorded as blocked, never as a zero-cost result.

## Architecture scenarios

- **A1.** Given an app-affecting change, when the pre-push hook and the
  Buildkite device step run PERF-09, then both run
  `make check-r1-performance` on the same identities and reach the same
  outcome (`@device`).
- **A2.** Given a comparison whose candidate record comes from a simulator,
  when the check runs, then it rejects that record as a device row.
- **A3.** Given the collection comparison cases this task delivered, when
  they are listed, then none loads a model (REL-01).

## Seeded deviations

On disposable branches:

- Widen the regression tolerance in the check: B2 fails.
- Accept a stale baseline: B3 fails.
- Let a simulator record fill a device row: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above. The official schema validation of
the generated CI runs on the Buildkite host, so the handoff records it.
