---
id: "P03c-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P03c"
status: Merged
merged_into: "P03c"
---
# P03c-bdd. Gherkin scenarios for P03c: Performance report skill for the product repository

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P03c` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P03c`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-12-03 UTC]** Show with Gherkin scenarios that the
merged task [P03c](P03c-product-performance-report-skill.md) records each push of the
product repository as a report in `unpolar-performance` with performance and the commits and
causes behind it, that every value of its `perf-check` records becomes a
metrics row cited by its path, and that PERF-12 blocks an unrecorded push,
under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P03c](P03c-product-performance-report-skill.md) and the sources its Read first
  lists

## Dependencies

Task P03c ran beside the chain before a Gherkin runner existed, so this card
runs after P01a-bdd, which runs after P08-bdd, and no card waits for it
([order](../bdd-follow-ups.md#order)).

## Behavior scenarios

Every scenario carries `@task-P03c`; B1 to B7 and A3 also carry
`@agent`, because they need the `unpolar-performance` checkout that a local session has and
the Buildkite build does not.

- **B1.** Given a pushed commit with no report for `unpolar`,
  when the pre-push hook runs, then PERF-12 fails naming the repository and
  the commit.
- **B2.** Given the skill run for that range, when `make check-perf-reports` runs,
  then it passes, and the newest metrics rows name the range's last commit.
- **B3.** Given `perf-check` records the range added on three device
  classes, including a failing run before a fix with a value past its
  `max_regression_pct`, when the skill records the range, then every value
  of every record is a row with its path, baseline, delta and outcome, a
  write-up under `## Regressions` names that value's row on its Rows line
  and its record is under `## Failed and blocked`, and no benchmark ran.
- **B4.** Given a range that added no performance record, when the skill
  records it, then its one row is `no record` with the reason, and `make check-perf-reports` passes.
- **B5.** Given a `perf-check` record the range added that no row cites,
  when `make check-perf-reports` runs, then it fails naming the record.
- **B6.** Given a report with a token-cost section, when `make check-perf-reports` runs, then it fails naming the section.
- **B7.** Given a range of three commits in which one seeds a launch
  slowdown, when the skill records it, then `## Changes` names all three
  commits, and the regression write-up names the seeded commit, shows its
  hunk, takes Why from the record's `cause` and gives the commands that
  reproduce it.

## Architecture scenarios

- **A1.** Given this repository's tree, when it is searched, then it holds
  no copy of `unpolar-performance`'s helpers, and the skill calls them with
  `--repo unpolar`.
- **A2.** Given this repository's Buildkite pipeline, when it is read, then
  no step runs `check-perf-reports`.
- **A3.** Given a fresh session in this repository, when it lists its
  skills, then it discovers `perf-report` (`@agent`).

## Seeded deviations

On disposable branches:

- Leave PERF-12 out of the pre-push hook: B1 fails.
- Run a benchmark in the skill instead of citing a result: B3 fails.
- Record only the record that PERF-09 accepts for the pushed commit: B3
  fails.
- Write token usage as a `## Cost` section: B2 fails.
- Run `check-perf-reports` without `--source`: B5 fails.
- Name in `## Changes` only the commits a record measured: B7 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1 to A3 and the deviations above.
