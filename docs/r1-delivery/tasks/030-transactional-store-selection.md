---
id: "030"
trail: D
repository: et/unpolar/unpolar
depends_on: ["022", "017a"]
status: Planned
---
# 030. Qualify the R1 atomic App Group file store

**[design choice, amended 2026-12-09 by ADR-0064]** R1 uses small immutable
revisioned files written atomically via `NSFileCoordinator` + rename and
read-closed within each `beginRequest` (no SQLite WAL or long-lived `flock`
locks in the R1 extension handler, preventing iOS `0xdead10cc` `SIGKILL`
terminations under `NSFileProtectionComplete`).

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 10)
- [Persistence policy](../../09-data-architecture.md#persistence-and-egress-policy)
- [Version/recovery invariants](../../11-versioning-architecture.md)
- [Persistence choice](../../12-technology-decisions.md)

## Deliver

1. Implement the narrow `NSFileCoordinator` + atomic-rename revisioned file
   store for R1 device-local entities (`ConsentRecord`, `UserPreferences`,
   `FilterRevision`, `DecisionSettings`, `DeviceSiteState` and
   `PreparationStamp`) with zero new dependencies and zero held file
   descriptors or locks between requests.
2. Qualify the adapter across real containing-app and extension processes
   sharing one App Group container: concurrent readers/writers, interrupted
   temp-file writes, restart and locked/unavailable protected storage.
3. Keep each entity store feature-owned with explicit schema versions (for
   task 058 migrations) and monotonic `previousRevision + 1` counters preserved
   via atomic overwrite on local reset (`041a`); do not build a generic
   repository or event framework.

## Verification and evidence

Exercise concurrent app/extension writes and reads, interrupted rename,
restart, screen-lock / unavailable protected storage, and verify zero open file
descriptors or locks persist after each `beginRequest`. A same-process unit
fixture is not cross-process evidence.

## Stop conditions

Do not introduce SQLite WAL, Core Data, SwiftData or long-lived `flock` leases
in the R1 extension handler (`0xdead10cc` risk). Do not assume an in-process
actor serializes another process.

## Acceptance

The atomic `NSFileCoordinator` + rename store provides verified atomicity,
crash recovery and zero held locks across real app and extension processes.
