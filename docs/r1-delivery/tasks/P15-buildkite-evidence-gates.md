---
id: "P15"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P14-bdd"]
status: Planned
---
# P15. Enforce changelog, scenario, trail and device evidence in Buildkite

**[user requirement, 2026-11-18]** Inspect the Buildkite setup through the
connected MCP. CI fails for missing required changelog updates, missing or
failing linked scenarios, and missing, stale or mismatched trail evidence. It
requires performance records from all three devices and passing UX and visual
reports for each affected app.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Pipelines](../../24-buildkite-automation.md#241-pipelines)
- [Queues and hardware](../../24-buildkite-automation.md#243-queues-and-hardware)
- [Settings](../../24-buildkite-automation.md#246-settings)
- [Entire integration](../../24-buildkite-automation.md#247-entire-integration)

## Dependencies

- P01: the connected, required `unpolar` pipeline.
- P14: the shared `make` targets. 017a: the device-lab queue and locks.

## Deliver

1. Record the observed setup through the Buildkite MCP: organization,
   pipelines, clusters, queues and the Entire connection. **[verified]** On
   2026-11-18 the `bajor` organization had no unpolar pipeline and only hosted
   `macos-*` and `linux-*` queues.
2. Add steps to the existing `unpolar` pipeline that call the task P14 targets:
   changelog check; linked scenarios run on the exact commit; verification
   record present, passing and naming this branch and its code (task P13); device
   records from all three devices for that code; and, for each affected app,
   a passing UX report, visual report and `visual-check`.
3. Add a device-lab step that repeats the delivered workload cases and reruns
   the `@device` scenarios of the affected closure that carry neither `@agent`
   nor `@release` (BDD-01) on the pushed revision for each affected app,
   under task 017a's per-device locks.
4. No `soft_fail`. Each failure names the rule and file. Validate the YAML with
   `validate_pipeline`.

## Verification and evidence

Push seeded changes: a missing changelog entry, a linked scenario that fails,
code changed after the evidence record, a record bound to another change, a
missing iPad record, a missing visual report and a failing `@device`
scenario in the affected closure. Push one clean change.

## Stop conditions

Do not change organization settings, tokens or permissions. A missing queue or
device is an owner action, and the affected step fails rather than passes.

## Acceptance

- Each seeded change produces a failed build naming its rule, and
  `entire trail merge --dry-run --json` reports it unmergeable.
- The clean change produces a passing build that ran every new step.
- The observed Buildkite setup is recorded in the task handoff.
