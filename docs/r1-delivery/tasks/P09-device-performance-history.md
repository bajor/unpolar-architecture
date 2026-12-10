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
   fields of [task P01a](P01a-performance-reports-for-every-repository.md#terms). Import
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
3. Rule **[amended 2026-12-09 by ADR-0064 and 2026-12-10 by ADR-0065]**:
   physical 2-device runs (`floor-mobile` — iPad or iPhone — plus `floor-mac`)
   of delivered workloads execute on `main`, nightly, release and explicit
   perf/engine branches — never blocking local `pre-push` or docs-only /
   non-app-closure commits. Preserve section 29.8.1's `docs-only` and
   `pre-app` not-applicable outcomes verified from `tools/repo affected`.
4. Extend `make check-r1-performance` to fail on a missing device record, a
   record for other code, a missing baseline or a regression past tolerance.
   It judges, per device and workload, the newest record for the pushed
   code; earlier records are history. It also fails a change that deletes
   or rewrites a record under `performance/measurements/`, compared with the
   merge base; a record the change adds that lacks a record field of task
   P01a or has a value past its threshold, either way, but no `cause`; and
   a change that deletes or rewrites a profile file, or adds one holding an
   identifier as task P01a defines it. Evidence-only commits after the
   tested commit keep the record valid.
5. Create the root `perf-check` skill with `create-verification-skill`: run the
   benchmarks, write records, compare, run section 29.8.1's bounded indirect-risk
   exploration and report. Drop the full-V1 model prerequisites and the option
   to defer devices to CI. It never reports pass for a missing measurement.
   Add its path to `verification_skills` (SKL-02, task P03a).
   **[design choice, 2026-12-03 UTC]** For a value past its threshold,
   either way, it investigates as section 29.8.1 step 4 asks and writes the
   record's `cause` ([task P01a](P01a-performance-reports-for-every-repository.md#terms)).
   From any profile it read it saves the heaviest call paths as a text
   file in `performance/profiles/`, named after the record and registered
   with `performance/measurements/` as `docs` evidence: one line per path
   with its weight, symbols and binary names, without addresses, file
   paths, UUIDs or the run and device details of the export. Profile files
   are not records. The journey takes the Why of each regression and
   improvement from `cause` and shows excerpts of that text.

## Verification and evidence

On the three devices: run one commit twice; seed a launch slowdown and check
that its record's `cause` names the seeding commit; delete one device's
record; change code after recording; add an evidence-only commit; make a
docs-only change. Qualify the skill in fresh sessions, including an
unavailable device.

## Stop conditions

Do not widen tolerances, reuse a baseline across OS or tool versions, replace a
baseline with the candidate or substitute a simulator. A missing device is an
owner action and blocks the trail.

## Acceptance

- `performance/measurements/` holds this task's records for floor iPhone, iPad
  and Mac, each naming its code and its delta against the device baseline.
- The check fails on the seeded slowdown, the deleted record (naming the
  device), the code change, an added record without `command` or with a
  past-threshold value but no `cause`, and a profile file holding a file
  path, and passes after the evidence-only commit.
- The seeded slowdown's record names the seeding commit in `cause`, with
  how the skill showed it.
- The docs-only change requires fresh device runs.
- In fresh sessions `perf-check` refuses to create a trail with a device
  unavailable and reports blocked.
