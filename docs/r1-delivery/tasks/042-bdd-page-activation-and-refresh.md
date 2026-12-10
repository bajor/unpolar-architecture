---
id: "042-bdd"
trail: E
repository: et/unpolar/unpolar
depends_on: []
verifies: "042"
status: Merged
merged_into: "042"
---
# 042-bdd. Gherkin scenarios for 042: Page activation and refresh

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `042` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `042`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [042](042-page-activation-and-refresh.md) keeps unauthorized
pages inert and stops page work when authorization changes, without relying
on a process that stays running, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 042](042-page-activation-and-refresh.md) and the sources its Read
  first lists
- [Activation on a page](../../06-plugin-architecture.md#activation-on-a-page)

## Behavior scenarios

Every scenario carries `@task-042`; B1 to B5 also carry `@REQ-SITE-CHOICE`,
and B7 `@REQ-COLLECTION-CHOICE`.
B1 to B3 and B6 use fixture pages and a fake native bridge.

- **B1.** Given an unauthorized fixture page, when the content script
  starts, then it sends only the authorization handshake and makes no
  content read, creates no observer and shows no control.
- **B2.** Given an authorized page, when the bridge answers a newer
  generation that denies it, then observation stops, transient state is
  dropped and every control is removed.
- **B3.** Given a page hidden while its site was turned off, when it becomes
  visible, then it checks the revision once and starts no content work.
- **B4.** Given the macOS app beside a visible Safari fixture page, when the
  site is turned off in the app, then the page makes no content read after
  the qualified refresh point (`@device`).
- **B5.** Given a new tab opened while the background holds a cached state
  older than a durable change, when the tab starts, then it does no work
  under the cached state (`@device`).
- **B6.** Given the background terminated, when the page is next refreshed,
  then the outcome equals the one with a live background.
- **B7.** Given an authorized fixture page with collection `off` and no
  active filter, when the content script starts, then after the handshake
  it reads nothing and sends no message; with an active filter it reads
  and classifies items but creates no minus control or sample pool; and
  given a page with collection on, when a refresh reports collection off,
  then its minus controls are removed and its sample pool is empty; and
  given the inert page, when it becomes visible after collection was turned
  on in the app, then it starts reading and shows minus controls.

## Architecture scenarios

- **A1.** Given a synthetic feed, when native messages are counted, then
  they stay within the bounds of SITE-01 and PERF-06, with no per-item
  status message.
- **A2.** Given the commit under test, when PERF-05 runs, then the extension
  uses no `Timer` and no `scroll` listener.
- **A3.** Given the content script's imports, when DEP-01 runs, then it
  imports only the shared contracts and the extension's adapters, so the
  activation decision stays native.

## Seeded deviations

On disposable branches:

- Read the page before the handshake answers: B1 fails.
- Keep the controls after a denial: B2 fails.
- Ask the native side for status once per item: A1 fails.
- Keep the sample pool after a refresh reports collection off: B7 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1 to A3 and the deviations above. A mismatch between observed Safari
behavior and task 003 is reported as a finding, not absorbed by a fallback.
