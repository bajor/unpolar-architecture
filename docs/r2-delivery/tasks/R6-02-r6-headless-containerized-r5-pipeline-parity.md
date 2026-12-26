---
type: Issue
id: "R6-02"
trail: R6-SVC
release: R6
repository: github.com/bajor/unpolar-post-training
depends_on: ["R6-01"]
status: Deferred
---
# R6-02. R6 reproducible headless container & parity contract for the public R5 fine-tuning pipeline (`PAID-01`)

**[user requirement, 2026-12-26 UTC; Sketch / Deferred to R6; [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)]**
Packages the exact existing Apache-2.0 R5 user fine-tuning pipeline in
`github.com/bajor/unpolar-post-training` (`R5-07`) as a deterministic,
non-interactive, version-pinned headless runner / container image so the R6
paid automation service executes the **identical process** any user can run
for free themselves (`REQ-PAID-PARITY-OPEN-PIPELINE`, `PAID-01`).

## Read first

- [Task R6-01](R6-01-r6-design-gate-payment-rail-privacy-and-ephemeral-service.md)
- [Task R5-07](R5-07-r5-end-to-end-user-finetuning-workflow-and-qualification.md)
- [ADR-0082](../../adr/0082-dense-models-only-no-moe.md),
  [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md),
  and [ADR-0088](../../adr/0088-r6-optional-paid-one-time-automated-personalized-training.md)
- [PAID-01, TOOL-01, ATTR-01 and MEAS-04 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Non-interactive pinned runner for `local-training finetune-user`:**
   - Expose a clean, documented, zero-secret headless runner / container
     entrypoint in `github.com/bajor/unpolar-post-training` pinned by immutable
     tag and digest (matching the Linux/macOS host topology and pre-staged
     artifact inventory locked in `R6-01`: verifying SHA-256 digests of
     pre-staged starting dense weights, shared-pin `labeling_teacher` and
     `verification_teacher` weights, `MEAS-04` evaluation suites, `decisions
     qualify` binary, and pinned `scrub` redaction config + pre-installed
     NaturalLanguage assets with zero `NLTagger.requestAssets` calls at job
     time without fetching anything from the internet)
     that reads an `r5-local-export.schema.json` bundle and runs the exact
     public R5 `local-training finetune-user --local-only` steps (hard-rejecting
     `--allow-cloud-attribution` and recording `attribution_model_digest` and
     `verification_teacher_digest` in the report): **mandatory**
     `local-training scrub` (GDPR Art. 5(1)(c) minimization on third-party post
     text), `ATTR-01` local `labeling_teacher` data labeling / attribution
     (`R5-05`, zero external LLM API calls), dense-only Mac fine-tuning +
     calibration + iOS derivation (`ADR-0082`, `REQ-ONE-TRAINING`), `MEAS-04`
     metric-based generalization guard **and** always-local distinct-family
     `verification_teacher` check (`R5-06`, zero cloud option), and
     `decisions qualify` (`TOOL-01`).
   - Emit structured machine-readable progress events, quarantine counts, the
     **Generalization & Local-Teacher Verification Report**, and either a
     qualified dense release bundle or a structured `withholding_code`
     (`insufficient_pairs` > `meas04_and_teacher_failed` > `meas04_degraded` >
     `teacher_verification_failed`, plus full `withholding_reasons[]`) matching
     `docs/specs/r6-training-job.schema.json` (`R6-01`).
2. **Open parity verification fixture (`PAID-01`):**
   - Add a CI test (using deterministic lightweight `LocalTeacherPort` CI
     fixtures marked `fixture: true`, refused by real packaging) comparing
     direct DIY `local-training finetune-user --local-only` against the
     headless R6 runner on the same synthetic EN+PL fixture bundle, verifying
     identical pipeline stages, constants, `labeling_teacher` and
     `verification_teacher` paths, dense-only enforcement, `meas04_degraded` /
     `teacher_verification_failed` / `meas04_and_teacher_failed` verdicts and
     precedence, hard rejection of `--allow-cloud-attribution` in
     `--local-only` mode, and zero hidden flags or proprietary code paths.
   - Ensure zero raw user post text or filter text is written into structured
     job logs or telemetry output.

## Verification and acceptance

- `make check` in `github.com/bajor/unpolar-post-training` (with deterministic
  `LocalTeacherPort` `fixture: true` stubs) proves DIY `--local-only` vs R6
  runner parity on passing, `meas04_degraded`, `teacher_verification_failed`,
  and `meas04_and_teacher_failed` synthetic fixtures, verifies pre-staged
  artifact digest checks, and confirms `--local-only` hard-rejects
  `--allow-cloud-attribution` and any external LLM API call (`PAID-01`,
  `TOOL-01`, `ATTR-01`, `MEAS-04`, `LIC-01`).

## Stop conditions

Do not fork or diverge the paid pipeline from the free R5 pipeline, do not
relax `MEAS-04`, local teacher verification, or `ADR-0082` dense-only checks
for paid runs, do not call any external third-party LLM API, and do not log
raw post or filter text.
