---
id: "P01a"
trail: P
repository: et/unpolar/unpolar-dss
depends_on: ["P01"]
status: Planned
---
# P01a. Let the journey record every unpolar repository with objective metrics

**[user requirement, 2026-12-01 UTC]** Every unpolar repository records each
push in the journey repository `et/unpolar/unpolar-dss`, as
`unpolar-architecture` does with its `verify-dss-journey` skill: a narrative
entry and, beside it, a row of objective metrics, each value with its
source. Performance values are the results the performance skills already
wrote, never a new measurement (JRN-01). This card makes the journey accept
more than one repository; cards P03c, 036c, 066g and 066h then give each
repository its skill right after it is created. Its follow-up and P03c wait
for this card, and 036c, 066g and 066h wait for its follow-up.

## Read first

- [Agent protocol](../agent-protocol.md)
- [JRN-01](../../20-enforcement.md#203-gate-catalog)
- The journey's rules and gate as of its commit `adf6a45`:
  <https://entire.com/et/unpolar/unpolar-dss/files/AGENTS.md> and
  `scripts/check.py`
- The architecture repository's skill and helpers as of `e7727dc`:
  <https://entire.com/et/unpolar/unpolar-architecture/files/.agents/skills/verify-dss-journey/SKILL.md>
- Where the performance skills write: [task
  P09](P09-device-performance-history.md) (`perf-check`,
  `performance/measurements/`) and tasks
  [066f](066f-training-metrics-history.md) and
  [069a](069a-inference-metrics-history.md) (`metrics-history`,
  `docs/measurements/history/`)

## Dependencies

- P01: the product repository and its imported architecture. The
  `unpolar-architecture` repository keeps its pushes, and its chain, until the
  owner authorizes its archival there.

## Deliver

1. **One chain per repository.** A new entry is
   `journey/<YYYY-MM-DD>-<repo>-<to7>.md`, its Range line names the
   repository, and `journey/README.md` lists entries by repository. Existing
   entries keep their names and form the `unpolar-architecture` chain.
   `scripts/check.py --covers <repo> <sha>` and `--last-end <repo>` read one
   repository's chain; without a repository they keep meaning
   `unpolar-architecture`, so that repository's skill keeps working. When the
   owner archives it (task P01), its chain closes with one entry saying so.
2. **Objective metrics.** One row per entry in `metrics/<repo>.csv`, written
   by a helper, never by hand. Each value is a number with the command that
   produced it, or `blocked` with its reason. Common columns:
   - range: from, to, first and last author date (UTC);
   - git: commits, commits with an `Entire-Checkpoint` trailer, commits with
     an agent `Co-Authored-By` trailer by model, files changed, lines added
     and removed;
   - size at `to`: tracked lines per file extension;
   - gates at `to`: the `make check` outcome and wall time, test cases and
     Gherkin scenarios counted by the repository's own inventory, `blocked`
     while it has none;
   - review: findings posted and resolved on the trail changes of the range
     (`entire trail finding`);
   - agent cost: tokens of the main sessions and of subagents as separate
     columns, and how many of the referenced checkpoints have data;
   - performance: each repository's skill declares its performance source,
     a record path or `none`; the row holds the path and stated values
     (outcome, and delta against its baseline where the record has one) of
     each record that repository's own gate accepts for `to`, PERF-09 or
     HIST-01. A repository adds columns only through its own card.

   Values that change over time (wall time, token data, review findings)
   also record when they were read.
3. **Shared helpers.** Move the facts, charts, slide-image and metrics
   helpers into this repository's `scripts/`, each taking `--repo`, so every
   repository's skill calls them and carries no copy. Charts get one series
   per repository.
4. **Check.** `check.py` also fails when an entry has no metrics row, a value
   has neither a source nor `blocked` with a reason, or a row names a commit
   its chain does not reach. With `--source <checkout>` it also recomputes
   the git and size columns from that checkout and fails on a difference,
   and fails when a cited performance record is missing at `to`, holds other
   values, or the repository declared `none`. That is the mechanism behind
   "written by a helper" and "never measured again".
5. Back-fill `metrics/unpolar-architecture.csv` with one row per existing
   entry, from the helpers; a value git history can no longer give is
   `blocked`.

## Verification and evidence

Fixture journeys with two repositories: a gap in one chain fails only that
repository; an entry without its metrics row fails; a value without a source
fails; a performance value without a record path fails; `blocked` with a
reason passes. The existing architecture entries pass unchanged.

## Stop conditions

No estimate, and no value without the command that produced it; a value
that cannot be read is `blocked`. No performance number measured by the
journey: a performance value only cites a record the
performance skills wrote. No rewrite of existing entries or register IDs
(the journey's rule 5). No product code.

## Acceptance

- `check.py --covers <sha>` and `--covers unpolar-architecture <sha>` pass
  for the architecture's last recorded commit, and `--covers <other repo>
  <unrecorded commit>` fails naming the repository.
- With `--source`, a hand-edited git column and a performance value that
  differs from its record each fail.
- `metrics/unpolar-architecture.csv` holds one row per existing entry.
- The helpers run with `--repo` from another repository's checkout and write
  only into the journey repository.
