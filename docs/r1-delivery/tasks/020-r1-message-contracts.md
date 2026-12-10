---
id: "020"
trail: C
repository: et/unpolar/unpolar
depends_on: ["017", "019"]
status: Planned
---
# 020. Implement R1 message schemas and boundary decoding

**[design choice]** Contracts admit only bounded, typed R1 operations.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Contract vocabulary](../../07-module-catalog-contracts.md#common-contract-vocabulary)
- [Compatibility](../../07-module-catalog-contracts.md#compatibility-and-substitution)
- [Capture contract approval](005-capture-contract-approval.md)

## Deliver

1. Define R1 inference, settings, consent-status, `Activated`, `Warmup(token)`
   (dedicated native warmup message holding `NSExtensionContext` open up to
   `load_warmup_timeout_ms` during cold load), `Window` (piggybacked in
   `ItemBatch`), `Supersede`, `GetSiteStatus(safariAccess, pluginHealth)`
   (including `SiteStatus.Paused(locked)`), `ReportPluginHealth`,
   `RevealItem` / `GetRevealedItems` (session reveal LRU), and
   `PresentationCommand` (`action: dim | clearDim | revealAll`, plus
   re-submission on `reEvaluateCached`) message shapes in
   `shared/contracts`, including IDs, 5-field R1 combined effective revisions (strictly
   monotonic `previousRevision + 1` on reset, no `resetEpoch`), `filterRevision`,
   `modelGeneration`, correlation, relative `remainingMs` deadlines and limits
   ([ADR-0055](../../adr/0055-inference-only-until-dss-2027.md),
   [ADR-0064](../../adr/0064-architecture-review-hardening.md)).
2. Handwrite strict Swift/TypeScript decoding and shared golden fixtures. Keep
   collection, capture, sync, export-provider and training fields out of R1
   messages (ADR-0055, ADR-0058, ADR-0063).
3. Cover Unicode/UTF-8 bounds, malformed enum/numeric values, unknown required
   capabilities and version negotiation. Use fixture-only limits until measured;
   fixture limits must not qualify a release build.

## Verification and evidence

Run CON-01 through both language consumers. Change a fixture field in an isolated
candidate and show incompatibility fails. Check encoded/decoded observable values
and rejection outcomes, not internal decoder structure.

## Stop conditions

Ambiguous raw-text ownership, replay equality or normalization returns to task 005.
Do not make permissive coercion or a generic command envelope the compatibility path.

## Acceptance

Both languages agree on each allowed R1 message and reject invalid or incompatible
input explicitly before it reaches native effects.
