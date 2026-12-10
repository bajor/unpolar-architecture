---
id: "060-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: []
verifies: "060"
status: Merged
merged_into: "060"
---
# 060-bdd. Gherkin scenarios for 060: Accessibility and compatibility

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `060` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `060`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that every
required matrix row and accessible core action the merged task
[060](060-accessibility-and-compatibility.md) verified has evidence, across
the collection controls and the R1 inference scope, and that a missing row
blocks its tier, under the [follow-up protocol](../bdd-follow-ups.md). The
scenarios drive the apps and the popup through the accessibility tree.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 060](060-accessibility-and-compatibility.md) and the sources its
  Read first lists
- [Compatibility matrix](../../22-apple-verification.md#224-compatibility-matrix-and-performance-decisions)

## Behavior scenarios

Every scenario carries `@task-060`; B2 also carries
`@REQ-REVEAL-PRECEDENCE`.

- **B1.** Given each required row of the compatibility matrix, the minimum
  and current OS and Safari, the iPhone and iPad orientations and the Mac,
  when the R1 core journeys run there, then each row has a recorded result,
  and a row without one blocks its tier (`@device`).
- **B2.** Given VoiceOver on a page with a dimmed item, when the user
  reaches the item, then it announces the covering filter's name and offers
  the reveal action, and after revealing, focus stays on the item.
- **B3.** Given keyboard-only use on the Mac, when the user accepts the
  agreement, switches a site, marks and undoes an item, removes a row and
  confirms remove-all, then each action is reachable and completes.
- **B4.** Given the largest accessibility text size, when the filter
  editor, "Try it", the model screen and the site import preview open, then
  their text scales and every control stays reachable.
- **B5.** Given Polish text and other Unicode content in an item, a filter
  question and a site document's name, when they are shown and announced,
  then they are rendered and read without loss.
- **B6.** Given a confirmed imported site, on while Safari has not granted
  its patterns, when the user follows the app's guidance to press its Allow
  button in the popup and a fake `permissions.request` at the Safari boundary
  grants them, then the site's status changes from `NeedsSafariAccess` to
  `On`.

## Architecture scenarios

- **A1.** Given a required physical row that has only a simulator result,
  when the matrix is evaluated, then the row is reported missing and its
  tier blocked.
- **A2.** Given the built app and extension, when their localizations are
  listed, then they are exactly the agreed locales.
- **A3.** Given the screens this task repaired, when `make visual-check`
  runs, then it passes, so their text sizes still come from the shared
  typography tokens.

## Seeded deviations

On disposable branches:

- Remove the reveal action's accessibility label: B2 fails.
- Give the import preview a fixed font size: B4 fails.
- Let the matrix count a simulator result as the floor iPad row: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above. The human assistive checks that task
060 requires stay recorded human checks; a scenario does not replace them.
Granting access in Safari's own settings after a denial
([section 6](../../06-plugin-architecture.md#official-platform-constraints))
is one of them, recorded once in the handoff, because no automation reaches
those settings
([the not-run record](../../measurements/2026-11-26-section-33-not-run/index.md)).
