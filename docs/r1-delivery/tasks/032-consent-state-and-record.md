---
id: "032"
trail: D
repository: et/unpolar/unpolar
depends_on: ["031-bdd"]
status: Planned
---
# 032. Implement consent state and its local record

**[design choice]** Consent is a device-local durable authority, not a cached flag.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Agreement rules](../../31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)
- [AgreementState](../../07-module-catalog-contracts.md#important-boundaries)
- [Freshness contract](003-authoritative-state-freshness.md)

## Deliver

1. Implement pure missing/current/outdated transitions with explicit document
   versions/digests and injected time/app version values.
2. Persist acceptance/withdrawal through the protected shared adapter. Do not place
   consent in general synced-preference or future export encodings.
3. Expose current native authorization for callers, including revalidation before
   a queued effect commits. Missing/corrupt/current-version mismatch is not consent.

## Verification and evidence

Property-test currentness and transitions; integrate concurrent acceptance,
withdrawal and document changes against the store. Seed a stale cached decision
and show no authorized capture effect can result from it.

## Stop conditions

Do not add a second agreement, personal account, automatic acceptance or ambiguous
consent migration. Resolve deletion/withdrawal UI exceptions under task 002.

## Acceptance

Only the current accepted document set authorizes collection on this device, and
withdrawal/version change invalidates prior authorization durably.
