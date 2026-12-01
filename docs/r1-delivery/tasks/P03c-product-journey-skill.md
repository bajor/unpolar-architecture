---
id: "P03c"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P03a", "P01a"]
status: Planned
---
# P03c. Journey skill for the product repository

**[user requirement, 2026-12-01 UTC]** Every unpolar repository gets, right
after it is created, a `verify-dss-journey` skill that records each push in
the journey repository `et/unpolar/unpolar-dss`: a narrative entry and a row
of objective metrics, each value with its source. Performance values are the
results the performance skills already wrote, cited by record path and never
measured again (JRN-01). The repository is created in task P01; like P03b,
this card runs after P03a, because it needs skill discovery (P03) and the
`verification_skills` registration (P03a). Cards P03c, 036c, 066g and 066h do
this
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

- P01: the repository, `modules.yaml` and the `make` targets.
- P03 and P03a: skill discovery and SKL-02's `verification_skills`.
- P01a: the journey's per-repository chains, `metrics/<repo>.csv`, its
  `check.py --covers <repo> <sha>` and the helpers in its `scripts/`.

## Deliver

1. Write `.agents/skills/verify-dss-journey/SKILL.md` for this repository
   from the architecture repository's skill. It records this repository's
   pushes as their own chain, calls the journey's helpers with
   `--repo unpolar`, follows the journey's `AGENTS.md` for entries,
   registers and topic notes, and carries no copy of the helpers. If task
   P01's import holds the architecture repository's copy of the skill or its
   helpers, delete that copy in this change.
2. Its doctor checks this repository's origin, the journey checkout, the
   `entire` login and the headless browser, and prints the next range for
   `unpolar`.
3. Metrics this repository adds to P01a's common columns: lines added and
   removed per component of `modules.yaml`; requirement coverage as TRACE-01
   reports it, `blocked` until task 016 provides it; Gherkin scenarios,
   `blocked` until task P08 qualifies the runner.
4. Performance: declare `performance/measurements/` as the source and cite the
   `perf-check` records that `make check-r1-performance` (PERF-09) accepts for
   `to` ([task P09](P09-device-performance-history.md)): for each record its
   device class, workload, outcome, delta against its baseline and path. The
   skill runs after `perf-check` in the pre-push skill order, so the records
   exist. Until P09 writes records, the cells are `blocked: no performance
   records yet`.
5. Add `make check-journey`, which runs the journey's `scripts/check.py
   --covers unpolar <HEAD> --source .`, to this repository's pre-push hook,
   never to its Buildkite build, which has no journey checkout. The hook is
   task P01's. Register the skill path in `verification_skills` (SKL-02) and
   list it in the root `AGENTS.md` pre-push skill runs.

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
