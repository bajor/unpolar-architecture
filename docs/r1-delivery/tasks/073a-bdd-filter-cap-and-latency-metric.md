---
id: "073a-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: []
verifies: "073a"
status: Merged
merged_into: "073a"
---
# 073a-bdd. Gherkin scenarios for 073a: One filter per domain and latency metric

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `073a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `073a`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [073a](073a-filter-cap-and-latency-metric.md) takes every
registrable domain, in the filter revision and in the generated site
catalog, from the one pinned Public Suffix List snapshot, and that every
device run records the one-filter per-item latency PERF-10 reads for the
exact code, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 073a](073a-filter-cap-and-latency-metric.md) and the sources its
  Read first lists

## Behavior scenarios

Every scenario carries `@task-073a`; B1 and B2 also carry
`@REQ-USER-FILTERS`, and B3 to B5 `@REQ-EFFICIENCY`.

- **B1.** Given fixture sites on `bbc.co.uk`, `nhs.co.uk`, `alice.github.io`
  and `bob.github.io`, with filters for `bbc.co.uk` and `alice.github.io`,
  when the user adds a filter from pages on `nhs.co.uk`, `bob.github.io` and
  `news.bbc.co.uk`, then the first two are accepted as other domains and the
  third is refused naming the `bbc.co.uk` filter, because domains come from
  the pinned snapshot with its private section.
- **B2.** Given the committed site catalog, when `tools/repo gen-sites`
  regenerates it from the pinned snapshot and canonical domain aliases
  (`twitter.com -> x.com`, ADR-0064 decision 13), then each pattern records its
  canonical domain (`x.com` for X, `instagram.com` for Instagram) and the
  result equals the committed catalog (FILTER-02).
- **B3.** Given a fixture device record that holds `item_latency_p95_ms` at
  `1, 3` questions for `floor-mobile` or `1, 3, 9` for `floor-mac` (ADR-0066),
  when a required row is omitted on either device, validation against the task
  P09 record schema fails naming the device and missing question count.
- **B4.** Given a newest history record that misses a required row (`1, 3` on
  `floor-mobile`; `1, 3, 9` on `floor-mac`) or belongs to other code, when
  `make check-filter-latency` runs, then PERF-10 fails each, naming the device
  in the first case.
- **B5.** Given a fixture budget marked `unmeasured: true` and a max-question
  row (`3` on `floor-mobile`, `9` on `floor-mac`) above it, when the check
  runs, then it fails.
- **B6.** Given the generated Buildkite steps, when GEN-01 runs, then PERF-10
  has a stage-B step, and removing it fails GEN-01.

## Architecture scenarios

- **A1.** Given a change to `perf/budgets.yaml`, when the protected-path
  policy runs on it, then the build waits for a maintainer
  ([section 20.4](../../20-enforcement.md#204-protected-paths)).
- **A2.** Given two records for the exact code in `performance/measurements/`,
  an older one with the one-filter row and a newer one without it, when the
  check runs, then it fails, because PERF-10 reads the newest record of the
  history task P09 created.
- **A3.** Given the bundled snapshot, when LIC-01 runs, then it is
  `approved` in `licenses.yaml`, and removing that entry fails the check.
- **A4.** Given the commit under test, when the repository is searched for
  domain rules, then no code counts labels or lists suffixes outside the
  pinned snapshot.

## Seeded deviations

On disposable branches:

- Read the snapshot without its private section: B1 fails.
- Record each pattern's host as its domain in `gen-sites`: B2 fails.
- Let a record without the one-filter row pass: B4 fails.
- Drop the PERF-10 step from the generated steps: B6 fails.
- Remove the snapshot's entry from `licenses.yaml`: A3 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A4 and the deviations above. No scenario changes
`item_latency_p95_max_ms`: that value is the owner's 5,000 ms
([ADR-0057](../../adr/0057-five-seconds-per-post.md)), and task 079 verifies it. Real device rows are left to 079-bdd B3, where PERF-01 and PERF-10 first
run in this product's handler on the required devices. The handoff cites
task 073a's own `tests/test_psl.txt` run and its seeded `gen-sites`
mismatch instead of repeating them.
