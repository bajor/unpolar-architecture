---
id: "P03c"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P03a", "P01a"]
status: Planned
---
# P03c. Performance report skill for the product repository

**[user requirement, 2026-12-03 UTC]** A `perf-report` skill records the performance of each push as a report in `github.com/bajor/unpolar-performance`, under `reports/<repo>/` (<https://bajor.github.io/unpolar-performance/raporty.html> lists them): the path it took, its regressions and improvements
in time, memory and CPU use, and every value the performance skills
recorded, each cited by its record path and never measured again (PERF-12).
Each report also tells the story behind the numbers: what each commit of the
push changed and why, and why each regression and improvement happened,
with excerpts of code and profiles where they show it.
No other value from this repository enters a report.

**[design choice]** Cards P03c, 066g and 066h give the product, inference
and training repositories this skill right after each is created; the
sites repository gets none ([task P01a](P01a-performance-reports-for-every-repository.md)).
The repository is created in task P01; like P03b, this card runs after
P03a, because it needs skill discovery (P03) and the `verification_skills`
registration (P03a). Only its follow-up card waits for this one.

## Read first

- [Agent protocol](../agent-protocol.md)
- [PERF-12](../../20-enforcement.md#203-gate-catalog)
- [Task P01a](P01a-performance-reports-for-every-repository.md): its terms, the chains, metrics rows, report format and helpers
- [Application-specific
  skills](../../21-skills.md#215-application-specific-skills-monorepo-only)
- Where the reports land: <https://github.com/bajor/unpolar-performance/tree/main/reports>, listed at <https://bajor.github.io/unpolar-performance/raporty.html>

## Dependencies

- P01: the repository and the `make` targets.
- P03 and P03a: skill discovery and SKL-02's `verification_skills`.
- P01a: the chains in `unpolar-performance`, `reports/metrics/<repo>.csv`, its `scripts/check_reports.py --covers <repo> <sha>` and the helpers in its `scripts/`.

## Deliver

1. Write `.agents/skills/perf-report/SKILL.md` for this repository. Its launch clones `github.com/bajor/unpolar-performance` once and stops when that checkout has changes it did not make; it records, runs the check, commits there, and pushes that commit only after this repository's push succeeds, so a report never names a commit the remote lacks. It records only what P01a's report format allows: this repository's pushes as their own chain under `reports/<repo>/`, through the helpers of `unpolar-performance` with
   `--repo unpolar`. Its reports name every commit of the range under
   `## Changes` and explain each regression and improvement in a write-up,
   as P01a's format asks; no token usage, gate result or review finding enters a report. The skill carries no copy of the helpers. If task
   P01's import holds the architecture repository's copy of the skill or its
   helpers, delete that copy in this change.
2. Its doctor checks this repository's origin, the `unpolar-performance` checkout and its push access, and prints the next range for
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
   P09 writes records, the report has one row, `no record: no performance
   records yet`.
4. When the range moves the pin of the sites package or the inference tag,
   the report's Path names the pinned range, so a regression a plugin or the
   engine brought shows where it came from.
5. Add `make check-perf-reports`, which runs `unpolar-performance`'s `scripts/check_reports.py
   --covers unpolar <HEAD> --source .`, to this repository's pre-push hook,
   never to its Buildkite build, which has no checkout of that repository. The hook is
   task P01's. Register the skill path in `verification_skills` (SKL-02) and
   list it in the root `AGENTS.md` pre-push skill runs.

## Verification and evidence

On a disposable branch, push a commit without recording it: the pre-push
hook fails with PERF-12 naming the repository and the commit. Record it with
the skill, and the push passes. Seed a `perf-check` record the report does not cite, and separately a report with a token-cost section: `make check-perf-reports` fails naming each. Record a three-commit range in which one
commit seeds a launch slowdown: `## Changes` names all three commits, and
the regression write-up names the seeded commit, shows its hunk, takes Why
from the record's `cause` and gives the commands that reproduce it.

## Stop conditions

No value a command cannot reproduce and no estimate: a value that cannot be
measured is `blocked` with its reason. No performance measurement in this
skill. No value other than performance: no commit counts, code size, gate
results, review findings or agent cost. No copy of `unpolar-performance`'s helpers in this repository. Published reports are never rewritten.

## Acceptance

- A fresh session in this repository discovers `perf-report`.
- The repository's first report covers its history from `root` and has its
  metrics rows.
- Every value of the range's `perf-check` records is a metrics row, and the report holds no section outside P01a's format.
- `## Changes` names every commit of the range, and every regression and
  improvement has a write-up with its commit, cause and the commands that
  reproduce it.
- `make check-perf-reports` fails for an unrecorded pushed commit and passes
  after the skill records it.
