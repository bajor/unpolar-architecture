---
id: "030"
trail: D
repository: et/unpolar/unpolar
depends_on: ["026c-bdd"]
status: Planned
---
# 030. Select and qualify one transactional local store

**[design choice]** Choose the smallest mechanism that really supports two processes.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Durable receipt](../../09-data-architecture.md#capture-and-synchronization)
- [Version/recovery invariants](../../11-versioning-architecture.md)
- [Persistence choice](../../12-technology-decisions.md)

## Deliver

1. Check existing system/native options against cross-process transactions, crash
   recovery, protection, migrations and bounded reads; prefer no new dependency.
2. Qualify a narrow production-shaped adapter with synthetic records from the app
   and extension processes sharing one App Group database/container.
3. Record the selected mechanism, serialization authority and concise rationale.
   Keep the store feature-owned; do not build a generic repository/event framework.

## Verification and evidence

Exercise concurrent writers/readers, interrupted commit, restart and unavailable
protected storage. Verify only committed records become observable and acknowledged
data survives restart. A same-process unit fixture is not cross-process evidence.

## Stop conditions

Do not assume an in-process actor serializes another process. An unsafe store or
unqualified journal behavior blocks persistence work rather than triggering a
second store, silent fallback or broad new dependency.

## Acceptance

One qualified store mechanism can provide the required atomicity and recovery
across actual app/extension processes without speculative infrastructure.
