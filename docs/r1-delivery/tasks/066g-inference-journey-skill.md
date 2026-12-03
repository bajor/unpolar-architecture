---
id: "066g"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["066c-bdd", "P01a-bdd"]
status: Planned
---
# 066g. Performance journey skill for the inference repository

**[user requirement, 2026-12-03 UTC]** A `verify-dss-journey` skill
records the performance of each push in the journey repository
`et/unpolar/unpolar-dss`: the path it took, its regressions and improvements
in time, memory and CPU use, and every value the performance skills
recorded, each cited by its record path and never measured again (JRN-01).
Each entry also tells the story behind the numbers: what each commit of the
push changed and why, and why each regression and improvement happened,
with excerpts of code where they show it.
No other value from this repository enters the journey.

**[design choice]** Cards P03c, 066g and 066h give the product, inference
and training repositories this skill right after each is created; the
sites repository gets none ([task P01a](P01a-journey-for-every-repository.md)).
The repository is created in task 066c. Only its follow-up card waits for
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

- 066c: the repository, its pipeline, hooks and locked generic skills.
- P01a: the journey's performance chains, `metrics/<repo>.csv`, its
  `check.py --covers <repo> <sha>` and the helpers in its `scripts/`.

## Deliver

1. Write `.agents/skills/verify-dss-journey/SKILL.md` for this repository.
   Keep the architecture skill's launch, doctor, isolation and push order,
   and record only what P01a's performance format allows: this repository's
   pushes as their own chain, through the journey's helpers with
   `--repo unpolar-inference`, with registers and topic notes only for items
   that cite a metrics row. Its entries name every commit of the range
   under `## Changes` and explain each regression and improvement in a
   write-up, as P01a's format asks; no token usage, gate result or review
   finding enters the journey. History entries carry no `cause`, so a Why
   read from the diff is **[interpretation]**. The skill carries no copy of
   the helpers.
2. Its doctor checks this repository's origin, the journey checkout, the
   `entire` login and the headless browser, and prints the next range for
   `unpolar-inference`.
3. Performance: its records are the ones P01a's check maps to
   `unpolar-inference`. Record every value of every entry the range added
   to `docs/measurements/history/` ([task
   069a](069a-inference-metrics-history.md)): the fixture readouts
   `decisions check` reports, which section 29.7 counts as numerical
   validity, and the `bench/` results, each with its threshold. The
   envelope values of `contract/profiles.yaml` are settings, not results:
   Path names each budget-cited record the range added instead
   (BUDGET-03, task P01a). The skill runs after `metrics-history` in the
   pre-push skill order, so the entry exists. Until 069a writes the
   history, the entry has one row, `no record: no metrics history yet`.
4. Add `make check-journey`, which runs the journey's `scripts/check.py
   --covers unpolar-inference <HEAD> --source .`, to this repository's
   pre-push hook, never to its Buildkite build, which has no journey checkout.
   Run it under the stage-I rules of [section
   20.8](../../20-enforcement.md#208-the-inference-repository).

## Verification and evidence

On a disposable branch, push a commit without recording it: the pre-push
hook fails with JRN-01 naming the repository and the commit. Record it with
the skill, and the push passes. Seed a history entry the journey entry does
not cite, and separately an entry with a token-cost section: `make
check-journey` fails naming each. Record a three-commit range in which one
commit slows a `bench/` result past its threshold: `## Changes` names all
three commits, and the regression write-up names that commit, shows its
hunk, tags Why **[interpretation]** and gives the commands that reproduce
it.

## Stop conditions

No value a command cannot reproduce and no estimate: a value that cannot be
measured is `blocked` with its reason. No performance measurement in this
skill. No value other than performance: no commit counts, code size, gate
results, review findings or agent cost. No copy of the journey's helpers in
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
