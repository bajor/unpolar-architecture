---
id: "073a"
trail: I
repository: et/unpolar/unpolar
depends_on: ["073-bdd"]
status: Planned
---
# 073a. Enforce one filter per domain and record the latency metric

**[user requirement, 2026-11-29]** A registrable domain holds at most one filter, on every platform, a new one only replaces it, and what that one filter costs per item is a recorded metric with a gate, not an assumption. **[user requirement, 2026-12-05]** On the Mac the filter holds up to three questions, and the floor Mac's device runs also record the per-item latency with three.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0045](../../adr/0045-one-filter-per-domain.md)
- [Filters at inference](../../30-inference-placement.md#305-filters-at-inference), item 9
- [FILTER-02 and PERF-10 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [Device performance history](P09-device-performance-history.md)

## Deliver

1. Bundle the Public Suffix List snapshot at the commit `licenses.yaml`
   pins, unmodified, and build `RegistrableDomain` on it in
   `filter-settings` (section 7). Extend `tools/repo gen-sites` so the site
   catalog records each pattern's domain from the same snapshot, and fails
   when they differ (FILTER-02).
2. Extend the engine benchmark and the task P09 record schema so every
   required device run records `item_latency_p95_ms` with one question per device and, on the floor
   Mac, with three, beside the existing workload rows and tied to the same measured
   commit.
3. Add `make check-filter-latency` (PERF-10): fail when the newest history
   record misses the one-filter row or belongs to other code, and when
   that row exceeds `item_latency_p95_max_ms`, the owner's 5,000 ms
   ([ADR-0057](../../adr/0057-five-seconds-per-post.md)), on any required device. Wire the stage-B step through GEN-01.

## Verification and evidence

`RegistrableDomain` passes every case of the list's `tests/test_psl.txt` at
the pinned commit; a seeded catalog whose pattern names `www.example.com`
with the domain `www.example.com` fails `gen-sites`; a history record
without the one-filter row fails PERF-10 and names the device; with a
fixture budget marked `unmeasured: true`, a seeded over-budget row fails;
the FILTER-02 property tests of task 073 reject a second filter for
`example.com` added from `www.example.com`.

## Stop conditions

Do not change `item_latency_p95_max_ms`: it is the owner's 5,000 ms, and
task 079 verifies it on the devices (BUDGET-03). Do not replace the snapshot with a
label-counting rule, widen a tolerance or mark the metric not applicable to
make a check pass.

## Acceptance

One filter per domain is the shape of the filter revision, every domain
comes from the pinned snapshot, every device run from here on records the
per-item latency with one question, and on the Mac with three, and PERF-10 reads the newest record for
the exact code.
