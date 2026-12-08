---
id: "079-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: ["079"]
verifies: "079"
status: Planned
---
# 079-bdd. Gherkin scenarios for 079: Inference performance and the scroll session

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [079](079-inference-performance-qualification.md) left
repeatable physical evidence for the shipped inference path on every
required device, with measured budgets and no waived gate, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 079](079-inference-performance-qualification.md) and the sources its
  Read first lists

## Behavior scenarios

Every scenario carries `@task-079` and `@REQ-EFFICIENCY`; B1 also carries
`@REQ-RUNTIME-PROMPTS`.

- **B1.** Given the product's handler with the pinned engine on each
  required device, when PERF-01 runs with one fixture filter at the longest
  allowed question and answers and states at the storage window and at the
  median length, then every case passes under section
  29.8's repetition rules (`@device`).
- **B2.** Given a separate 300 s scroll session on X and Instagram on each
  required device, on battery against the paused extension, with stale replies,
  cancellation, tab hide and reopen, lock and unlock and memory pressure,
  when PERF-02 runs, then each site's record holds thermal state, handler
  restarts, coverage and item latency, and evidence for only one site leaves
  R1 qualification incomplete (`@device`).
- **B3.** Given `item_latency_p95_max_ms`, the owner's 5,000 ms
  ([ADR-0057](../../adr/0057-five-seconds-per-post.md)), when PERF-10 runs on each required device,
  then the newest record of each device holds the one-filter
  `item_latency_p95_ms` row for the measured commit, and that row stays
  within the budget (`@device`).
- **B4.** Given a run whose energy figure from the human Power Profiler
  review is missing or inconclusive, when the run ends, then the result is
  blocked, not passed, and no energy figure comes from host timing
  (`@device`).
- **B5.** Given the `decision_runtime` entries the task completed, when
  BUDGET-03 runs, then each value cites an existing measurement record,
  `item_latency_p95_max_ms` cites ADR-0057, and a per-device budget or `max_regression_pct` still
  null blocks `make check-r1-performance` in release mode.

## Architecture scenarios

- **A1.** Given a change to `perf/budgets.yaml`, when the protected-path
  policy runs on it, then the build waits for a maintainer
  ([section 20.4](../../20-enforcement.md#204-protected-paths)).
- **A2.** Given the inference cases, when PERF-09's collection comparisons
  run on the same candidate, then they run unchanged and are reported
  separately from the inference cases.

## Seeded deviations

On disposable branches:

- Add a fixed delay to each decision: B1 fails on the floor iPhone.
- Count a run with inconclusive energy capture as passed: B4 fails.
- Write a `decision_runtime` value other than `item_latency_p95_max_ms`
  without a measurement citation: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1, A2 and the deviations above. The energy figure comes from the human
Power Profiler review that
[section 29.7](../../29-device-performance.md#297-metrics-and-benchmarks)
makes the release method, and the handoff records it once.
