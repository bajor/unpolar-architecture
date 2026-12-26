---
type: Issue
id: "R6-05"
trail: R6-APP
release: R6
repository: github.com/bajor/unpolar
depends_on: ["R6-03", "R6-04"]
owner_gate: true
status: Deferred
---
# R6-05. R6 end-to-end parity, zero-retention purge audit, legal sign-off, and release qualification (`PAID-01`, `EPH-01`, `LEGAL-01`, `APP-01`)

**[user requirement, 2026-12-26 UTC; Sketch / Deferred to R6; [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)]**
End-to-end release qualification and owner sign-off gate for Release **R6**,
verifying free-vs-paid pipeline parity, zero-retention purge, zero background
egress for non-paying users, and finalized R6 legal/App-Privacy/App-Review
compliance before shipping R6.

## Read first

- [Task R6-01](R6-01-r6-design-gate-payment-rail-privacy-and-ephemeral-service.md),
  [Task R6-02](R6-02-r6-headless-containerized-r5-pipeline-parity.md),
  [Task R6-03](R6-03-r6-ephemeral-managed-training-orchestrator-and-purge.md),
  and [Task R6-04](R6-04-r6-app-one-time-checkout-consented-upload-and-delivery.md)
- [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)
- [PAID-01, EPH-01, FREE-01, OSS-01, LEGAL-01, SEC-01, REL-01 and APP-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **End-to-end synthetic qualification (`PAID-01`, `EPH-01`, `FREE-01`, `SEC-01`):**
   - Run the complete R6 journey on synthetic EN+PL fixtures from R5 opt-in
     local pair collection -> preview + per-run consent -> sandbox one-time
     payment -> encrypted upload -> `R6-03` ephemeral worker executing pinned
     `R6-02` public image -> delivery -> `ModelArtifactSource` verification ->
     atomic activation and rollback on required floor devices (`floor-mobile` +
     `floor-mac`).
   - Run the seeded negative journeys: (a) non-paying user exercises all R1–R5
     features with zero network traffic (`FREE-01`, `SEC-01`), (b) declined
     per-run consent transmits zero bytes (`EPH-01`), (c) `meas04_degraded`,
     `teacher_verification_failed`, or `meas04_and_teacher_failed` run is
     withheld with refund/credit notice and zero retained user data, (d) worker
     egress-allowlist audit confirms default-deny outbound firewall blocks
     every connection outside the internal orchestrator/inter-stage allowlist
     (zero public internet / zero third-party LLM API calls during local
     teacher data labeling, training, and fine-tuned model verification,
     `EPH-01`), and (e) post-completion and post-TTL purge audits confirm zero
     surviving user pairs or intermediate weights (`EPH-01`).
2. **Legal, Apple App Privacy, and App Review package (`LEGAL-01`, `APP-01`):**
   - Commit the owner-signed
     `platform/apple/shared/legal/r6-release-assessment.yaml`, updated R6 Terms
     of Use, Privacy Policy, `app-privacy.yaml`, `PrivacyInfo.xcprivacy`, and
     App Review notes covering the optional one-time paid automation (Apple App
     Review 3.1.1 / 5.1.1, GDPR Art. 6/9, Art. 28 processors, and zero
     subscriptions).
3. **Owner release authorization:**
   - Record full verification evidence (`PAID-01`, `EPH-01`, `FREE-01`,
     `OSS-01`, `SEC-01`, `LEGAL-01`, `REL-01`, `APP-01`) and obtain explicit
     owner authorization before publishing R6.

## Verification and acceptance

- All R1–R6 gates pass with zero errors, synthetic DIY-vs-R6 parity,
  worker egress-allowlist (`EPH-01`), and zero-retention purge audits are
  archived, and owner sign-off is recorded on `R6-05`.

## Stop conditions

Do not ship R6 without signed `r6-release-assessment.yaml`, verified
zero-retention purge and default-deny egress-allowlist local-teacher execution
(`EPH-01`), confirmed R5 DIY `--local-only` parity (`PAID-01`), and explicit
owner authorization.
