---
id: "010-bdd"
trail: B
repository: et/unpolar/unpolar
depends_on: []
verifies: "010"
status: Merged
merged_into: "010"
---
# 010-bdd. Gherkin scenarios for 010: Source-quality gates

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `010` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `010`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [010](010-source-quality-gates.md) fails source-policy
violations with file and rule ID while vendored source and its upstream
notices stay accepted, under the [follow-up protocol](../bdd-follow-ups.md).
CMT-01 is task 010a's, so 010a-bdd checks it.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 010](010-source-quality-gates.md) and the sources its Read first lists

## Behavior scenarios

Every scenario carries `@task-010` and runs on fixture files; B4 also carries
`@REQ-FREE`.

- **B1.** Given a hand-written file of 1,001 lines, when `make check-fast`
  runs, then SIZE-01 fails naming the file; a file of 1,000 lines passes.
- **B2.** Given an inline lint disable, and separately a malformed source
  file, when the linters and formatters run as `make check-fast` runs them,
  then each fails naming the file and the rule, and the malformed file is not
  skipped.
- **B3.** Given a vendored third-party file of 1,001 lines, marked
  `linguist-vendored` in `.gitattributes`, that keeps its upstream legal
  notice, when `make check-fast` runs, then it passes with the
  notice unchanged, because SIZE-01 counts owned hand-written files only.
- **B4.** Given a fixture that imports StoreKit, and another that depends on
  a Premium API, when `tools/repo check-graph` runs, then FREE-01 rejects both
  naming the import, and the positive fixtures build without a purchase.
- **B5.** Given declared edges in which a feature depends on another
  feature's `Application` layer, and a dependency cycle, when
  `tools/repo check-graph` runs, then DEP-01 fails naming the edge.

## Architecture scenarios

- **A1.** Given the seeded StoreKit import, when `make check-fast` runs, then
  the FREE-01 failure comes from `tools/repo check-graph`, the one command
  that owns DEP-01 and FREE-01.
- **A2.** Given a staged first-party Python file with a comment, when
  `make check-fast` runs, then no `tools/repo` command reports it: CMT-01
  has one checker, the shared `comments` check that task 010a wires in
  ([section 20.5](../../20-enforcement.md#205-zero-comment-rule-cmt-01)).
- **A3.** Given a diff that loosens the lint configuration, when the
  protected-path policy check runs on it, then it reports the configuration
  file as protected (POL-01).

## Seeded deviations

On disposable branches:

- Skip files the parser cannot read: B2 fails.
- Count vendored files in SIZE-01: B3 fails.
- Drop StoreKit from the banned imports: B4 fails.
- Add a comment scanner to `tools/repo`: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
