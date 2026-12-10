---
id: "039-bdd"
trail: E
repository: et/unpolar/unpolar
depends_on: []
verifies: "039"
status: Merged
merged_into: "039"
---
# 039-bdd. Gherkin scenarios for 039: Extension popup

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `039` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `039`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [039](039-extension-popup.md) shows truthful site status from the
native state and changes it only through typed commands, with no browser
policy or model state of its own, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 039](039-extension-popup.md) and the sources its Read first lists
- [Choosing sites](../../06-plugin-architecture.md#choosing-sites)

## Behavior scenarios

Every scenario carries `@task-039`; B1 to B5 and B7 also carry
`@REQ-SITE-CHOICE`, and B7 `@REQ-COLLECTION-CHOICE`. B1 to B4 and B7 use fixture catalogs and drive the popup
through the accessibility tree.

- **B1.** Given a tab on a fixture site, when the popup opens, then the
  current site comes first, then the other catalog sites, each with its read
  scope and status, and then the switch for all filtering.
- **B2.** Given the popup, when the user turns a site off with its labeled
  switch, then the popup shows the revision the native store committed.
- **B3.** Given a stale response, and separately a conflicting revision,
  when the user switches a site, then the popup shows the conflict and the
  committed state, not the requested one.
- **B4.** Given a missing agreement, and separately denied Safari access,
  when the popup opens, then it shows the matching line of the section 6
  wording table and no site as `On`, and the denied site's switch stays on.
- **B5.** Given a tab whose page no live catalog site matches, when the popup
  opens in real Safari, then it says the page is unsupported and shows no
  current-site entry for it (`@device`).
- **B6.** Given the popup, when its controls are listed through the
  accessibility tree, then none concerns models, training, sync or export.
- **B7.** Given a fake native bridge that reports a fixture site `On` with no
  model active, then with a model active and no active filter, then with
  three active filters, when the popup opens each time, then it shows the
  wording table's collection line, no-filter line and count of 3 in turn;
  with the collection choice `off`, the first two cases show the
  not-collecting lines instead.

## Architecture scenarios

- **A1.** Given a fake native bridge that returns a status the fixture state
  would not produce, when the popup opens through the real background, then
  it shows that status, because the popup decides nothing itself.
- **A2.** Given the popup and the extension in use, when browser storage is
  inspected, then it holds no preference.
- **A3.** Given the commands the popup sends, when CON-01 runs, then Swift
  decodes each as the preference message of task 020.

## Seeded deviations

On disposable branches:

- Show the requested state before the native reply: B3 fails.
- Send an off command when Safari denies a site access: B4 fails.
- Add a model control to the popup: B6 fails.
- Show the no-filter line while no model is active: B7 fails.
- Show "Minus still saves." while collection is off: B7 fails.
- Cache preferences in browser storage: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1 to A3 and the deviations above. Real-site switching is verified by
task 049, not here. The wording table gives the Allow button to an imported
site, which the popup first lists in task 081, so 082a-bdd checks it.
