---
id: "050"
trail: F
repository: et/unpolar/unpolar
depends_on: ["045a-bdd"]
status: Planned
---
# 050. Harden X and Instagram lifecycle and isolation

**[design choice]** Add missing boundary regressions without duplicating the
existing suite. R1 verifies inference and presentation, with no collection.

## Read first

- [Agent protocol](../agent-protocol.md)
- [R1 plugins](../../adr/0062-r1-bundles-x-and-instagram.md)
- [Plugin resilience](../../06-plugin-architecture.md#compatibility-and-resilience)
- [Failure authority](../../07-module-catalog-contracts.md#state-machines-and-side-effect-authority)
- [Activation and scheduling](../../30-inference-placement.md#active-tab-scheduling)

## Deliver

1. Audit coverage, then exercise both plugins for SPA navigation, back/forward,
   text edits, node recycling, multiple tabs/windows and permission loss.
   Reuse task 020a's isolated fixtures; no real post content enters evidence.
2. Reproduce background/native termination and app-side withdrawal/disablement
   during pending inference. A stale result must never dim another item,
   site or session. Preserve the supported private/profile contract.
3. With both sites open and a filter active on each domain, prove independent
   switches, Safari access and degraded status, in both directions. An off,
   denied or degraded site does no content work while the other can still
   infer and dim when its tab is active. Global disablement reveals both
   sites and prevents new inference; it invalidates pending presentation.
4. Repair shared root causes in the owning feature; keep plugin degradation
   local and update the runbook's supported/unsupported cases for each site.

## Verification and evidence

SITE-01, SMK-01 and PERF-06: use distinct fixture texts and filters on X and
Instagram, including identical source-local IDs on different sites. Assert
that replies and dim/reveal affect only their original identity/session,
that an inactive tab submits no work, and that failures remain local.
Run the shared lifecycle cases once per plugin, with bounded cleanup and
truthful status. The deferred collection journeys in task 082a remain later work.

## Stop conditions

Do not add global retry loops, retain raw page snapshots for diagnostics,
mask unsupported extraction as success or build collection for these cases.

## Acceptance

Both R1 plugins have reproducible lifecycle fault coverage and independent
activation and failure boundaries; late work cannot cross sites or sessions,
and global disablement stops both.
