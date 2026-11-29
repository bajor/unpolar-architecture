---
id: "050-bdd"
trail: F
repository: et/unpolar/unpolar
depends_on: ["050"]
verifies: "050"
status: Planned
---
# 050-bdd. Gherkin scenarios for 050: X failure behavior

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that,
after the merged task [050](050-x-lifecycle-failures.md), stale work on the
X path never binds to another item or session, never duplicates a receipt
and never brings back a removed row, and that failures stay local and
truthful, under the [follow-up protocol](../bdd-follow-ups.md). Task 050
added fault cases of its own; cite each one that already observes an outcome
below instead of writing a second one.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 050](050-x-lifecycle-failures.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-050`; B3 also carries `@REQ-INFORMED-CONSENT`
and `@REQ-SITE-CHOICE`, and B4 `@REQ-SITE-CHOICE`.

- **B1.** Given a pending mark on an X post, when the page navigates within
  the single-page app, and in another run goes back and forward, then no
  later fill or reply binds to an item of the new view, and the store holds
  no duplicate receipt.
- **B2.** Given one post open in two tabs, when the user marks it in one tab,
  then each tab's work binds only to its own session, and the store holds
  one operation.
- **B3.** Given a pending operation, when the background or the native
  handler is terminated, and in other runs the user withdraws the agreement
  or turns X off in the app, then nothing commits after the change, and no
  removed row returns after restart.
- **B4.** Given Safari access for X revoked during a session, when the user
  returns to the page, then observation stops, the controls are removed and
  the popup shows X as `NeedsSafariAccess`.
- **B5.** Given X markup the plugin cannot read, when the page loads, then
  the popup shows X as `Degraded`, never as a page with nothing to collect.

## Architecture scenarios

- **A1.** Given a native handler that never replies, when the operation is
  retried, then the fake bridge counts no more requests than task 021's
  bounded retry allows, and the status ends as failed.
- **A2.** Given B1 to B5 with the extension console, native logs and crash
  output captured, when the output is searched, then none holds the fixture
  post's text or a raw page snapshot.
- **A3.** Given the runbook's supported and unsupported X cases, when a fresh
  session follows each unsupported case, then the outcome is the one the
  runbook states (`@agent`).

## Seeded deviations

On disposable branches:

- Bind a late reply to the node's current item after navigation: B1 fails.
- Let a queued write commit after withdrawal: B3 fails.
- Report unreadable markup as an empty page: B5 fails.
- Retry a request without a bound: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
