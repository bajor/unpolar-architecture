---
id: "073a"
trail: I
repository: et/unpolar/unpolar
depends_on: ["073"]
status: Planned
---
# 073a. Enforce the per-site filter cap and record the latency metric

**[user requirement, 2026-11-27]** At most 10 filters run on one site, on every platform, and what the cap costs per item is a recorded metric with a gate, not an assumption.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0039](../../adr/0039-filters-attach-to-sites.md)
- [Filters at inference](../../30-inference-placement.md#305-filters-at-inference), item 9
- [FILTER-02 and PERF-10 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [Device performance history](P09-device-performance-history.md)

## Deliver

1. Add `filter_limits.max_filters_per_site: 10` to `perf/budgets.yaml`, a
   protected path, and extend `tools/repo check-models` so FILTER-02 fails a
   missing value or one above 10 at pre-commit.
2. Extend the engine benchmark and the task P09 record schema so every
   required device run records `item_latency_p95_ms` at 1, 5 and
   `max_filters_per_site` filters per device, beside the existing workload
   rows and tied to the same measured commit.
3. Add `make check-filter-latency` (PERF-10): fail when the newest history
   record misses the row at the cap or belongs to other code, and, once
   `item_latency_p95_max_ms` is set, when the cap row exceeds it on any
   required device. Wire the stage-B step through GEN-01.

## Verification and evidence

A seeded `max_filters_per_site: 11` fails FILTER-02 at pre-commit; a history
record without the cap row fails PERF-10 and names the device; with a fixture
budget marked `unmeasured: true`, a seeded over-budget cap row fails; the
FILTER-02 property tests of task 073 reject an 11th filter on X or on
the second, fixture site while each holds 10.

## Stop conditions

Do not set `item_latency_p95_max_ms`: it is the owner's latency decision and
task 079 derives it (BUDGET-03). Do not lower the cap, widen a tolerance or
mark the metric not applicable to make a check pass.

## Acceptance

The cap exists once, in `perf/budgets.yaml`, FILTER-02 fails a raised or
missing cap, every device run from here on records the per-item latency at
1, 5 and 10 filters, and PERF-10 reads the newest record for the exact code.
