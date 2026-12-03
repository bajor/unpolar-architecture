---
id: "P03c"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P03a", "P01a"]
status: Planned
---
# P03c. Performance journey skill for the product repository

**[user requirement, 2026-12-03 UTC]** A `verify-dss-journey` skill
records the performance of each push in the journey repository
`et/unpolar/unpolar-dss`: the path it took, its regressions and improvements
in time, memory and CPU use, and every value the performance skills
recorded, each cited by its record path and never measured again (JRN-01).
Each entry also tells the story behind the numbers: what each commit of the
push changed and why, and why each regression and improvement happened,
with excerpts of code and profiles where they show it.
No other value from this repository enters the journey.

**[design choice]** Cards P03c, 066g and 066h give the product, inference
and training repositories this skill right after each is created; the
sites repository gets none ([task P01a](P01a-journey-for-every-repository.md)).
The repository is created in task P01; like P03b, this card runs after
P03a, because it needs skill discovery (P03) and the `verification_skills`
registration (P03a). Only its follow-up card waits for this one.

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

- P01: the repository and the `make` targets.
- P03 and P03a: skill discovery and SKL-02's `verification_skills`.
- P01a: the journey's performance chains, `metrics/<repo>.csv`, its
  `check.py --covers <repo> <sha>` and the helpers in its `scripts/`.

## Deliver

1. Write `.agents/skills/verify-dss-journey/SKILL.md` for this repository.
   Keep the architecture skill's launch, doctor, isolation and push order,
   and record only what P01a's performance format allows: this repository's
   pushes as their own chain, through the journey's helpers with
   `--repo unpolar`, with registers and topic notes only for items that cite
   a metrics row. Its entries name every commit of the range under
   `## Changes` and explain each regression and improvement in a write-up,
   as P01a's format asks; no token usage, gate result or review finding
   enters the journey. The skill carries no copy of the helpers. If task
   P01's import holds the architecture repository's copy of the skill or its
   helpers, delete that copy in this change.
2. Its doctor checks this repository's origin, the journey checkout, the
   `entire` login and the headless browser, and prints the next range for
   `unpolar`.
3. Performance: its records are the ones P01a's check maps to `unpolar`.
   Record every value of every record the range added under
   `performance/measurements/` (PERF-09 and PERF-10, [task
   P09](P09-device-performance-history.md)), failing runs included: for each
   device class and workload the latency, CPU time, kernel peak footprint,
   work counts, file growth, responsiveness, energy and thermal values the
   record holds ([section
   29.8.1](../../29-device-performance.md#2981-r1-pre-publication-regression-check)), with its
   baseline, delta, threshold and outcome. Path names each budget-cited
   record the range added (BUDGET-03, task P01a). Each write-up takes its
   Why from the cited record's `cause` and may show an excerpt of the
   profile file `perf-check` saved with it (task P09). The skill runs after
   `perf-check` in the pre-push skill order, so the records exist. Until
   P09 writes records, the entry has one row, `no record: no performance
   records yet`.
4. When the range moves the pin of the sites package or the inference tag,
   the entry's Path names the pinned range, so a regression a plugin or the
   engine brought shows where it came from.
5. Add `make check-journey`, which runs the journey's `scripts/check.py
   --covers unpolar <HEAD> --source .`, to this repository's pre-push hook,
   never to its Buildkite build, which has no journey checkout. The hook is
   task P01's. Register the skill path in `verification_skills` (SKL-02) and
   list it in the root `AGENTS.md` pre-push skill runs.

## Verification and evidence

On a disposable branch, push a commit without recording it: the pre-push
hook fails with JRN-01 naming the repository and the commit. Record it with
the skill, and the push passes. Seed a `perf-check` record the entry does
not cite, and separately an entry with a token-cost section: `make
check-journey` fails naming each. Record a three-commit range in which one
commit seeds a launch slowdown: `## Changes` names all three commits, and
the regression write-up names the seeded commit, shows its hunk, takes Why
from the record's `cause` and gives the commands that reproduce it.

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
- Every value of the range's `perf-check` records is a metrics row, and the
  entry holds no section outside P01a's format.
- `## Changes` names every commit of the range, and every regression and
  improvement has a write-up with its commit, cause and the commands that
  reproduce it.
- `make check-journey` fails for an unrecorded pushed commit and passes
  after the skill records it.
