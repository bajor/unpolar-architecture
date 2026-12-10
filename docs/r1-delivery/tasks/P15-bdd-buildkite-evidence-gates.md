---
id: "P15-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P15"
status: Merged
merged_into: "P15"
---
# P15-bdd. Behavioral spec for P15: Buildkite evidence gates

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P15` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` behavioral tests directly inside card `P15`'s PR rather than as a separate blocking PR.

**[user requirement, 2026-11-29 UTC; amended 2026-12-09 by ADR-0064, 2026-12-10 by ADR-0065 and ADR-0067]**
Verify with behavioral tests that [P15](P15-buildkite-evidence-gates.md) adds
Buildkite steps that fail with no `soft_fail` on missing changelog or
missing/failing native behavioral tests, and generate disabled `device-lab`
step templates for the two required floor devices (`floor-mobile` + `floor-mac`,
activated and live-tested in task `017b`) by calling the same `make` targets
as local workflows, under the [inline test protocol](../bdd-follow-ups.md).

## Read first

- [Inline test protocol](../bdd-follow-ups.md)
- [Task P15](P15-buildkite-evidence-gates.md) and the sources its Read
  first lists

## Behavior checks

Every behavioral check carries `@task-P15`.

- **B1.** Given the `unpolar` pipeline files, when they are read, then they
  hold active steps for the changelog check, linked native behavioral tests
  (`make check` / `BDD-01`), and nightly/release `visual-check` (`STYLE-01`),
  plus the generator template for `main`/nightly/release/`perf/*` `device-lab`
  checks (`floor-mobile` + `floor-mac`, ADR-0065; activated on `main` in
  `017b`); no step sets `soft_fail`, and standalone verification-history files
  are absent.
- **B2.** Given a missing changelog entry or a failing linked native behavioral
  test, when the `make` targets those steps call run on each, then each fails
  naming its rule and file.
- **B3.** Given a missing `floor-mobile` record in a fixture perf-branch run,
  when the device-record target runs, then it fails naming the device
  (`floor-mobile`).
- **B4.** Given a clean change, when every applicable PR step's target runs on
  it, then each passes (and a docs-only change skips `device-lab` steps cleanly).
- **B5.** Given the `device-lab` step template (`017b` activates live queue
  execution), when it generates selections for delivered workload cases and
  `@device` tests of the affected closure, then the generated command acquires
  task `017a`'s per-device OS lockfile for each device it uses (`@device`).
- **B6.** Given fixture changes to a module that has a `@device` test and to
  one that has none, when the `device-lab` selection command lists what it will
  run, then it selects only that module's `@device` tests (`BDD-01`).

## Architecture checks

- **A1.** Given each new step, when its command is read, then it is one
  task P14 `make` target, and the pipeline files hold no check logic.
- **A2.** Given the `device-lab` step template, when its queue and target are
  read, then it targets the `device-lab` queue (activated in `017b`), and
  exclusion comes from the shared OS per-device lockfile (`017a`), not Buildkite
  concurrency alone.

## Seeded deviations

On disposable branches:

- Set `soft_fail` on the behavioral-coverage step: B1 fails.
- Inline the changelog check in the pipeline file: A1 fails.
- Let the device-record target accept a missing `floor-mobile` record: B3 fails.
- Make the `device-lab` step run workload cases only, ignoring `@device` tests:
  B6 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1, A2 and the deviations above.
