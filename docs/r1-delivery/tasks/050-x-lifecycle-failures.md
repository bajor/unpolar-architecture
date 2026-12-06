---
id: "050"
trail: F
repository: et/unpolar/unpolar
depends_on: ["045a-bdd"]
status: Planned
---
# 050. Harden X lifecycle and failure behavior

**[design choice]** Add missing boundary regressions without duplicating the existing suite.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Plugin resilience](../../06-plugin-architecture.md#compatibility-and-resilience)
- [Failure authority](../../07-module-catalog-contracts.md#state-machines-and-side-effect-authority)
- [Native authorization](043-native-write-authorization.md)

## Deliver

1. Audit current coverage, then add focused cases for SPA navigation, back/forward,
   text edits, node recycling, multiple tabs/windows and permission loss.
2. Reproduce background/native termination and app-side withdrawal/disablement
   during representative pending operations. Include private/profile behavior
   required by the supported platform contract without inventing isolation claims.
3. Repair shared root causes in the owning feature; keep plugin degradation local
   and update the runbook's supported/unsupported cases.

## Verification and evidence

Assert stale work cannot bind to another item/session, duplicate a receipt or
resurrect a removed row. Observe bounded cleanup and honest error status. Reuse
shared lifecycle fixtures where appropriate; run the affected full gate afterward.

## Stop conditions

Do not add global retry loops, retain raw page snapshots for diagnostics or mask
unsupported extraction as a successful empty result.

## Acceptance

The X path has reproducible fault coverage for actual lifecycle boundaries and
fails safely without affecting unrelated sites or bypassing current authority.
