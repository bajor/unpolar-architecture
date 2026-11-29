---
id: "058"
trail: H
repository: et/unpolar/unpolar
depends_on: ["057-bdd"]
status: Planned
---
# 058. Verify update and migration recovery

**[design choice]** An update must preserve ownership, erasure and consent authority.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Migration protocol](../../11-versioning-architecture.md#migration-protocol)
- [Compatibility](../../07-module-catalog-contracts.md#compatibility-and-substitution)
- [Detector updates](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)

## Deliver

1. Declare the actual supported schema/message versions and fixture upgrade paths.
   For a first release, use explicit development fixtures, not invented prior customers.
2. Exercise interrupted storage/schema upgrade, app/extension version boundaries,
   changed consent documents and required monotonic re-redaction.
3. Keep profile provenance and current erasure generations authoritative. Use
   bounded migration work without raw temporary copies or model-driven row rewriting.
   An upgrade with no retention policy preserves `KeepForever`; it never opts users
   into deletion. Corrupt policy state is an explicit error, not a guessed duration.

## Verification and evidence

Interrupt each relevant migration commit boundary, restart and compare surviving
data with the approved expected state. Race deletion with re-redaction and replay;
erased content must not reappear. Unknown versions fail explicitly without wiping
the store or reporting an empty successful dataset.

## Stop conditions

Do not add speculative compatibility layers, reset user data, expand stored text
or auto-accept new documents to make an update work.

## Acceptance

Supported updates recover safely, preserve retained content and profile identity,
and cannot restore erased payloads or resume collection under outdated consent.
