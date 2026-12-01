---
id: "P01a-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P01a", "P08-bdd"]
verifies: "P01a"
status: Planned
---
# P01a-bdd. Gherkin scenarios for P01a: Journey for every repository

**[user requirement, 2026-12-01 UTC]** Show with Gherkin scenarios that the
merged task [P01a](P01a-journey-for-every-repository.md) keeps one journey
chain per repository, a sourced metrics row per entry and performance values
that cite the performance skills' records, under the
[follow-up protocol](../bdd-follow-ups.md). The journey repository has no
Gherkin runner, so the scenarios live here, as P00-bdd's do, and drive a
checkout of `et/unpolar/unpolar-dss` at P01a's merged commit.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P01a](P01a-journey-for-every-repository.md) and the sources its Read
  first lists

## Dependencies

Task P01a ran before a Gherkin runner existed, so this card runs after
P08-bdd ([order](../bdd-follow-ups.md#order)). Cards 036c, 066g and 066h
wait for it.

## Behavior scenarios

Every scenario carries `@task-P01a` and `@agent`, because each needs the
journey checkout that a local session has and the Buildkite build does not.
Each runs that checkout's `scripts/check.py` on a fixture journey with two
repositories.

- **B1.** Given a gap in repository A's chain, when `--covers A <sha>` and
  `--covers B <sha>` run, then only A's check fails, naming the gap.
- **B2.** Given an entry without its metrics row, when the check runs, then
  it fails naming the entry.
- **B3.** Given a metrics value without its source, and separately a
  performance value without its record path, when the check runs, then each
  fails naming the row and the column.
- **B4.** Given a value `blocked` with a reason, when the check runs, then it
  passes.
- **B5.** Given the journey's entries recorded before P01a, when the check
  runs with and without the repository argument, then they pass unchanged
  as the `unpolar-architecture` chain, and each has a back-filled metrics
  row.
- **B6.** Given a fixture checkout, a metrics row with one git column edited
  by hand, a performance value that differs from its cited record, and a
  number for a repository that declared `none`, when the check runs with
  `--source`, then each fails naming the row and the column.

## Architecture scenarios

- **A1.** Given the helpers run with `--repo` from a checkout of this
  repository, when the files they wrote are listed, then all are inside the
  journey checkout.
- **A2.** Given a fixture range, when the metrics helper runs twice, then
  both rows are equal apart from the columns that record time.

## Seeded deviations

On disposable branches of the journey repository:

- Check every repository against one chain: B1 fails.
- Accept an entry without a metrics row: B2 fails.
- Accept a performance number without a record path: B3 fails.
- Skip the comparison with the checkout: B6 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1, A2 and the deviations above.
