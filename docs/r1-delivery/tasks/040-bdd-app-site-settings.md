---
id: "040-bdd"
trail: E
repository: et/unpolar/unpolar
depends_on: []
verifies: "040"
status: Merged
merged_into: "040"
---
# 040-bdd. Gherkin scenarios for 040: App site settings

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `040` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `040`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [040](040-app-site-settings.md) lets the app and the popup change
the same native settings with the same scopes and states, without a copy of
the policy or a companion that must keep running, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 040](040-app-site-settings.md) and the sources its Read first lists
- [Freshness contract](003-authoritative-state-freshness.md)

## Behavior scenarios

Every scenario carries `@task-040`; B1 to B5 also carry `@REQ-SITE-CHOICE`
and B6 `@REQ-COLLECTION-CHOICE`, and B7 `@REQ-EFFICIENCY`. They use a shared
fixture catalog and store and drive the iOS and macOS apps through the
accessibility tree.

- **B1.** Given a site turned off in the app's Settings, when the popup
  opens, then it shows the same committed revision and status.
- **B2.** Given a change made in the popup, when the app relaunches, then
  its Settings show that change.
- **B3.** Given the app and the popup saving conflicting changes, when both
  commit, then one succeeds and the other shows the conflict with the
  committed state.
- **B4.** Given denied, and separately unknown, Safari access, when Settings
  open, then they show the same guidance and status as the popup.
- **B5.** Given a site turned off in Settings, when the screen describes the
  effect, then no text promises that open pages change at once.
- **B6.** Given collection on and synthetic collected rows, when the user
  turns collection off in Settings and confirms without removal, then the
  choice is `off` and a store query returns every row; in another run,
  choosing removal in the same confirmation leaves none.
- **B7.** Given a fresh install and the example `decision_wait`, when
  Settings open, then the timeout is 5 s, the window 10 posts and the cache
  2,000 entries; when the user sets the timeout to 2 or 31 s, the window
  to 0 or 11 or the cache to 99 or 10,001, then the value is refused and
  the stored setting is unchanged; when the user sets
  the window to 3, then at most three posts below the screen are eligible,
  none of them asked while visible work waits or runs. No sync record holds the setting. When the
  user opens each information button, then it explains expired work and
  late results, the visible posts first, the lookahead right after them
  and idle prefetch, or the cache bounds
  and eviction
  ([ADR-0057](../../adr/0057-five-seconds-per-post.md)).

## Architecture scenarios

- **A1.** Given the app after B1 and B2, when its containers are inspected,
  then it holds no private copy of the preferences.
- **A2.** Given the app closed, when the popup changes a site, then the
  change commits and no helper process of the app is running.
- **A3.** Given the commit under test, when DEP-01 runs, then the app targets
  import `filter-settings` only through its `Composition` entry point.

## Seeded deviations

On disposable branches:

- Keep an app-private copy of the preferences: A1 fails.
- Show the requested state before the store commits: B3 fails.
- Import `filter-settings` Domain from the app target: A3 fails.
- Erase the rows when collection is turned off without removal: B6 fails.
- Accept a window of 11, or sync a setting: B7 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1 to A3 and the deviations above. Page refresh and native rejection
belong to tasks 042 and 043, and real X switching to task 049.
