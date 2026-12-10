---
id: "P15"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P14"]
status: Planned
---
# P15. Enforce changelog, scenario, trail and device evidence in Buildkite

**[user requirement, 2026-11-18; amended 2026-12-09 by ADR-0064, 2026-12-10 by ADR-0065 and ADR-0067]**
Inspect the Buildkite setup through the connected MCP (or Buildkite CLI/REST
API if MCP is unavailable in a session). CI fails for missing required changelog
updates or missing/failing linked behavioral tests, and configures `device-lab`
performance steps on the two required floor devices (`floor-mobile` +
`floor-mac`) on `main`, nightly, release and perf/engine branches (activated once
[task 017b](017b-buildkite-device-lab-workers.md) provisions self-hosted
runners).

## Read first

- [Agent protocol](../agent-protocol.md)
- [Pipelines](../../24-buildkite-automation.md#241-pipelines)
- [Queues and hardware](../../24-buildkite-automation.md#243-queues-and-hardware)
- [Settings](../../24-buildkite-automation.md#246-settings)
- [Entire integration](../../24-buildkite-automation.md#247-entire-integration)

## Dependencies

- P01: the connected, required `unpolar` pipeline.
- P14: the shared `make` targets (actual `device-lab` runner execution activates
  later when `017b` lands; host/simulator PR steps run immediately here).

## Deliver

1. Record the observed setup through the Buildkite MCP (or Buildkite CLI/REST
   fallback if MCP is unavailable): organization, pipelines, clusters, queues and
   the Entire connection. **[verified]** On 2026-11-18 the `bajor`
   organization had no unpolar pipeline and only hosted `macos-*` and `linux-*`
   queues.
2. Add steps to the existing `unpolar` pipeline that call the task P14 targets:
   changelog check (`check-changelog`) and linked native behavioral tests
   (`tools/repo check-behavioral-coverage` / `BDD-01`) run on the exact commit
   (UX/visual reviews and `STYLE-01` run in nightly or release steps).
3. Add the `device-lab` pipeline step targeting `main`, nightly, release and
   perf/engine branches (docs-only excluded, ADR-0064) for the two required
   floor devices (`floor-mobile` + `floor-mac`, ADR-0065) under task `017a`'s
   per-device locks; execution of this step activates when task `017b` attaches
   the self-hosted Buildkite `device-lab` workers.
4. No `soft_fail`. Each failure names the rule and file. Validate the YAML with
   `validate_pipeline` (or documented Buildkite CLI/REST validation if MCP is
   unavailable).

## Verification and evidence

Push seeded changes: a missing changelog entry and a linked native behavioral
test that fails on the hosted PR queue (plus, once `017b` is online or mocked
via pipeline-generation unit tests, a missing required `floor-mobile` device
record on a perf branch and a failing `@device` test). Push one clean change
and one docs-only change (verifying `docs-only` skips device-lab steps).

## Stop conditions

Do not change organization settings, tokens or permissions. A missing queue or
device is an owner action, and the affected step fails rather than passes.

## Acceptance

- Each seeded change produces a failed build naming its rule, and
  `entire trail merge --dry-run --json` reports it unmergeable.
- The clean change produces a passing build that ran every new step.
- The observed Buildkite setup is recorded in the task handoff.
