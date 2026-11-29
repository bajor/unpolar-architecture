---
id: "020"
trail: C
repository: et/unpolar/unpolar
depends_on: ["019-bdd"]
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

1. Define current settings, consent-status and collection message shapes in
   `shared/contracts`, including IDs, revisions, correlation, deadlines and limits.
2. Handwrite strict Swift/TypeScript decoding and shared golden fixtures. Keep
   model-generation, export-provider and training fields out of R1 messages.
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
