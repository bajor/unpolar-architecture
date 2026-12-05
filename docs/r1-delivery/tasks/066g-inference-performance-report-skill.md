---
id: "066g"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["066c-bdd", "P01a-bdd"]
status: Planned
---
# 066g. Performance report skill for the inference repository

**[user requirement, 2026-12-03 UTC]** A `perf-report` skill records the performance of each push as a report in `github.com/bajor/unpolar-performance`, under `reports/<repo>/` (<https://bajor.github.io/unpolar-performance/raporty.html> lists them): the path it took, its regressions and improvements
in time, memory and CPU use, and every value the performance skills
recorded, each cited by its record path and never measured again (PERF-12).
Each report also tells the story behind the numbers: what each commit of the
push changed and why, and why each regression and improvement happened,
with excerpts of code where they show it.
No other value from this repository enters a report.

**[design choice]** Cards P03c, 066g and 066h give the product, inference
and training repositories this skill right after each is created; the
sites repository gets none ([task P01a](P01a-performance-reports-for-every-repository.md)).
The repository is created in task 066c. Only its follow-up card waits for
this one.

## Read first

- [Agent protocol](../agent-protocol.md)
- [PERF-12](../../20-enforcement.md#203-gate-catalog)
- [Task P01a](P01a-performance-reports-for-every-repository.md): its terms, the chains, metrics rows, report format and helpers
- [Application-specific
  skills](../../21-skills.md#215-application-specific-skills-monorepo-only)
- Where the reports land: <https://github.com/bajor/unpolar-performance/tree/main/reports>, listed at <https://bajor.github.io/unpolar-performance/raporty.html>

## Dependencies

- 066c: the repository, its pipeline, hooks and locked generic skills.
- P01a: the chains in `unpolar-performance`, `reports/metrics/<repo>.csv`, its `scripts/check_reports.py --covers <repo> <sha>` and the helpers in its `scripts/`.

## Deliver

1. Write `.agents/skills/perf-report/SKILL.md` for this repository. Its launch clones `github.com/bajor/unpolar-performance` once and stops when that checkout has changes it did not make; it records, runs the check, commits there, and pushes that commit only after this repository's push succeeds, so a report never names a commit the remote lacks. It records only what P01a's report format allows: this repository's pushes as their own chain under `reports/<repo>/`, through the helpers of `unpolar-performance` with
   `--repo unpolar-inference`. Its reports name every commit of the range
   under `## Changes` and explain each regression and improvement in a
   write-up, as P01a's format asks; no token usage, gate result or review
   finding enters a report. History entries carry no `cause`, so a Why
   read from the diff is **[interpretation]**. The skill carries no copy of
   the helpers.
2. Its doctor checks this repository's origin, the `unpolar-performance` checkout and its push access, and prints the next range for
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
   history, the report has one row, `no record: no metrics history yet`.
4. Add `make check-perf-reports`, which runs `unpolar-performance`'s `scripts/check_reports.py
   --covers unpolar-inference <HEAD> --source .`, to this repository's
   pre-push hook, never to its Buildkite build, which has no checkout of that repository.
   Run it under the stage-I rules of [section
   20.8](../../20-enforcement.md#208-the-inference-repository).

## Verification and evidence

On a disposable branch, push a commit without recording it: the pre-push
hook fails with PERF-12 naming the repository and the commit. Record it with
the skill, and the push passes. Seed a history entry the report does not cite, and separately a report with a token-cost section: `make check-perf-reports` fails naming each. Record a three-commit range in which one
commit slows a `bench/` result past its threshold: `## Changes` names all
three commits, and the regression write-up names that commit, shows its
hunk, tags Why **[interpretation]** and gives the commands that reproduce
it.

## Stop conditions

No value a command cannot reproduce and no estimate: a value that cannot be
measured is `blocked` with its reason. No performance measurement in this
skill. No value other than performance: no commit counts, code size, gate
results, review findings or agent cost. No copy of `unpolar-performance`'s helpers in this repository. Published reports are never rewritten.

## Acceptance

- A fresh session in this repository discovers `perf-report`.
- The repository's first report covers its history from `root` and has its
  metrics rows.
- Every value of the range's history entries is a metrics row, and the report holds no section outside P01a's format.
- `## Changes` names every commit of the range, and every regression and
  improvement has a write-up with its commit, cause and the commands that
  reproduce it.
- `make check-perf-reports` fails for an unrecorded pushed commit and passes
  after the skill records it.
