---
id: "073a-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: ["073a"]
verifies: "073a"
status: Planned
---
# 073a-bdd. Gherkin scenarios for 073a: Per-site filter cap and latency metric

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [073a](073a-filter-cap-and-latency-metric.md) keeps the per-site
filter cap once, at 10, in `perf/budgets.yaml`, and that every device run
records the per-item latency PERF-10 reads for the exact code, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 073a](073a-filter-cap-and-latency-metric.md) and the sources its
  Read first lists

## Behavior scenarios

Every scenario carries `@task-073a`; B1 also carries `@REQ-USER-FILTERS`,
and B2 to B4 carry `@REQ-EFFICIENCY`.

- **B1.** Given `perf/budgets.yaml` with `max_filters_per_site: 11`, and
  another without the value, when the pre-commit hook runs, then FILTER-02
  refuses each commit.
- **B2.** Given a fixture device record that holds `item_latency_p95_ms` at
  1 and `max_filters_per_site` filters but not at 5, when it is validated
  against the task P09 record schema, then it fails naming the missing row.
- **B3.** Given a newest history record that misses the row at the cap for
  one device, and one that belongs to other code, when
  `make check-filter-latency` runs, then PERF-10 fails each, naming the
  device in the first case.
- **B4.** Given a fixture budget marked `unmeasured: true` and a cap row
  above it, when the check runs, then it fails.
- **B5.** Given the generated Buildkite steps, when GEN-01 runs, then PERF-10
  has a stage-B step, and removing it fails GEN-01.

## Architecture scenarios

- **A1.** Given a change to `perf/budgets.yaml`, when the protected-path
  policy runs on it, then the build waits for a maintainer
  ([section 20.4](../../20-enforcement.md#204-protected-paths)).
- **A2.** Given two records for the exact code in `performance/measurements/`,
  an older one with the cap row and a newer one without it, when the check
  runs, then it fails, because PERF-10 reads the newest record of the
  history task P09 created.

## Seeded deviations

On disposable branches:

- Accept `max_filters_per_site: 11`: B1 fails.
- Let a record without the cap row pass: B3 fails.
- Drop the PERF-10 step from the generated steps: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1, A2 and the deviations above. No scenario sets
`item_latency_p95_max_ms`: that value is the owner's, and task 079 derives
it. Real device rows are left to 079-bdd B3, where PERF-01 and PERF-10 first
run in this product's handler on the required devices.
