---
id: "P15-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P15"
status: Merged
merged_into: "P15"
---
# P15-bdd. Gherkin scenarios for P15: Buildkite evidence gates

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P15` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P15`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P15](P15-buildkite-evidence-gates.md) added Buildkite steps
that fail, with no `soft_fail`, on missing changelog, scenario,
verification and device evidence, by calling the same `make` targets as
the hooks, under the [follow-up protocol](../bdd-follow-ups.md). The
scenarios run those targets and read the pipeline files, the local
equivalents of the hosted builds; the hosted builds and the merge dry-run
stay recorded evidence of task P15
([scenario rules](../bdd-follow-ups.md#scenario-rules)).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P15](P15-buildkite-evidence-gates.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-P15`.

- **B1.** Given the `unpolar` pipeline files, when they are read, then they
  hold a step for the changelog check, the linked scenarios, the
  verification record, the device records of all three devices and, per
  affected app, the UX report, the visual report and `visual-check`; and no
  step sets `soft_fail`.
- **B2.** Given a missing changelog entry, a failing linked scenario, code
  changed after the evidence record and a record bound to another change,
  when the `make` targets those steps call run on each, then each fails
  naming its rule and file.
- **B3.** Given a missing iPad record, and separately a missing visual
  report, when the device-record and per-app report targets run, then each
  fails naming the device or the app.
- **B4.** Given a clean change, when every new step's target runs on it,
  then each passes.
- **B5.** Given the device-lab step's target, when it runs the delivered
  workload cases and the `@device` scenarios of the affected closure on the
  lab Mac, then it holds task 017a's per-device lock for each device it uses
  (`@device`).
- **B6.** Given fixture changes to a module that has a `@device` scenario and
  to one that has none, when the device-lab step's target lists what it will
  run, then it lists that module's `@device` scenarios other than those
  tagged `@agent` or `@release`, and no scenario of an unaffected module
  (BDD-01).

## Architecture scenarios

- **A1.** Given each new step, when its command is read, then it is one
  task P14 `make` target, and the pipeline files hold no check logic.
- **A2.** Given the device-lab step, when its queue and its target are
  read, then it runs on the device-lab queue, and its exclusion comes from
  the per-device locks, not from Buildkite concurrency alone.

## Seeded deviations

On disposable branches:

- Set `soft_fail` on the scenario step: B1 fails.
- Inline the changelog check in the pipeline file: A1 fails.
- Let the device-record target accept a missing iPad record: B3 fails.
- Make the device-lab step run the workload cases only: B6 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1, A2 and the deviations above.
