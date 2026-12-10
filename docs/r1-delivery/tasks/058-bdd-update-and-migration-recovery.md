---
id: "058-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: []
verifies: "058"
status: Merged
merged_into: "058"
---
# 058-bdd. Gherkin scenarios for 058: Update and migration recovery

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `058` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `058`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
updates the merged task [058](058-update-and-migration-recovery.md) supports
recover from interruption, keep retained content, profile identity and
erasure authority, and never resume collection under outdated consent,
under the [follow-up protocol](../bdd-follow-ups.md). The upgrade paths
start from the declared development fixtures, not from invented prior
releases.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 058](058-update-and-migration-recovery.md) and the sources its Read
  first lists
- [Retention policy](../../09-data-architecture.md#retention-policy)

## Behavior scenarios

Every scenario carries `@task-058`; B3 also carries `@REQ-INFORMED-CONSENT`,
B4 `@REQ-DATA-VISIBILITY` and B5 `@REQ-PII-REDACTION`.

- **B1.** Given a store at each declared fixture version, when its migration
  is interrupted at each commit boundary and the app restarts, then the
  surviving data equals the approved expected state for that boundary.
- **B2.** Given a store or a message of a version this build does not
  support, when the app opens it, then it fails with an explicit
  unsupported-version outcome, leaves the store unchanged and never shows an
  empty list as a success.
- **B3.** Given an update that changes a consent document, when the updated
  app and extension start, then nothing is read or collected until the user
  accepts the new version, and the erasure and retention controls stay
  reachable.
- **B4.** Given an upgrade from a store with no retention policy, when it
  completes, then the policy is `KeepForever` and no row is due; given
  corrupt policy state, then expiry pauses with an explicit error and no
  duration is guessed.
- **B5.** Given a deletion that races a required re-redaction and a replay,
  when all of them finish and the app restarts, then the erased content
  does not reappear, and re-redaction never restores a value that an earlier
  redaction replaced.

## Architecture scenarios

- **A1.** Given the declared supported versions, when they are compared with
  the migration fixtures, then each has a fixture upgrade path, and every
  path of the first release starts from a development fixture rather than a
  released version.
- **A2.** Given a migration of a fixture store with recognizable synthetic
  text, when its temporary files and intermediate copies are listed during
  the run, then none holds raw text, and no model is loaded to rewrite rows.
- **A3.** Given the profile provenance and the erasure generations before
  and after each migration, when they are compared, then the profile
  identity is unchanged and no erasure generation moved back.

## Seeded deviations

On disposable branches:

- Reset the store when its version is unknown: B2 fails.
- Default a missing retention policy to `DeleteAfter`: B4 fails.
- Copy raw rows to a temporary file during migration: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
