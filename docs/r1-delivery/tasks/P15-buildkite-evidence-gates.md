---
id: "P15"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P14"]
status: Planned
---
# P15. Enforce changelog, scenario, trail and device evidence in Buildkite

**[user requirement, 2026-11-18; amended 2026-12-09 by ADR-0064 and 2026-12-10 by ADR-0065]**
Inspect the Buildkite setup through the connected MCP. CI fails for missing
required changelog updates or missing/failing linked behavioral tests, and runs
device-lab performance checks on the two required floor devices (`floor-mobile`
+ `floor-mac`) on `main`, nightly, release and perf/engine branches (retiring
P13's `verification/history/` files).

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
   changelog check and linked native behavioral tests (`make check-scenarios` /
   `BDD-01`) run on the exact commit (`P13` `verification/history/` files are
   retired by ADR-0064; UX/visual reviews and `STYLE-01` run in nightly or
   release steps).
3. Add a `device-lab` step on `main`, nightly, release and perf/engine branches
   (docs-only excluded, ADR-0064) that runs the delivered workload cases and
   `@device` tests on the two required floor devices (`floor-mobile` +
   `floor-mac`, ADR-0065) under task 017a's per-device locks.
4. No `soft_fail`. Each failure names the rule and file. Validate the YAML with
   `validate_pipeline`.

## Verification and evidence

Push seeded changes: a missing changelog entry, a linked behavioral test that
fails, a missing required `floor-mobile` device record on a perf branch, and a
failing `@device` test in the affected closure. Push one clean change and one
docs-only change (verifying `docs-only` skips device-lab runs).

## Stop conditions

Do not change organization settings, tokens or permissions. A missing queue or
device is an owner action, and the affected step fails rather than passes.

## Acceptance

- Each seeded change produces a failed build naming its rule, and
  `entire trail merge --dry-run --json` reports it unmergeable.
- The clean change produces a passing build that ran every new step.
- The observed Buildkite setup is recorded in the task handoff.
