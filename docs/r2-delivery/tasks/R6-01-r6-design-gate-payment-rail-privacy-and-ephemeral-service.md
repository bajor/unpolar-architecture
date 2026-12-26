---
type: Issue
id: "R6-01"
trail: R6-SVC
release: R6
repository: github.com/bajor/unpolar-architecture
depends_on: ["R5-04", "R5-07"]
owner_gate: true
status: Deferred
---
# R6-01. R6 design gate: one-time pricing, payment rail, ephemeral service architecture, and legal/privacy clearance

**[user requirement, 2026-12-26 UTC; Sketch / Deferred to R6; [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)]**
Hard pre-implementation owner design gate for Release **R6**. Finalizes and
obtains owner approval for one-time pricing, payment rail, failure/refund
policy, hosted ephemeral training service topology, wire schemas, and GDPR
Art. 9 / Apple App Privacy clearance before any R6 implementation card
(`R6-02`..`R6-05`) begins.

## Read first

- [ADR-0081](../../adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
  [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md),
  and [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)
- [Task R5-04](R5-04-r5-user-self-export-and-data-ui-copy-ai-instructions.md)
  and [Task R5-07](R5-07-r5-end-to-end-user-finetuning-workflow-and-qualification.md)
- [Section 2: Product requirements](../../02-product-business-architecture.md#stable-requirement-references)
  (`REQ-PAID-AUTO-TRAINING`, `REQ-PAID-PARITY-OPEN-PIPELINE`,
  `REQ-EPHEMERAL-TRAINING-TRANSFER`, `REQ-FREE`, `REQ-OPEN-SOURCE`)
- [PAID-01, EPH-01, FREE-01, LEGAL-01, SEC-01 and REL-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [Section 31.9: Processing authority](../../31-privacy-consent-and-legal-notices.md#319-processing-authority-and-external-admission)

## Deliver

1. **One-time pricing, payment rail, and refund/withholding policy:**
   - Choose and record with owner sign-off the one-time pay-per-run payment
     rail (e.g., StoreKit 2 consumable IAP vs Apple-Review-compliant external
     web checkout, strictly zero subscriptions and zero paywalling of R1–R5).
   - Define the per-run unit economics (covering ephemeral GPU compute, AI
     attribution cost, and payment fees) and exact user-visible policy when a
     run cannot package a model (e.g., `MEAS-04` blocks a degraded candidate or
     `ATTR-01` quarantines pairs below `M_min`: automatic refund / credit vs
     free retry rules).
2. **Hosted ephemeral automation service topology & repository authorization:**
   - Authorize creating `github.com/bajor/unpolar-premium` (deciding license /
     visibility while preserving `OSS-01`: `github.com/bajor/unpolar` builds
     100% Apache-2.0 with zero compile/build dependency on the service repo).
   - Specify the isolated single-user ephemeral compute execution model (e.g.,
     per-job ephemeral GPU workers), anonymous receipt-bound job tokens (no
     mandatory persistent user account), and short bounded delivery TTL +
     immediate purge rules (`EPH-01`).
3. **Versioned R6 wire and job-status schemas (`docs/specs/`):**
   - Publish `docs/specs/r6-training-job.schema.json` covering the encrypted
     upload envelope (reusing `r5-local-export.schema.json` + SHA-256 digest),
     job status transitions, quarantine/Generalization Report payload,
     withholding/refund status, and signed/digest-verified model download
     manifest compatible with `ModelArtifactSource` (`BYOM-04` / `077`).
4. **R6 legal, GDPR Art. 9, processor, and Apple App Privacy clearance (`LEGAL-01`):**
   - Draft and approve R6 Terms of Use, Privacy Policy, per-run transfer
     consent wording (explicitly disclosing political-opinion GDPR Art. 9
     sensitivity, named GPU/payment/AI processors, and zero-retention purge),
     and updated R6 Apple App Privacy declarations (keeping R1–R5 strictly
     `"Data Not Collected"`).
   - Define `platform/apple/shared/legal/r6-release-assessment.yaml` with
     formal GDPR Art. 6/9 legal basis, Art. 28 processor contracts, Chapter V
     transfer safeguards, and App Review 3.1.1 / 5.1.1 checklists.

## Verification and acceptance

- Schemas validate under `verify_architecture.py all`, every open decision
  above has an explicit owner sign-off, and `R6-02`..`R6-05` stay `Deferred`
  until `R6-01` closes.

## Stop conditions

Do not introduce subscriptions, paywall any R1–R5 feature, bundle training
dependencies into `github.com/bajor/unpolar` (`REL-01`), or retain user export
data after run completion (`EPH-01`).
