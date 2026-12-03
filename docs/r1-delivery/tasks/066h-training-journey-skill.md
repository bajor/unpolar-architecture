---
id: "066h"
trail: I
repository: et/unpolar/unpolar-training
depends_on: ["066b-bdd", "P01a-bdd"]
status: Planned
---
# 066h. Performance journey skill for the training repository

**[user requirement, 2026-12-03 UTC]** A `verify-dss-journey` skill
records the performance of each push in the journey repository
`et/unpolar/unpolar-dss`: the path it took, its regressions and improvements
in time, memory and CPU use, and every value the performance skills
recorded, each cited by its record path and never measured again (JRN-01).
Each entry also tells the story behind the numbers: what each commit of the
push changed and why, and why each regression and improvement happened,
with excerpts of code where they show it.
From the training repository the values are every training metric its
history holds; no other value from it enters the journey.

**[design choice]** Cards P03c, 066g and 066h give the product, inference
and training repositories this skill right after each is created; the
sites repository gets none ([task P01a](P01a-journey-for-every-repository.md)).
The repository is created in task 066b. Only its follow-up card waits for
this one.

## Read first

- [Agent protocol](../agent-protocol.md)
- [JRN-01](../../20-enforcement.md#203-gate-catalog)
- [Task P01a](P01a-journey-for-every-repository.md): its terms, the
  performance chains, metrics rows, entry format and helpers
- [Application-specific
  skills](../../21-skills.md#215-application-specific-skills-monorepo-only)
- The architecture repository's skill as of `e7727dc`, the model for this
  one's launch, doctor and push order:
  <https://entire.com/et/unpolar/unpolar-architecture/files/.agents/skills/verify-dss-journey/SKILL.md>

## Dependencies

- 066b: the repository, its pins, hooks and locked generic skills.
- P01a: the journey's performance chains, `metrics/<repo>.csv`, its
  `check.py --covers <repo> <sha>` and the helpers in its `scripts/`.

## Deliver

1. Write `.agents/skills/verify-dss-journey/SKILL.md` for this repository.
   Keep the architecture skill's launch, doctor, isolation and push order,
   and record only what P01a's performance format allows: this repository's
   pushes as their own chain, through the journey's helpers with
   `--repo unpolar-training`, with registers and topic notes only for items
   that cite a metrics row. Its entries name every commit of the range
   under `## Changes` and explain each regression and improvement in a
   write-up, as P01a's format asks; no token usage, gate result or review
   finding enters the journey. History entries carry no `cause`, so a Why
   read from the diff is **[interpretation]**. The skill carries no copy of
   the helpers.
2. Its doctor checks this repository's origin, the journey checkout, the
   `entire` login and the headless browser, and prints the next range for
   `unpolar-training`.
3. Training metrics: its records are the ones P01a's check maps to
   `unpolar-training`. Record every value of every entry the range added to
   `docs/measurements/history/` ([task
   066f](066f-training-metrics-history.md)): the wall time and peak memory
   of `derive` and `check`, the sizes of what `package` writes, the MODEL-05
   divergence numbers, and every field a later command adds to the history,
   each with its threshold. The skill runs after `metrics-history` in the
   pre-push skill order, so the entry exists. Until 066f writes the history,
   the entry has one row, `no record: no metrics history yet`.
4. When the range moves the inference tag pinned in `model-import.lock.json`,
   the entry's Path names the pinned range.
5. Add `make check-journey`, which runs the journey's `scripts/check.py
   --covers unpolar-training <HEAD> --source .`, to this repository's pre-push
   hook, never to its Buildkite build, which has no journey checkout. Run it
   under the stage-T rules of [section
   20.7](../../20-enforcement.md#207-the-training-repository).

## Verification and evidence

On a disposable branch, push a commit without recording it: the pre-push
hook fails with JRN-01 naming the repository and the commit. Record it with
the skill, and the push passes. Seed a history entry the journey entry does
not cite, and separately an entry with a token-cost section: `make
check-journey` fails naming each. Record a three-commit range in which one
commit raises the peak memory of `derive` past its threshold: `## Changes`
names all three commits, and the regression write-up names that commit,
shows its hunk, tags Why **[interpretation]** and gives the commands that
reproduce it.

## Stop conditions

No value a command cannot reproduce and no estimate: a value that cannot be
measured is `blocked` with its reason. No performance measurement in this
skill. No value other than performance and training metrics: no commit
counts, code size, gate results, review findings or agent cost. No value
from a user's data or a user's model: the history holds synthetic fixtures
only (HIST-01), a trained model's measured quality is not a training metric
here (task P01a), and the talk is public. No copy of the journey's helpers in
this repository. Journey entries are never rewritten.

## Acceptance

- A fresh session in this repository discovers `verify-dss-journey`.
- The repository's first entry covers its history from `root` and has its
  metrics rows.
- Every value of the range's history entries is a metrics row, and the
  entry holds no section outside P01a's format.
- `## Changes` names every commit of the range, and every regression and
  improvement has a write-up with its commit, cause and the commands that
  reproduce it.
- `make check-journey` fails for an unrecorded pushed commit and passes
  after the skill records it.
