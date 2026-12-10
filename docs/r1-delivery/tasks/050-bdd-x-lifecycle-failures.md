---
id: "050-bdd"
trail: F
repository: et/unpolar/unpolar
depends_on: []
verifies: "050"
status: Merged
merged_into: "050"
---
# 050-bdd. Gherkin scenarios for 050: X/Instagram isolation and failures

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `050` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `050`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-12-08 UTC]** Verify the merged task
[050](050-x-lifecycle-failures.md) under the
[follow-up protocol](../bdd-follow-ups.md). Run single-site scenarios for
both plugins and paired scenarios in both directions, on task 020a's fixture
route. Cite existing fault cases that already observe these outcomes.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 050](050-x-lifecycle-failures.md) and its Read first sources

## Behavior scenarios

Every scenario carries `@task-050` and `@REQ-SITE-CHOICE`; B1, B3, B6 and B7
also carry `@REQ-REVEAL-PRECEDENCE`, and B3 `@REQ-INFORMED-CONSENT`.

- **B1.** Given pending inference, when the page navigates, goes back/forward,
  edits its text or recycles its node, then a late reply never dims the
  replacement item or view.
- **B2.** Given the same post open in two tabs, when each tab becomes active,
  then each request and presentation stays with its own session, and no
  inactive tab submits item work.
- **B3.** Given pending inference, when the background/native handler stops,
  or the user withdraws the agreement or disables the site in the app,
  then on the next page activation no old reply dims an item, and existing
  dimming is cleared after withdrawal or disablement.
- **B4.** Given both sites on with Safari access, when access to one is
  revoked and its page is activated, then observation stops there and its
  popup row shows `NeedsSafariAccess` with its switch still on; the other
  site can still infer and dim when its tab is active.
- **B5.** Given unreadable markup on one site and a supported fixture on the
  other, when each tab is activated, then only the broken site is `Degraded`
  and the other still infers and dims, without a fallback extractor.
- **B6.** Given dimmed items on both sites, when one site is turned off from
  the popup or app and its pages become active, then it reveals its items
  and reads no new text while the other site's filter still runs. When
  filtering is globally disabled, both sites reveal and submit no new
  inference, including after a pending result arrives.
- **B7.** Given X and Instagram items with equal source-local IDs, distinct
  texts and filters, when an X reply arrives after switching to Instagram,
  then it never dims the Instagram item or displays X's filter there;
  returning to X does not reactivate an earlier activation's result.

## Architecture scenarios

- **A1.** Given a native handler that never replies, when inference ends,
  then requests remain within the bridge and admission bounds and the
  undecided item stays visible; no global retry loop starts.
- **A2.** Given B1 to B7 with extension/native diagnostics captured, when
  output is searched, then none holds fixture text or raw page snapshots.
- **A3.** Given the runbook's unsupported cases for each plugin, when a fresh
  session follows each case, then its outcome matches the runbook (`@agent`).

## Seeded deviations

On disposable branches:

- Bind a late reply to a recycled node: B1 fails.
- Cancel both sites when one loses access or degrades: B4 or B5 fails.
- Ignore global disablement for a pending result: B6 fails.
- Route a reply by source-local ID alone: B7 fails.
- Retry without a bound: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1 to A3 and the deviations above, for both plugin directions.
