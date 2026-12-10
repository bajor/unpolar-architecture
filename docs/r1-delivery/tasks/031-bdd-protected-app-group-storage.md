---
id: "031-bdd"
trail: D
repository: et/unpolar/unpolar
depends_on: []
verifies: "031"
status: Merged
merged_into: "031"
---
# 031-bdd. Gherkin scenarios for 031: Protected App Group storage

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `031` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `031`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [031](031-protected-app-group-storage.md) keeps every sensitive
file in the protected shared App Group store on each platform, and that no
failure path writes anywhere less protected, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 031](031-protected-app-group-storage.md) and the sources its Read
  first lists
- [Sensitive by default](../../31-privacy-consent-and-legal-notices.md#sensitive-by-default)

## Behavior scenarios

Every scenario carries `@task-031`; B1 to B4 also carry
`@REQ-SENSITIVE-BY-DEFAULT`.

- **B1.** Given a synthetic record written by the extension process, when
  the app process opens the store, then it reads the same record from the
  same App Group container.
- **B2.** Given writes on the floor iPhone and iPad, when every store file,
  directory, journal, sidecar and temporary path is inspected, before and
  after the store is reopened, then each has file protection `complete` and
  is excluded from backup (`@device`).
- **B3.** Given writes on the floor Mac, when the same paths are inspected,
  then each lies in the App Group container and is excluded from backup, and
  no record claims an iOS protection class for them (`@device`).
- **B4.** Given a locked device, and separately an unavailable group
  container, when a write is attempted, then it returns a typed locked or
  unavailable outcome, and no file appears in the app's private container,
  its caches or its logs (`@device`).
- **B5.** Given a value of a sensitive type, when code that logs it is
  compiled, then the build fails, because the type has no printable
  description.

## Architecture scenarios

- **A1.** Given a fixture store placed in the app's private container, when
  PRIV-03 runs, then it fails naming the store.
- **A2.** Given the commit under test, when PURE-01 and DEP-01 run, then the
  file protection and backup APIs are used only in adapter targets.
- **A3.** Given the diagnostics produced during B4, when they are read, then
  they hold no synthetic record text.

## Seeded deviations

On disposable branches:

- Create the journal without the backup exclusion: B2 fails.
- Fall back to the private container when the group is missing: B4 fails.
- Give the sensitive type a printable description: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
