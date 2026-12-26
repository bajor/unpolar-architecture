---
type: Issue
id: "R6-03"
trail: R6-SVC
release: R6
repository: github.com/bajor/unpolar-premium
depends_on: ["R6-01", "R6-02"]
status: Deferred
---
# R6-03. R6 ephemeral managed training automation service, one-time payment verification, and zero-retention purge (`PAID-01`, `EPH-01`)

**[user requirement, 2026-12-26 UTC; Sketch / Deferred to R6; [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)]**
Implements the hosted R6 automation backend (authorized in `R6-01`) that
verifies a one-time payment, accepts an encrypted user-consented
`r5-local-export.schema.json` upload, runs the pinned public Apache-2.0
`unpolar-post-training` R5 runner (`R6-02`) in an isolated ephemeral worker,
delivers the qualified personalized model bundle + Generalization Report, and
enforces verified zero-retention purge (`REQ-PAID-AUTO-TRAINING`,
`REQ-PAID-PARITY-OPEN-PIPELINE`, `REQ-EPHEMERAL-TRAINING-TRANSFER`).

## Read first

- [Task R6-01](R6-01-r6-design-gate-payment-rail-privacy-and-ephemeral-service.md)
  and [Task R6-02](R6-02-r6-headless-containerized-r5-pipeline-parity.md)
- [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)
- [PAID-01, EPH-01 and OSS-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [Section 31.9: Processing authority](../../31-privacy-consent-and-legal-notices.md#319-processing-authority-and-external-admission)

## Deliver

1. **One-time payment verification & anonymous job session (zero subscriptions):**
   - Implement receipt/token verification for the `R6-01`-approved one-time
     payment rail (strictly single-run purchase, zero recurring subscriptions,
     zero mandatory persistent user accounts).
   - Enforce idempotent job creation per verified payment receipt and execute
     the `R6-01` refund/credit state machine whenever `ATTR-01` or `MEAS-04`
     withholds a model.
2. **Encrypted upload, isolated ephemeral execution & pinned public runner:**
   - Accept TLS 1.3 encrypted `r5-local-export.schema.json` uploads with exact
     SHA-256 digest verification and strict payload bounds matching
     `r6-training-job.schema.json`.
   - Dispatch an isolated single-user ephemeral GPU worker executing **only**
     the pinned public `R6-02` container image from
     `github.com/bajor/unpolar-post-training` (zero shared volumes across jobs,
     zero access to R4 project corpora, zero reuse of customer pairs).
3. **Verified delivery & automatic zero-retention purge (`EPH-01`):**
   - Expose status polling and authenticated, digest-verified download of the
     qualified dense model bundle + Generalization Report (compatible with
     `ModelArtifactSource` / `BYOM-04`).
   - Automatically purge uploaded pairs, attributed intermediates, and temporary
     weights immediately upon job completion (pass or fail), and purge the
     delivered artifact immediately after verified download or expiry of the
     short bounded TTL locked in `R6-01`, writing a content-free purge audit
     record.

## Verification and acceptance

- Automated service tests (`PAID-01`, `EPH-01`):
  - **B1.** Valid one-time receipt + synthetic export runs the exact pinned
    `R6-02` image and delivers a digest-verified dense bundle + Generalization
    Report.
  - **B2.** Seeded `MEAS-04` failure withholds the model, triggers the `R6-01`
    refund/credit path, and purges all uploaded/intermediate data.
  - **B3.** Cross-job isolation test proves job B cannot observe any byte from
    job A, and post-completion + post-TTL storage scans find zero surviving
    export pairs, filter snapshots, or intermediate weights (`EPH-01`).
  - **B4.** Zero subscription APIs or persistent account requirements exist,
    and `github.com/bajor/unpolar` has zero compile/build dependency on this
    repository (`OSS-01`).

## Stop conditions

Do not retain user export data or intermediate training artifacts past the
`R6-01` ephemeral bounds, do not bypass `MEAS-04` or `decisions qualify`, and
do not add recurring subscription billing.
