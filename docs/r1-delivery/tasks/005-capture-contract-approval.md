---
id: "005"
trail: A
repository: et/unpolar/unpolar-architecture
depends_on: ["003"]
status: Planned
---
# 005. Close capture-contract ambiguities and obtain architecture approval

**[design choice]** Make the R1 specification ready to implement, not measured yet.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Capture window](../../09-data-architecture.md#capture-window)
- [Feedback intent](../../02-product-business-architecture.md#collected-data-filters-and-the-single-feedback-action)
- [Redaction](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)
- [Migration rules](../../11-versioning-architecture.md#migration-protocol)

## Deliver

**[2026-12-06, amended 2026-12-10]** Steps 1 and 2 wait with collection
([ADR-0055](../../adr/0055-inference-only-until-dss-2027.md)); in R1 this card
delivers steps 3 and 4.

1. Reconcile capture-time representation/digest language and replay integrity
   with the owner's no-capture-hashing rule. Specify a permitted comparison method;
   do not assume that a content hash is harmless because it has another name.
2. Specify the order and owners of extraction bounds, redaction, token cutting and
   durable encoding. Keep profile identity stable and model-independent.
3. Separate decided R1 inference behavior from R2+ Premium collection
   measurements (deferred tasks 027 to 029). Keep R1 statuses and notices
   truthful about local inference only (no collection, sync or export).
4. Record the owner's architecture approval in `et/unpolar/unpolar-architecture`
   for product work (`026c` tunes/confirms the locked `storage_char_limit` and
   `30.7` starter defaults; task `008` then syncs `architecture.lock.json` into
   `et/unpolar/unpolar`). Task P01 creates `et/unpolar/unpolar`; do not infer
   permission to archive `unpolar-architecture` ([ADR-0067](../../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md))
   or submit to the App Store.

## Verification and evidence

Run all architecture documentation checks and compare every R1 contract against
the release matrix. Record decision links and approval identity on the change.
No document edit closes a required device or performance experiment.

## Stop conditions

Without explicit approval, task 008 and later product tasks are blocked.
Remaining R1 semantic conflicts must be reported; unrelated R2 findings do
not expand this task.

## Acceptance

The approved R1 contract has no conflicting capture rules, and the next actor has
documented architecture approval for product work.
