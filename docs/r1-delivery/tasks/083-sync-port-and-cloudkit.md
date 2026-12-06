---
id: "083"
trail: K
repository: et/unpolar/unpolar
depends_on: ["082a-bdd"]
status: Deferred
release: R2-or-later
premium_scope: [capture_sync, collection_choice]
---
# 083. Sync port, CloudKit adapter and the sync setting

**Deferred, 2026-12-06** ([ADR-0055](../../adr/0055-inference-only-until-dss-2027.md)): this card waits for the release after the owner's talk in June 2027 and does not run in R1.

**[user requirement, 2026-11-29]** iCloud sync ships in R1, on by default after the agreement and off in Settings ([ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)).

## Read first

- [Agent protocol](../agent-protocol.md)
- [Capture and synchronization](../../09-data-architecture.md#capture-and-synchronization) and the [capture flow](../../10-critical-data-flows.md#capture-synchronize-and-export), steps 1 to 4
- [Sensitive by default](../../31-privacy-consent-and-legal-notices.md#sensitive-by-default)
- [Experiment 33.20](../../33-r1-experiments.md#3320-cloudkit-for-the-synced-types)
- [PRIV-03, SEC-01, FORM-01 and REL-01](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Lay out `features/device-sync` and add its registry entry with
   `release: R1` and its real edges. REL-01's fixtures accept that edge and
   still reject an R1 `training-export` edge.
2. Implement `SyncPort` over the private CloudKit database: the account
   partition, the persisted change state, idempotent IDs, receipts that
   acknowledge content and its event together, and a paused old queue after
   an account switch. Sensitive fields are written only as encrypted values.
   Removal tombstones and the retention policy travel the same way.
3. Compose the sync setting: on once the current agreement is recorded, off
   from Settings. The port refuses to run without both (PRIV-03). The
   consent record and Safari's website access are never synced.
4. Add the capture and sync model of
   [FORM-01](../../23-feature-maps-and-formal-verification.md#233-formal-checks-form-01).

## Verification and evidence

Integration tests run two device stores against an in-memory CloudKit fake
through `SyncPort`: replay, duplicates and reordering converge, and undo is
never lost. An SMK-01 journey shows a fresh install's sync on after
acceptance and off after the user turns it off; a SEC-01 journey with sync
off observes no CloudKit traffic. Attach the experiment 33.20 record.

## Stop conditions

If experiment 33.20 finds a sensitive field CloudKit will not encrypt, apply
that experiment's branch before this card is accepted. Add no export
snapshot, preview or delivery code; that is `training-export` in R2.

## Acceptance

Two fake-backed device stores converge on the same captures, events and
removals, sync never runs before the agreement or after the user turns it
off, and REL-01 passes with the R1 `device-sync` edge.
