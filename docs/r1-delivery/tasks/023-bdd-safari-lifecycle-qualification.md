---
id: "023-bdd"
trail: C
repository: et/unpolar/unpolar
depends_on: []
verifies: "023"
status: Merged
merged_into: "023"
---
# 023-bdd. Gherkin scenarios for 023: Safari lifecycle qualification

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `023` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `023`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [023](023-safari-lifecycle-qualification.md) rests the R1
activation and freshness design on observed Safari behavior, including the
macOS side-by-side and cached-background cases, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 023](023-safari-lifecycle-qualification.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-023`; B3 to B5 also carry `@REQ-SITE-CHOICE`.
Each uses the fixture-only canary on task 020a's isolated fixture host.

- **B1.** Given each floor device, when the popup opens on the fixture host,
  then popup access and the reported permission state match the contract of
  section 6 (`@device`).
- **B2.** Given an optional host permission that is granted and then
  revoked, when the canary queries it after each change, then the reported
  state follows the change (`@device`).
- **B3.** Given the Mac app beside a visible Safari window, when a site
  switch changes in the app, then the fixture page applies it through the
  mechanism task 003 selected, within that mechanism's bound (`@device`).
- **B4.** Given a live cached background, when a new tab opens on the
  fixture host, then the tab uses the current state, not the cached one
  (`@device`).
- **B5.** Given an iPhone and an iPad, when the user returns to Safari from
  another app after a change, then the page refreshes through the selected
  mechanism (`@device`).
- **B6.** Given the containing app is not running, when the fixture host is
  browsed, then the canary behaves as in B1 to B5 (`@device`).

## Architecture scenarios

- **A1.** Given each row of the
  [device coverage matrix](../../29-device-performance.md#295-device-coverage),
  when the qualification record is read, then the row is observed or labeled
  missing, never implicitly supported.
- **A2.** Given an assumption the observations contradicted, when the
  authoritative contract is read, then it is updated or carries an
  owner-approved amendment, and neither constant polling nor a broader host
  grant replaces it.
- **A3.** Given a finished canary run, when the canary's storage and logs are
  inspected, then they hold no persistent capture and no text beyond the
  synthetic fixtures.

## Seeded deviations

On disposable branches:

- Let a new tab read the cached background state: B4 fails.
- Mark an unobserved matrix row as supported: A1 fails.
- Add constant polling to the contract as a fallback: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above.
