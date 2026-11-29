---
id: "083-bdd"
trail: K
repository: et/unpolar/unpolar
depends_on: ["083"]
verifies: "083"
status: Planned
---
# 083-bdd. Gherkin scenarios for 083: Sync port, CloudKit adapter and the sync setting

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [083](083-sync-port-and-cloudkit.md) makes two devices of one
account converge on the same captures, events and removals, never loses an
undo, runs only while the current agreement is recorded and sync is on, and
sends sensitive fields only as encrypted values, under the
[follow-up protocol](../bdd-follow-ups.md). Plain scenarios drive `SyncPort`
with two device stores against the in-memory CloudKit fake, a fake at an
external boundary. Task 083 added integration tests and an SMK-01 journey of
its own; cite each one that already observes an outcome below instead of
writing a second one.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 083](083-sync-port-and-cloudkit.md) and the sources its Read first
  lists
- [`SyncPort`](../../07-module-catalog-contracts.md#important-boundaries)

## Behavior scenarios

Every scenario carries `@task-083`; B1 and B2 also carry `@REQ-MINUS-UNDO`,
B3 `@REQ-DATA-VISIBILITY`, and B4 to B7 `@REQ-SENSITIVE-BY-DEFAULT`; B4 and
B5 also carry `@REQ-INFORMED-CONSENT`.

- **B1.** Given two device stores of one account with marks and undos
  committed on each, when they sync while the fake delivers duplicate,
  reordered and late batches and the two clocks disagree, then both stores
  hold the same captures and events, and no undone mark is active on either.
- **B2.** Given a capture whose content the fake stored while its event
  failed to store, when sync resumes, then the capture is not acknowledged
  until both are stored, and the other store never holds the content
  without its event.
- **B3.** Given a row removed on one device after it synced, when the other
  device syncs, and a stale copy of the row's record then arrives, then the
  row stays removed on both devices.
- **B4.** Given a fresh install that has not accepted the agreement, when
  the app launches and the user then accepts the current agreement, then the
  fake receives no record before the acceptance and receives the device's
  records after it, with the sync setting on.
- **B5.** Given records waiting in the outbox, when the user withdraws the
  agreement, and in another run turns sync off, and the port then gets a
  lifecycle opportunity, then the fake receives no record, and the records
  stay in the device's store.
- **B6.** Given a retention policy changed on one device, when the other
  device syncs, then it applies the same policy.
- **B7.** Given synced records in one account, when the device signs in to
  another account, then nothing from the old queue is sent to the new
  account's partition, and the old queue is paused rather than deleted.

## Architecture scenarios

- **A1.** Given the commit under test, when REL-01 runs, then it accepts the
  R1 `device-sync` edge, and its fixture with an R1 `training-export` edge
  fails.
- **A2.** Given the commit under test, when the delivered files are listed,
  then none adds an export snapshot, export preview or delivery path to
  `device-sync` (REL-01, the card's stop condition).
- **A3.** Given every record type the port writes, when the fake's stored
  records are read, then each field that section 31.1 lists as sensitive is
  an encrypted value, and no record holds the consent record or Safari's
  website access (PRIV-03).
- **A4.** Given an SMK-01 journey with sync turned off, when SEC-01 observes
  the network, then it records no CloudKit traffic (`@device`).
- **A5.** Given the commit under test, when FORM-01 runs, then the capture
  and sync model holds its invariants.

## Seeded deviations

On disposable branches:

- Let the later wall-clock time win a merge of two events: B1 fails.
- Acknowledge a capture when only its content is stored: B2 fails.
- Drop the removal tombstone after the first sync: B3 fails.
- Start the port before the agreement is recorded: B4 fails.
- Upload the outbox after sync is turned off: B5 fails.
- Upload the old queue to the new account: B7 fails.
- Write one sensitive field as a plain value: A3 fails.
- Let a removal in the capture and sync model be superseded by a stale
  record: A5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1 to A5 and the deviations above. The handoff cites task 083's SMK-01
journey, which shows a fresh install's sync on after acceptance and off after
the user turns it off, and the experiment 33.20 record.
