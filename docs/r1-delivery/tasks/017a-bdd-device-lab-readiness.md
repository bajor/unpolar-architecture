---
id: "017a-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "017a"
status: Merged
merged_into: "017a"
---
# 017a-bdd. Gherkin scenarios for 017a: Device-lab and signing-worker readiness

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `017a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `017a`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [017a](017a-device-lab-readiness.md) left a device lab whose
required rows are each observed as ready or blocked, whose devices one run
holds at a time, and whose shared records hold no identifier or secret,
under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 017a](017a-device-lab-readiness.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-017a`; B1 and B3 also carry
`@REQ-DEVICE-FLOOR`.

- **B1.** Given the owner-supplied required floor devices (`floor-mobile` —
  floor iPad or floor iPhone, [ADR-0065](../../adr/0065-single-mobile-floor-device.md) —
  plus `floor-mac`), when the
  device preflight runs, then it records each required row (connection, OS
  and SDK compatibility, pairing, Developer Mode and GUI session) as ready,
  or as blocked with its next owner action (`@device`).
- **B2.** Given a local canary that holds a device's OS lock, when a second
  canary started through the executor's CI entry point requests the same
  device, then it waits or fails, and the two never run on that device at
  the same time (`@device`).
- **B3.** Given a fake device listing at the device-connection boundary that
  omits any physical mobile floor device (`floor-ipad` and `floor-iphone`) and
  lists an iPad simulator, when the preflight runs,
  then the `floor-mobile` row is blocked with its next owner action, and no simulator
  or other device fills it.
- **B4.** Given the approved agent user on the lab Mac, when the executor
  collects a canary's kernel record, then the record exists, and the user's
  privileges are the same before and after (`@device`).

## Architecture scenarios

- **A1.** Given the preflight's shared records, when they are searched, then
  none holds a device identifier, a signing identity or a credential.
- **A2.** Given the required physical devices of section 29.5, when the
  preflight's rows are compared with them, then every required device has a
  row, and no row is a simulator.

## Seeded deviations

On disposable branches:

- Let a canary started through the CI entry point skip the lock: B2 fails.
- Fill a missing device's row with a simulator result: B3 fails.
- Write a device identifier into a shared record: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B4, A1, A2 and the deviations above. A missing device fails a `@device` run,
so the handoff records once a preflight run with a floor device really
disconnected.
