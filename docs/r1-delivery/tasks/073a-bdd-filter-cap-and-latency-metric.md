---
id: "073a-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: []
verifies: "073a"
status: Merged
merged_into: "073a"
---
# 073a-bdd. Behavioral spec for 073a: `gen-sites` PSL alignment and `PERF-10` fixture validator

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `073a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` behavioral tests directly inside card `073a`'s PR rather than as a separate blocking PR.

**[user requirement, 2026-11-29 UTC; amended 2026-12-10]** Verify with behavioral
tests that [073a](073a-filter-cap-and-latency-metric.md) wires
`tools/repo gen-sites` to task `073`'s pinned Public Suffix List snapshot,
extends the benchmark/P09 schema to `1, 3` (`floor-mobile`) and `1, 3, 9`
(`floor-mac`) question rows, and qualifies the `make check-filter-latency`
(`PERF-10`) validator on synthetic history fixtures (before real device-history
enforcement activates in task `079`), under the
[inline test protocol](../bdd-follow-ups.md).

## Read first

- [Inline test protocol](../bdd-follow-ups.md)
- [Task 073a](073a-filter-cap-and-latency-metric.md) and the sources its
  Read first lists

## Behavior checks

Every behavioral check carries `@task-073a`; B1 and B2 also carry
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
- **B4.** Given a fixture newest history record that misses a required row
  (`1, 3` on `floor-mobile`; `1, 3, 9` on `floor-mac`) or belongs to other
  code, when `make check-filter-latency` validates the fixture, then `PERF-10`
  fails each, naming the device in the first case (while real device history
  enforcement activates in `079` so `073a` does not prematurely break
  device-lab runs before `074`–`079`).
- **B5.** Given a fixture budget marked `unmeasured: true` and a max-question
  row (`3` on `floor-mobile`, `9` on `floor-mac`) above it, when the fixture
  validator runs, then it fails.
- **B6.** Given the Buildkite step definitions via `GEN-01`, when generated,
  then `PERF-10` has its CI validator/device step on `main`/nightly/release/
  `perf/*` (no local `pre-push` block), and dropping it fails `GEN-01`.

## Architecture checks

- **A1.** Given a change to `perf/budgets.yaml`, when the protected-path
  policy runs on it, then the build waits for a maintainer
  ([section 20.4](../../20-enforcement.md#204-protected-paths)).
- **A2.** Given two records for the exact code in `performance/measurements/`,
  an older one with all required rows (`1, 3` on `floor-mobile`; `1, 3, 9` on
  `floor-mac`) and a newer one missing a required row, when the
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
- Let a record missing a required question row (`1, 3` mobile; `1, 3, 9` Mac) pass: B4 fails.
- Drop the PERF-10 step from the generated steps: B6 fails.
- Remove the snapshot's entry from `licenses.yaml`: A3 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A4 and the deviations above. No check changes
`item_latency_p95_max_ms`: that value is the owner's 5,000 ms
([ADR-0057](../../adr/0057-five-seconds-per-post.md)), and real device-history
enforcement activates in task `079` (`079-bdd` B3), where `PERF-01` and
`PERF-10` run in the product's handler on `floor-mobile` and `floor-mac`.
