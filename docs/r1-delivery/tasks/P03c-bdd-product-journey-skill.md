---
id: "P03c-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P03c", "P01a-bdd"]
verifies: "P03c"
status: Planned
---
# P03c-bdd. Gherkin scenarios for P03c: Journey skill for the product
repository

**[user requirement, 2026-12-01 UTC]** Show with Gherkin scenarios that the
merged task [P03c](P03c-product-journey-skill.md) records each push of the
product repository in the
journey with a metrics row, that its performance values cite the
performance skills' results, and that JRN-01 blocks an unrecorded push,
under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P03c](P03c-product-journey-skill.md) and the sources its Read first
  lists

## Dependencies

Task P03c ran beside the chain before a Gherkin runner existed, so this card
runs after P01a-bdd, which runs after P08-bdd, and no card waits for it
([order](../bdd-follow-ups.md#order)).

## Behavior scenarios

Every scenario carries `@task-P03c`; B1 to B5 and A3 also carry
`@agent`, because they need the journey checkout that a local session has and
the Buildkite build does not.

- **B1.** Given a pushed commit with no journey entry for `unpolar`,
  when the pre-push hook runs, then JRN-01 fails naming the repository and
  the commit.
- **B2.** Given the skill run for that range, when `make check-journey` runs,
  then it passes, and the newest metrics row names the range's last commit.
- **B3.** Given a `perf-check` record that PERF-09 accepts for the pushed
  commit, when the skill records the range, then the performance cells hold
  the record's path, outcome and delta, and no benchmark ran.
- **B4.** Given no performance record that PERF-09 accepts for the pushed
  commit, when the skill records the range, then the performance cells hold
  `blocked` with the reason, and `make check-journey` passes.
- **B5.** Given a metrics row with a value that lacks its source, when `make
  check-journey` runs, then it fails naming the row and the column.

## Architecture scenarios

- **A1.** Given this repository's tree, when it is searched, then it holds
  no copy of the journey's helpers, and the skill calls them with
  `--repo unpolar`.
- **A2.** Given this repository's Buildkite pipeline, when it is read, then
  no step runs `check-journey`.
- **A3.** Given a fresh session in this repository, when it lists its
  skills, then it discovers `verify-dss-journey` (`@agent`).

## Seeded deviations

On disposable branches:

- Leave JRN-01 out of the pre-push hook: B1 fails.
- Run a benchmark in the skill instead of citing a result: B3 fails.
- Accept a value without a source: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
