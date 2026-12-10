---
id: "P08-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P08"
status: Merged
merged_into: "P08"
---
# P08-bdd. Gherkin scenarios for P08: Changelog-to-scenario coverage

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P08` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P08`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P08](P08-changelog-scenario-coverage.md) runs linked and
follow-up scenarios on the exact commit and fails every incomplete or foreign
result, under the [follow-up protocol](../bdd-follow-ups.md). This is the
first follow-up: it runs on the runner P08 qualified, and the follow-ups of
P00 to P07 wait for it ([order](../bdd-follow-ups.md#order)).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P08](P08-changelog-scenario-coverage.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-P08` and runs `make check-scenarios` in a small
fixture repository.

- **B1.** Given a new changelog entry with no linked scenario, when the check
  runs, then it fails naming the entry and the reason.
- **B2.** Given a linked scenario with an undefined step, and in separate
  fixtures a failing, a skipped and a pending step, when the check runs, then
  each fails naming the entry, the scenario and the step's state.
- **B3.** Given a passing linked scenario, when the check runs on its commit,
  then it passes and writes results naming that commit; given the same
  results on a child commit, then the check fails.
- **B4.** Given a scenario tagged with an entry ID that no changelog holds,
  when the check runs, then it fails naming the tag.
- **B5.** Given a merged `@task-` scenario whose entry is not new and whose
  step now fails, when the check runs for a change in its affected closure,
  then it fails; given a `@task-` tag that names no card, then it fails
  naming the tag (BDD-01).
- **B6.** Given a linked scenario and a `@task-` scenario that each assert on
  a mock of an internal collaborator, and one that drives the public
  interface, when a fresh session runs `scenario-coverage`, then it reports
  the first two with their entry or task, scenario and reason, and accepts the
  third (`@agent`).
- **B7.** Given a `@device`, an `@agent` and a `@release` scenario in the
  affected closure beside a plain `@task-` scenario, when the check runs, then
  it runs only the plain one and reports none of the others as skipped.
- **B8.** Given a change whose no-behavior-change declaration names a
  follow-up card and that also edits a product source file, when the check
  runs, then it fails naming the file.
- **B9.** Given a fixture pin of another repository whose `@task-` tag names
  no card, when the check runs, then it fails naming the tag and the pinned
  repository.

## Architecture scenarios

- **A1.** Given a fixture diff that changes the runner's entry in a lock
  file, when the protected-path policy check runs on it, then it reports the
  lock as protected, so the build waits for a maintainer (PKG-01).
- **A2.** Given a change that edits `.agents/skills/scenario-coverage/`
  together with a product file, when SKL-02 runs, then it fails naming the
  skill, because its path is in `verification_skills`.
- **A3.** Given the commit under test, when the documentation checks run,
  then the tag rule and the scenario folder are stated once, next to the
  changelog format in section 11, and the catalog's BDD-01 row names
  `make check-scenarios` as its command.

## Seeded deviations

On disposable branches:

- Let a pending step pass: B2 fails.
- Accept results that name the parent commit: B3 fails.
- Select only the scenarios of new entries: B5 fails.
- Run `@device` scenarios in `make check-scenarios`: B7 fails.
- Let a change declared as a follow-up edit a product file: B8 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B9, A1 to A3 and the deviations above.
