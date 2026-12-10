---
id: "075-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: []
verifies: "075"
status: Merged
merged_into: "075"
---
# 075-bdd. Gherkin scenarios for 075: Dim and reveal under the user's control

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `075` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `075`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [075](075-dim-reveal-and-presentation.md) dims a covered item
with the name of its page's domain's filter, and on the Mac of the question,
that covers it, keeps
every covered item revealable, never dims without a current decision and
takes work only from the active tab, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 075](075-dim-reveal-and-presentation.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-075`; B1 to B4 also carry
`@REQ-REVEAL-PRECEDENCE`, B5, B7 and B8 `@REQ-EFFICIENCY`, and B9
`@REQ-USER-FILTERS`.

- **B1.** Given an item covered by a named filter and question on an X or
  Instagram fixture page (ADR-0062, ADR-0066), when the page shows it, then it
  is dimmed with that filter's and question's name and a reveal control; when
  a virtualized DOM container is recycled for a new `itemId` or
  `contentRevision`, dimming is stripped synchronously via `WeakMap`, and a
  late post-timeout decision is cached without dimming a post already visible
  past `timeout` (ADR-0064 decisions 5 and 12).
- **B2.** Given a dimmed item, when the user reveals it and reloads the page
  within the session, then it stays revealed.
- **B3.** Given an item whose decision is missing, stale or unavailable,
  when the page shows it, then it is not dimmed.
- **B4.** Given a presentation command for an older generation that arrives
  after a newer one, when the content script receives it, then it is
  dropped, and a later reveal or site disable is not overridden.
- **B5.** Given two tabs in one window and a second window, when tabs and
  windows are activated in turn, then a fake native bridge receives items
  only from the focused window's active tab while its page is visible, and
  never more than `max_outstanding_per_activation` messages of the current
  activation or `max_outstanding_total` in all.
- **B6.** Given onboarding and Settings, when they are opened, then they show
  the R1 AI notice truthfully describing local on-device inference (no
  collection-only wording in R1; if mobile qualification ever failed, R1 ships
  macOS only per ADR-0064 decision 15).
- **B7.** Given tab A active with two messages outstanding, when the user
  activates tab B and then A again before they are answered, then their
  replies present nothing and none of their items is retried, because they
  carry the earlier activation token.
- **B8.** Given the same switches replayed against the handler with a fake
  `DecisionEngine` at the pinned package's boundary, when it serves them,
  then no waiting item of the earlier activation reaches the engine, the
  item running at the switch is decoded once and later served from the
  cache, and a cached item is answered without waiting for the executor.
- **B9.** Given fixture pages on `x.com` (with alias `twitter.com -> x.com`)
  and `instagram.com`, each canonical domain with its own active filter that
  covers the same synthetic item, when each page shows it, then `x.com` and
  `twitter.com` use the single `x.com` filter while `instagram.com` uses its
  own filter (ADR-0062, ADR-0064 decision 13).

## Architecture scenarios

- **A1.** Given the extension's content script and background code, when
  FILTER-01's lint runs, then no comparison of a probability with a
  threshold exists there, so the TypeScript side applies commands and
  decides nothing ([section 5.3](../../05-monorepo.md#53-layout)).
- **A2.** Given a dimmed item, when its site is turned off in the popup,
  then its dimmed content is revealed at once (REQ-SITE-CHOICE).

## Seeded deviations

On disposable branches:

- Hide a covered item without a reveal control: B1 fails.
- Dim an item whose decision is stale: B3 fails.
- Apply presentation commands without checking their generation: B4 fails.
- Accept item messages from a tab that is not active: B5 fails.
- Apply a reply whose tab is active again under a newer token: B7 fails.
- Decode the waiting items of an earlier activation: B8 fails.
- Name the `x.com` filter on an `instagram.com` page or fail to alias `twitter.com` to `x.com`: B9 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B9, A1, A2 and the deviations above. B8 checks task 072a's handler rules,
which have no observation point before this task sends activation tokens.
