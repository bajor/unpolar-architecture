---
id: "018-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "018"
status: Merged
merged_into: "018"
---
# 018-bdd. Gherkin scenarios for 018: App and extension skeletons

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `018` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `018`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [018](018-apple-target-skeletons.md) left native app and
extension targets that build from the public repository, stay inert, carry
no model or Premium content and recorded the first physical baseline, under
the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 018](018-apple-target-skeletons.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-018`; B1 also carries `@REQ-OPEN-SOURCE`, and
B2 carries `@REQ-FREE` and `@REQ-NO-COLLECTION`.

- **B1.** Given a clean public clone without Premium secrets, when the
  declared iOS simulator and macOS destinations build with warnings as
  errors, then every app and extension target builds.
- **B2.** Given the built app on the iOS simulator and on the Mac, when it
  launches, then it asks for no purchase or account, the App Group
  container holds no collected record, and the app makes no external
  request.
- **B3.** Given the archive's products, when membership, nested extensions
  and entitlements are inspected, then they hold the approved App Group
  structure, no model resource other than the scheduled prebuilt defaults,
  no Premium package (REL-01).
- **B4.** Given a candidate record set without the iPad row, when
  `make check-r1-performance` validates it, then it fails naming the
  missing row.

## Architecture scenarios

- **A1.** Given the build's shared settings and its logs, when they are
  searched, then no private signing identity appears.
- **A2.** Given the native target sources, when OWN-01 runs, then they
  belong to `platform-apple-ios` and `platform-apple-macos`, and
  `xcodebuild -list` names an explicit scheme for each app.

## Seeded deviations

On disposable branches:

- Add a model resource that is not a scheduled prebuilt default to the
  extension target: B3 fails.
- Let the command accept a record set with a missing row: B4 fails.
- Commit a signing identity to a shared build setting: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B4, A1, A2 and the deviations above. Task P09 imports this task's record as
the first baseline, so later runs compare with it; the handoff records once
that `make check-r1-performance` on the floor iPhone, iPad and Mac reported
launch and idle as the initial baseline, not as no regression (PERF-09),
and that the archive held no cloud entitlement, as required for R1 by [ADR-0059](../../adr/0059-r2-capture-sync-and-free-model-import.md).
