---
type: Issue
id: "R6-04"
trail: R6-APP
release: R6
repository: github.com/bajor/unpolar
depends_on: ["R6-01", "R6-03"]
status: Deferred
---
# R6-04. R6 in-app one-time checkout, per-run consented upload, job status, and local model import (`PAID-01`, `EPH-01`, `FREE-01`)

**[user requirement, 2026-12-26 UTC; Sketch / Deferred to R6; [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)]**
Adds an isolated `paid-training` module in `github.com/bajor/unpolar`
(admitted strictly in `release: R6` closures by `REL-01`, completely absent in
R1–R5) exposing the optional one-time paid personalized-training automation
beside the free R5 local self-export and "Copy AI instructions" controls, with
explicit per-run GDPR Art. 9 transfer consent and direct handoff into
`ModelArtifactSource` (`BYOM-04` / `077`).

## Read first

- [Task R6-01](R6-01-r6-design-gate-payment-rail-privacy-and-ephemeral-service.md)
  and [Task R6-03](R6-03-r6-ephemeral-managed-training-orchestrator-and-purge.md)
- [Task R5-04](R5-04-r5-user-self-export-and-data-ui-copy-ai-instructions.md),
  [Task BYOM-04](BYOM-04-custom-model-import-ui-and-rollback.md), and
  [Task 077](../../r1-delivery/tasks/077-model-import-and-rollback.md)
- [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)
- [PAID-01, EPH-01, FREE-01, SEC-01, LEGAL-01 and REL-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Isolated `paid-training` feature module (`release: R6` only):**
   - Register `paid-training` in `modules.yaml` strictly under `release: R6`
     (rejected by `REL-01` in any R1–R5 closure; zero training runtime bundled
     in the app).
   - Surface the optional one-time paid action in the R5 Data Collection screen
     alongside the first-class free local self-export and "Copy AI
     instructions" buttons (localized `en` and `pl`), stating plainly that
     paying is optional, one-time (not a subscription), and automates the exact
     same pipeline the user can run for free.
2. **One-time purchase, exact preview & per-run transfer consent (`PAID-01`, `EPH-01`, `LEGAL-01`):**
   - Implement the `R6-01`-approved one-time payment flow (zero subscription
     APIs, zero paywalling of any R1–R5 screen or action).
   - Before transmitting a single byte, display an exact upload preview (pair
     count, domains, active filter snapshots, byte size, SHA-256 digest,
     destination, compute/payment processors, explicit guarantee that data
     labeling and fine-tuned model verification run strictly on local
     self-hosted teacher models with zero external third-party AI/LLM APIs,
     zero-retention purge window, and withholding / refund policy) and require
     fresh, explicit per-run consent (`EPH-01`).
   - Upload the verified `r5-local-export.schema.json` bundle over TLS 1.3,
     show job progress with a working mid-run cancel/withdraw action (GDPR
     Art. 7(3), triggering immediate server-side abort and purge under
     `EPH-01`) and clear handling of `meas04_degraded` /
     `teacher_verification_failed` / `meas04_and_teacher_failed` withholding,
     and download the delivered personalized dense model bundle +
     **Generalization & Local-Teacher Verification Report**.
   - Store `PaidJobSession` (receipt-bound job token), `PerRunTransferConsent`,
     and staged downloaded bundles strictly in App Group `Sensitive/`
     (`NSFileProtectionComplete`, backup-excluded, non-printable types,
     `PRIV-03`), cleared cleanly on completion/cancellation and by `041a`
     local reset ([section 9](../../09-data-architecture.md#erasure-retention-and-undo));
     imported personalized models stay in `Sensitive/` under `PRIV-03` and are
     removed via Settings model management.
3. **Standard local qualification, activation & rollback (`MODEL-03`, `BYOM-04`):**
   - Pass the downloaded personalized bundle strictly through
     `ModelArtifactSource` (`BYOM-04` / `077`) — running the exact same local
     dense-only admission (`ADR-0082`), on-device qualification probe,
     **Generalization & Local-Teacher Verification Report** presentation
     (displaying both `metric_verdict` and `teacher_verdict`), explicit atomic
     activation, and rollback as any manually imported R5 model.
   - Keep zero background network traffic (`SEC-01`): users who do not initiate
     a paid R6 run generate zero network requests.

## Verification and acceptance

- Inline behavioral tests (`@task-R6-04`, `@REQ-PAID-AUTO-TRAINING`,
  `@REQ-EPHEMERAL-TRAINING-TRANSFER`, `@REQ-FREE`):
  - **B1.** Declining or ignoring the paid option leaves 100% of R1–R5
    features (filtering, BYOM, R4 releases, R5 local collection, self-export,
    and AI instructions) working with zero network requests and zero payment
    prompts (`FREE-01`, `SEC-01`).
  - **B2.** Upload refuses to start without fresh explicit per-run consent
    matching the exact preview SHA-256 digest (`EPH-01`, `LEGAL-01`).
  - **B3.** Delivered bundle enters `ModelArtifactSource`, shows its
    Generalization & Local-Teacher Verification Report (both `metric_verdict`
    and `teacher_verdict`), enforces dense-only `MODEL-03` checks, and
    activates/rolls back atomically without breaking previous models; a
    withheld (`meas04_degraded`, `teacher_verification_failed`, or
    `meas04_and_teacher_failed`) job leaves the active model untouched and
    surfaces the `R6-01` refund/withholding notice.
  - **B4.** `REL-01` confirms `paid-training` is rejected in R1–R5 closures
    and zero training dependencies enter the app in R6.

## Stop conditions

Do not add subscription billing, do not upload any user data without fresh
per-run consent, do not bypass `ModelArtifactSource` / `MODEL-03`, and do not
leak `paid-training` into R1–R5 closures.
