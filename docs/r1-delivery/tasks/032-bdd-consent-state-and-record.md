---
id: "032-bdd"
trail: D
repository: et/unpolar/unpolar
depends_on: []
verifies: "032"
status: Merged
merged_into: "032"
---
# 032-bdd. Gherkin scenarios for 032: Consent state and record

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `032` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `032`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [032](032-consent-state-and-record.md) authorizes collection only
under the current accepted document set, and that withdrawal or a document
change removes that authority durably in both processes, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 032](032-consent-state-and-record.md) and the sources its Read first
  lists
- [Agreement rules](../../31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)

## Behavior scenarios

Every scenario carries `@task-032` and `@REQ-INFORMED-CONSENT`. Document
versions, digests, times and the app version are injected.

- **B1.** Given no consent record, when the app process and the extension's
  native handler ask for authorization, then both get `missing` and no
  collection is authorized.
- **B2.** Given acceptance of the current document set, when both ask, then
  both get `current`.
- **B3.** Given an accepted record and a changed document digest, when both
  ask, then both get `outdated` and collection is not authorized.
- **B4.** Given a recorded withdrawal, when both processes restart and ask,
  then neither is authorized.
- **B5.** Given a corrupt record, and separately one for another document
  version, when both ask, then neither is authorized.
- **B6.** Given a caller that obtained authorization before the other process
  recorded a withdrawal, when it revalidates before its effect, then the
  revalidation refuses it.

## Architecture scenarios

- **A1.** Given the stored consent record, when the store and every
  preference store are inspected, then the record is only in the protected
  shared store.
- **A2.** Given the commit under test, when PURE-01 runs, then the consent
  transitions pass it and take time and the app version only as inputs.
- **A3.** Given the consent-status messages of task 020, when CON-01 runs,
  then Swift and TypeScript agree on `missing`, `current` and `outdated`.

## Seeded deviations

On disposable branches:

- Treat a corrupt record as current: B5 fails.
- Answer from a cached decision without revalidating: B6 fails.
- Write the consent record into a synced preference: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above.
