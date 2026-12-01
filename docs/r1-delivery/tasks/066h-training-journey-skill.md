---
id: "066h"
trail: I
repository: et/unpolar/unpolar-training
depends_on: ["066b-bdd", "P01a-bdd"]
status: Planned
---
# 066h. Journey skill for the training repository

**[user requirement, 2026-12-01 UTC]** Every unpolar repository gets, right
after it is created, a `verify-dss-journey` skill that records each push in
the journey repository `et/unpolar/unpolar-dss`: a narrative entry and a row
of objective metrics, each value with its source. Performance values are the
results the performance skills already wrote, cited by record path and never
measured again (JRN-01). The repository is created in task 066b. Cards P03c,
036c, 066g and 066h do this
for the four repositories. Only its follow-up card waits for this one.

## Read first

- [Agent protocol](../agent-protocol.md)
- [JRN-01](../../20-enforcement.md#203-gate-catalog)
- [Task P01a](P01a-journey-for-every-repository.md): the journey's chains,
  metrics columns and helpers
- [Application-specific
  skills](../../21-skills.md#215-application-specific-skills-monorepo-only)
- The architecture repository's skill as of `e7727dc`, the model for this
  one: <https://entire.com/et/unpolar/unpolar-architecture/files/.agents/skills/verify-dss-journey/SKILL.md>

## Dependencies

- 066b: the repository, its pins, hooks and locked generic skills.
- P01a: the journey's per-repository chains, `metrics/<repo>.csv`, its
  `check.py --covers <repo> <sha>` and the helpers in its `scripts/`.

## Deliver

1. Write `.agents/skills/verify-dss-journey/SKILL.md` for this repository
   from the architecture repository's skill. It records this repository's
   pushes as their own chain, calls the journey's helpers with
   `--repo unpolar-training`, follows the journey's `AGENTS.md` for entries,
   registers and topic notes, and carries no copy of the helpers.
2. Its doctor checks this repository's origin, the journey checkout, the
   `entire` login and the headless browser, and prints the next range for
   `unpolar-training`.
3. Metrics this repository adds to P01a's common columns: the inference tag
   pinned in `model-import.lock.json` at `to`.
4. Performance: declare `docs/measurements/history/` as the source and cite
   the entry that HIST-01 accepts for `to` ([task
   066f](066f-training-metrics-history.md)): its path and values. The skill
   runs after `metrics-history` in the pre-push skill order, so the entry
   exists. Until 066f writes the history, the cells are `blocked: no metrics
   history yet`.
5. Add `make check-journey`, which runs the journey's `scripts/check.py
   --covers unpolar-training <HEAD> --source .`, to this repository's pre-push
   hook, never to its Buildkite build, which has no journey checkout. Run it
   under the stage-T rules of [section
   20.7](../../20-enforcement.md#207-the-training-repository).

## Verification and evidence

On a disposable branch, push a commit without recording it: the pre-push
hook fails with JRN-01 naming the repository and the commit. Record it with
the skill, and the push passes. Seed a value without a source: `make
check-journey` fails naming the row and the column.

## Stop conditions

No value a command cannot reproduce and no estimate: a value that cannot be
measured is `blocked` with its reason. No performance measurement in this
skill. No copy of the journey's helpers in this repository. Journey entries
are never rewritten.

## Acceptance

- A fresh session in this repository discovers `verify-dss-journey`.
- The repository's first entry covers its history from `root` and has its
  metrics row.
- `make check-journey` fails for an unrecorded pushed commit and passes
  after the skill records it.
