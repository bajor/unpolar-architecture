---
id: "005"
trail: A
repository: et/unpolar/unpolar-architecture
depends_on: ["004"]
status: Planned
---
# 005. Close capture-contract ambiguities and obtain architecture approval

**[design choice]** Make the R1 specification ready to implement, not measured yet.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Capture window](../../09-data-architecture.md#capture-window)
- [Feedback intent](../../02-product-business-architecture.md#collected-data-categories-and-the-single-feedback-action)
- [Redaction](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)
- [Migration rules](../../11-versioning-architecture.md#migration-protocol)

## Deliver

1. Reconcile capture-time representation/digest language and replay integrity
   with the owner's no-capture-hashing rule. Specify a permitted comparison method;
   do not assume that a content hash is harmless because it has another name.
2. Specify the order and owners of extraction bounds, redaction, token cutting and
   durable encoding. Keep profile identity stable and model-independent.
3. Separate decided behavior from measurements still due in tasks 023 and 027 to
   029. Keep R1 statuses and notices truthful about missing inference/export.
4. Record the owner's architecture and product-repository-creation approval,
   including migration scope. Do not infer permission to archive or submit.
5. Select the approved minimal Python/make/Buildkite runtime pins and maintained
   YAML parser under section 5.3 for task 006's first CI/policy gate. Record the
   parser license/dependency approval now; task 006 qualifies this bootstrap before
   merging, while task 007 later adds the broader Apple/browser toolchain.

## Verification and evidence

Run all architecture documentation checks and compare every R1 contract against
the release matrix. Record decision links and approval identity on the change.
No document edit closes a required device or performance experiment.

## Stop conditions

Without explicit approval, task 006 is blocked. Remaining R1 semantic conflicts
must be reported; unrelated R2/R3 findings do not expand this task.

## Acceptance

The approved R1 contract has no conflicting capture rules, and the next actor has
documented authorization to create the product repository and import the plan.
