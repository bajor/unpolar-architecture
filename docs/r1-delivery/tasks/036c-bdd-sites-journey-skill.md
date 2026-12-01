---
id: "036c-bdd"
trail: E
repository: et/unpolar/unpolar-sites
depends_on: ["036c"]
verifies: "036c"
status: Planned
---
# 036c-bdd. Gherkin scenarios for 036c: Journey skill for the sites repository

**[user requirement, 2026-12-01 UTC]** Show with Gherkin scenarios that the
merged task [036c](036c-sites-journey-skill.md) records each push of the sites
repository in the
journey with a metrics row, that its performance values cite the
performance skills' results, and that JRN-01 blocks an unrecorded push,
under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 036c](036c-sites-journey-skill.md) and the sources its Read first lists

## Behavior scenarios

Every scenario carries `@task-036c`; B1 to B5 and A3 also carry
`@agent`, because they need the journey checkout that a local session has and
the Buildkite build does not.

- **B1.** Given a pushed commit with no journey entry for `unpolar-sites`,
  when the pre-push hook runs, then JRN-01 fails naming the repository and
  the commit.
- **B2.** Given the skill run for that range, when `make check-journey` runs,
  then it passes, and the newest metrics row names the range's last commit.
- **B3.** Given a pushed range, when the skill records it, then the
  performance cells hold `blocked` with the reason that the product's
  `perf-check` measures the pinned plugins, and no benchmark ran.
- **B4.** Given a performance cell that holds a number, when `make
  check-journey` runs, then it fails, because this repository has no
  performance record to cite.
- **B5.** Given a metrics row with a value that lacks its source, when `make
  check-journey` runs, then it fails naming the row and the column.

## Architecture scenarios

- **A1.** Given this repository's tree, when it is searched, then it holds
  no copy of the journey's helpers, and the skill calls them with
  `--repo unpolar-sites`.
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
