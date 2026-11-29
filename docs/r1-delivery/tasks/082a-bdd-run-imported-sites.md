---
id: "082a-bdd"
trail: J
repository: et/unpolar/unpolar
depends_on: ["082a"]
verifies: "082a"
status: Planned
---
# 082a-bdd. Gherkin scenarios for 082a: Run imported sites through the pinned engine

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [082a](082a-run-imported-sites.md) runs an imported site through
the same host as a bundled plugin, only while the site is on and granted,
and never for a broader pattern than its document declares, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 082a](082a-run-imported-sites.md) and the sources its Read first
  lists
- [Activation on a page](../../06-plugin-architecture.md#activation-on-a-page)

## Behavior scenarios

Every scenario carries `@task-082a` and `@REQ-IMPORTED-SITES`; B2 and B4
also carry `@REQ-SITE-CHOICE`, B1 `@REQ-REVEAL-PRECEDENCE` and B3
`@REQ-MINUS-UNDO`.

- **B1.** Given an imported fixture document that is on and granted, with an
  active fixture filter of its site, when its fixture page loads, then an
  item the filter covers is dimmed with the filter's name, and revealing it
  shows the item.
- **B2.** Given the same imported site turned off, when its fixture page
  loads a 200-item feed, then no unpolar content script is registered for
  it, no item is extracted, no native message is sent and no minus control
  appears.
- **B3.** Given an imported site that is on, when the user marks an item
  after scrolling past unmarked ones, then exactly one OK sample is
  collected, from an item that left the viewport unmarked, and the stored
  text equals what a bundled plugin stores for the same text (PAIR-01,
  BUDGET-04).
- **B4.** Given a confirmed import that is on and `NeedsSafariAccess`, when
  the user presses its Allow button in the popup, and in another run turns
  it off and on there, then each handler asks Safari for exactly that
  document's patterns; when access is denied, the site stays
  `NeedsSafariAccess` with its switch on and the engine is not registered.
- **B5.** Given an imported document whose rule matches nothing on its
  fixture page, when the page loads, then the site's status shows
  `Degraded` and nothing on the page is dimmed.
- **B6.** Given the engine registered for an imported site that is on, when
  Safari restarts, then the registration survives, and a site turned off
  before the restart stays unregistered (`@device`).

## Architecture scenarios

- **A1.** Given the commit under test, when DEP-01 runs, then only the
  `content-filtering` host imports the site-document engine, and only from
  the sites package at the pinned tag.
- **A2.** Given the built extension, when PERF-04 measures it, then the
  engine's content script is within its own byte cap.
- **A3.** Given a fixture diff that moves the sites pin, when the
  protected-path policy check runs on it, then it reports the pin as
  protected, so the build waits for a maintainer (POL-01, PKG-01).
- **A4.** Given the built extension and app, when SITE-02's lint and build
  inspection run, then they find no `eval`, `new Function`, `Blob` or
  `data:` script URL, no `scripting.executeScript` with imported text and no
  dynamic import of stored text.

## Seeded deviations

On disposable branches:

- Register the engine for an imported site that is off: B2 fails.
- Collect a second OK sample for one mark: B3 fails.
- Request the manifest's whole optional host pattern: B4 fails.
- Turn the site off when Safari's prompt is declined: B4 fails.
- Treat the engine's `Degraded` report as a healthy page: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A4 and the deviations above.
