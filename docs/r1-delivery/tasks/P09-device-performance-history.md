---
id: "P09"
trail: P
repository: et/unpolar/unpolar
depends_on: ["018-bdd"]
status: Planned
---
# P09. Record device performance history before every trail

**[user requirement, 2026-11-18]** A root skill requires fresh benchmarks on the
physical iPhone, iPad and MacBook before every trail, records results, per-device
baselines and regression deltas in `performance/measurements/`, ties each result
to the code tested, and blocks trail creation when a result is missing.

## Read first

- [Agent protocol](../agent-protocol.md)
- [R1 pre-publication check](../../29-device-performance.md#2981-r1-pre-publication-regression-check)
- [Validation protocol](../../29-device-performance.md#298-validation-protocol-and-pass-or-fail)
- [Required devices](../../29-device-performance.md#295-device-coverage)
- [Local skills](../../21-skills.md#215-application-specific-skills-monorepo-only)

## Dependencies

- 018: the first runnable apps, `make check-r1-performance` and the initial
  physical baseline. 017a: devices, executor and per-device locks.
- P03: vendored `create-verification-skill`. This task absorbs task 026b.

## Deliver

1. Create `performance/measurements/` and register it as a `docs` evidence
   module. One record per run: device class, OS and tool versions, workload
   case, raw samples, statistics, budget and outcome, the baseline record it
   was compared with, and the tested code: full commit, tree hash excluding
   evidence directories, and build digest. Each value carries the record
   fields of [task P01a](P01a-journey-for-every-repository.md#terms). Import
   task 018's record as the first baseline. Keep device identifiers out.
   **[design choice, 2026-12-03 UTC]** Keep the record of a failing run
   too, and never delete or rewrite a record: a failure stays on record, as
   [section
   29.8](../../29-device-performance.md#298-validation-protocol-and-pass-or-fail)
   lets no diagnostic confirmation erase it.
2. Baseline per device: the latest accepted `main` record with the same device,
   OS, tools and workload. A changed OS or tool records a new baseline
   explicitly, never a comparison. Compute each metric's delta with the noise
   handling of section 29.8 and compare it with `max_regression_pct`.
3. Rule: while a runnable app exists, every trail creation and pushed update
   needs fresh runs of every delivered workload on all three devices for the
   exact code. Remove section 29.8.1's docs-only not-applicable outcome; only a
   commit with no runnable app target records not applicable, which the check
   verifies from the build graph. Update section 29.8.1, PERF-09 and the root
   `AGENTS.md` together.
4. Extend `make check-r1-performance` to fail on a missing device record, a
   record for other code, a missing baseline or a regression past tolerance.
   It judges, per device and workload, the newest record for the pushed
   code; earlier records are history. It also fails a change that deletes
   or rewrites a record under `performance/measurements/`, compared with the
   merge base. Evidence-only commits after the tested commit keep the record
   valid.
5. Create the root `perf-check` skill with `create-verification-skill`: run the
   benchmarks, write records, compare, run section 29.8.1's bounded indirect-risk
   exploration and report. Drop the full-V1 model prerequisites and the option
   to defer devices to CI. It never reports pass for a missing measurement.
   Add its path to `verification_skills` (SKL-02, task P03a).

## Verification and evidence

On the three devices: run one commit twice; seed a launch slowdown; delete one
device's record; change code after recording; add an evidence-only commit; make
a docs-only change. Qualify the skill in fresh sessions, including an
unavailable device.

## Stop conditions

Do not widen tolerances, reuse a baseline across OS or tool versions, replace a
baseline with the candidate or substitute a simulator. A missing device is an
owner action and blocks the trail.

## Acceptance

- `performance/measurements/` holds this task's records for floor iPhone, iPad
  and Mac, each naming its code and its delta against the device baseline.
- The check fails on the seeded slowdown, the deleted record (naming the
  device) and the code change, and passes after the evidence-only commit.
- The docs-only change requires fresh device runs.
- In fresh sessions `perf-check` refuses to create a trail with a device
  unavailable and reports blocked.
