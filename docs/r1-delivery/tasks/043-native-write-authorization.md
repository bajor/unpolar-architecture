---
id: "043"
trail: E
repository: et/unpolar/unpolar
depends_on: ["042-bdd"]
status: Planned
---
# 043. Enforce authorization at the final native write boundary

**[design choice]** A previously authorized request is not permanent permission.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Effect authority](../../27-functional-core-verification.md#271-pure-transitions-and-explicit-effects)
- [Freshness contract](003-authoritative-state-freshness.md)
- [Capture transaction](034-durable-capture-transaction.md)

## Deliver

1. Recheck current durable consent, the collection choice, global/site choices
   and expected generations
   immediately before a capture or pending-fill transaction commits.
2. Serialize state changes and authorization-dependent writes through the qualified
   cross-process mechanism, giving the approved linearization point an actual check.
3. Reject stale/unauthorized operations with bounded privacy-safe state information
   needed to deactivate/refresh the page. Preserve operation identity and removal precedence.

## Verification and evidence

Race app withdrawal and site disablement with queued/delayed native requests,
including the macOS and cached-background reproducers. Inspect the actual store
after restart; stale page UI cannot cause a forbidden write. Kill the authorization
guard in an isolated candidate and show the focused regression fails.

## Stop conditions

A memory-only native check that races another process is not sufficient evidence.
Do not persist then erase as an authorization substitute, or treat this write
guard alone as proof that page extraction already stopped.

## Acceptance

No request can commit collected content after losing authority at the approved
boundary, even when page/background state is stale or another process updates consent.
