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
     tag and digest (matching the Linux/macOS host topology locked in `R6-01`)
     that reads an `r5-local-export.schema.json` bundle and runs the exact
     public R5 `local-training finetune-user --local-only` steps (with cloud
     backend flags disabled and pinned teacher model digest recorded in the
     report): **mandatory** `local-training scrub` (GDPR Art. 5(1)(c)
     minimization on third-party post text), `ATTR-01` local teacher-model data
     labeling / attribution (`R5-05`, using the `R5-01`/`R6-01`-pinned `LIC-01`
     open-weights labeling/verification teacher weights — zero external LLM API
     calls), dense-only Mac fine-tuning + calibration + iOS derivation
     (`ADR-0082`, `REQ-ONE-TRAINING`), `MEAS-04` metric-based generalization
     guard **and** local teacher-model verification (`R5-06`, verifying the
     fine-tuned candidate strictly offline inside the worker without sending
     user pairs or outputs to any external API), and `decisions qualify`
     (`TOOL-01`).
   - Emit structured machine-readable progress events, quarantine counts, the
     Generalization & Local-Teacher Verification Report, and either a qualified
     dense release bundle or a structured withholding code (`meas04_degraded`,
     `teacher_verification_failed`, `insufficient_pairs`) matching
     `docs/specs/r6-training-job.schema.json` (`R6-01`).
2. **Open parity verification fixture (`PAID-01`):**
   - Add a CI test comparing direct DIY `local-training finetune-user
     --local-only` against the headless R6 runner on the same synthetic EN+PL
     fixture bundle and pinned local teacher model digest, verifying identical
     pipeline stages, constants, local self-hosted teacher labeling and model
     verification paths, dense-only enforcement, `MEAS-04` (`degraded`) and
     local-teacher (`teacher_verification_failed`) pass/fail verdicts, strict
     rejection of any cloud/external LLM API flag in `--local-only` mode, and
     zero hidden flags or proprietary code paths.
   - Ensure zero raw user post text or filter text is written into structured
     job logs or telemetry output.

## Verification and acceptance

- `make check` in `github.com/bajor/unpolar-post-training` proves DIY
  `--local-only` vs R6 runner parity on passing, `MEAS-04`-blocked (`degraded`),
  and local-teacher-rejected (`teacher_verification_failed`) synthetic fixtures,
  and confirms `--local-only` fails closed on any attempt to enable a cloud /
  external LLM API backend (`PAID-01`, `TOOL-01`, `ATTR-01`, `MEAS-04`,
  `LIC-01`).

## Stop conditions

Do not fork or diverge the paid pipeline from the free R5 pipeline, do not
relax `MEAS-04`, local teacher verification, or `ADR-0082` dense-only checks
for paid runs, do not call any external third-party LLM API, and do not log
raw post or filter text.
