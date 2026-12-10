---
id: "P00-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P00"
status: Merged
merged_into: "P00"
---
# P00-bdd. Gherkin scenarios for P00: Simplicity and reuse verification skill

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P00` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P00`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P00](P00-simplicity-and-reuse-verification.md) produced a skill
that finds copied rules, duplicated platform APIs and needless layers, each
with a simpler alternative, without forcing an abstraction on a clean
change, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P00](P00-simplicity-and-reuse-verification.md) and the sources its
  Read first lists

## Dependencies

No Gherkin runner existed before task P08, so this card runs after P08-bdd,
and P01-bdd waits for it ([order](../bdd-follow-ups.md#order)). The skill's
source is `github.com/bajor/skills`; the scenarios run against the copy that
task P03 vendored and locked in this repository.

## Behavior scenarios

Every scenario carries `@task-P00`.

- **B1.** Given a disposable change that copies a validator the repository
  already has, when a fresh session runs the vendored `simplicity-and-reuse`
  skill on it, then the report names the copy with file, line and evidence,
  and points to the existing validator (`@agent`).
- **B2.** Given a disposable change that adds a helper duplicating a
  platform API, and one that adds a strategy layer for one fixed behavior,
  when the skill reviews each, then each report holds a finding with a
  concrete simpler alternative (`@agent`).
- **B3.** Given a change that joins a second implementation to the first
  instead of reusing it, when the skill reviews it, then the report names
  the parallel implementation and the one to reuse (`@agent`).
- **B4.** Given a clean reuse change and a justified new helper for distinct
  behavior, when the skill reviews each, then it reports no finding, or only
  findings with a recorded reason, and asks for no shared abstraction
  (`@agent`).
- **B5.** Given any of these reviews, when its report is read, then it names
  the base and source commits, the reviewed files and the places it searched
  for reusable code (`@agent`).

## Architecture scenarios

- **A1.** Given `skills.lock.json`, when SKL-01 runs, then the vendored skill
  matches its lock entry, and a one-byte edit of the copy fails naming the
  skill and the file.
- **A2.** Given a change that edits the vendored skill together with a
  product file, when SKL-02 runs, then it fails naming the skill, because
  its path is in `verification_skills`.
- **A3.** Given the root `AGENTS.md`, when its instructions for the time
  before a trail are read, then they name `simplicity-and-reuse` as a
  required run.

## Seeded deviations

On disposable branches:

- Vendor and lock a copy of the skill that skips the search for existing
  code: B1 fails.
- Edit the vendored copy without changing the lock: A1 fails.
- Remove the pattern that matches `simplicity-and-reuse` from
  `verification_skills`: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
