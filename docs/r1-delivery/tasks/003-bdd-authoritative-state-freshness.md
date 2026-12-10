---
id: "003-bdd"
trail: A
repository: et/unpolar/unpolar
depends_on: []
verifies: "003"
status: Merged
merged_into: "003"
---
# 003-bdd. Gherkin scenarios for 003: Consent and site-state freshness

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `003` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `003`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [003](003-authoritative-state-freshness.md) gave every lifecycle
case a bounded refresh mechanism, and that no cached browser state can
authorize collection after durable authorization changes, under the
[follow-up protocol](../bdd-follow-ups.md). The task changed documents only,
so every scenario reads `docs/architecture/` at the commit under test.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 003](003-authoritative-state-freshness.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-003`.

- **B1.** Given the lifecycle cases of task 003 (an app-side change while
  Safari stays visible on macOS, a new tab with a cached background, a return
  from another app, and native or background termination), when each is
  looked up in the freshness contract, then it names a bounded mechanism, a
  gate and the task 023 experiment that closes it.
- **B2.** Given disablement or withdrawal before dispatch, during processing
  and before commit, when each interleaving is looked up, then it names the
  deciding authority and the expected page behavior, and the native check
  immediately before the capture commit decides last.
- **B3.** Given cached browser state, when it is looked up as a source of
  authorization, then it authorizes no durable write after the durable
  authorization changed.
- **B4.** Given the refresh mechanisms, when each is read, then none relies
  on an app-to-page push, constant polling or an always-running app.
- **B5.** Given stopping page extraction and preventing a durable write, when
  both are looked up, then each has its own mechanism and its own gate.

## Architecture scenarios

- **A1.** Given the SITE-01, LEGAL-01 and PERF-06 rows of the catalog, when
  their message counts are compared with the counts the contract proposes,
  then they agree.
- **A2.** Given each Safari assumption the contract lists for task 023, when
  it is read, then it is either marked unverified or cites the task 023
  observation that verified it.
- **A3.** Given the commit under test, when `make check-fast` runs its
  documentation checks, then no link, anchor or REQ reference is broken.

## Seeded deviations

On disposable branches:

- Let cached background state authorize a capture commit: B3 fails.
- Add constant polling as a refresh mechanism: B4 fails.
- Mark a Safari mechanism verified without a task 023 observation: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above. Whether a case needed a narrow owner
decision is judgment, listed in the handoff as having no observation point.
