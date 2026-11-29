---
id: "036-bdd"
trail: D
repository: et/unpolar/unpolar
depends_on: ["036"]
verifies: "036"
status: Planned
---
# 036-bdd. Gherkin scenarios for 036: Atomic undo and removal

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [036](036-atomic-undo-and-removal.md) makes undo, removal and
retention expiry durable, and that no stale replay, fill or retry brings
removed content back, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 036](036-atomic-undo-and-removal.md) and the sources its Read first
  lists
- [Retention policy](../../09-data-architecture.md#retention-policy)

## Behavior scenarios

Every scenario carries `@task-036`; B1 and B3 also carry `@REQ-MINUS-UNDO`,
and B2, B5 and B6 carry `@REQ-DATA-VISIBILITY`. Commands go through the
feature's public API against the real store, with injected time.

- **B1.** Given a complete pair, when the user's undo commits, then after
  the store is reopened both payloads are gone and only non-content
  tombstones remain.
- **B2.** Given a complete pair, when one row is removed, then the other row
  remains and the pair reads as incomplete.
- **B3.** Given a pending mark, when it is removed and its late fill
  arrives, then nothing attaches and nothing is restored.
- **B4.** Given a confirmed remove-all racing a replay and a capture from the
  other process, when the store is reopened, then no removed payload is
  reachable from the store or its side files.
- **B5.** Given the default policy, when injected time passes, then nothing
  expires; given a confirmed policy of a positive number of days, when the
  injected time reaches the cutoff exactly, then the whole pair expires
  through the erasure path and is recorded as expired, apart from manual
  removals.
- **B6.** Given an expired pair, when a stale replay with its original
  timestamp arrives, then the pair stays erased and its age is not reset.

## Architecture scenarios

- **A1.** Given the generated CI at the merge commit, when its jobs are
  listed, then the updated local-capture model runs in the FORM-01 job and
  the erasure targets in MUT-01 jobs, and each ran on that commit.
- **A2.** Given the merge commit, when PERF-05 runs, then the extension uses
  no `Timer`, so expiry needs no extension timer or daemon.
- **A3.** Given one pair erased by undo, by removing both rows, by
  remove-all and by expiry, when the store is reopened, then each leaves only
  non-content tombstones and no payload, because one erasure path serves all
  four.

## Seeded deviations

On disposable branches:

- Remove the deletion-generation guard: B3 fails.
- Expire a pair one day before its cutoff: B5 fails.
- Reset a pair's age on replay: B6 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above. The scenarios observe reachability
through the store and its files, not physical erasure from flash or backups.
