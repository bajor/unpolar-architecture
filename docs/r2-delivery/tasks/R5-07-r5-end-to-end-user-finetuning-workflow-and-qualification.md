---
type: Issue
id: "R5-07"
trail: R5-FT
release: R5
repository: github.com/bajor/unpolar-post-training
depends_on: ["R5-01", "R5-06"]
status: Deferred
---
# R5-07. R5 end-to-end external user fine-tuning workflow, qualification, and offline import guide

**[user requirement, 2026-12-26 UTC; Deferred to R5; [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)]**
Connects the full R5 user-owned fine-tuning pipeline end to end in
`github.com/bajor/unpolar-post-training` — from an `r5-local-export.schema.json`
export bundle (`R5-01`) through AI pair-to-question attribution (`R5-05`),
dense-only fine-tuning and iOS derivation, generalization/anti-forgetting
verification (`R5-06`), `decisions qualify`, and offline file import into
`unpolar` (`BYOM-04` / `077`) — publishes the tagged R5 user guide consumed by
`R5-04` (`URL-01`), and verifies the complete workflow on synthetic fixtures in
CI.

## Read first

- [Task R5-01](R5-01-r5-local-collection-attribution-and-generalization-design.md),
  [Task R5-05](R5-05-r5-ai-pair-to-question-attribution-pipeline.md), and
  [Task R5-06](R5-06-r5-fine-tuning-generalization-and-anti-forgetting-guard.md)
- [Task BYOM-02](BYOM-02-generalized-decision-contract-and-cli.md),
  [Task BYOM-04](BYOM-04-custom-model-import-ui-and-rollback.md), and
  [Task BYOM-06](BYOM-06-dense-only-admission.md)
- [ADR-0082](../../adr/0082-dense-models-only-no-moe.md) and
  [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)
- [TOOL-01, ATTR-01, MEAS-04, MODEL-03 and URL-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **End-to-end external user fine-tuning command (`local-training finetune-user`):**
   - Orchestrates the external local/RunPod user-run workflow (explicitly
     separate from R4 `ops/publish-run` project releases) on a user's
     `r5-local-export.schema.json` file:
     1. validates `r5-local-export.schema.json` and verifies attributed pair
        count meets `M_min` (refusing silently under-sized runs unless the user
        runs an explicit diagnostic dry-run that writes no package),
     2. runs `local-training attribute` (`R5-05`, `ATTR-01`, pinned local
        open-weights `labeling_teacher` model by default, supporting
        `--local-only` to hard-reject `--allow-cloud-attribution` and any cloud
        backend, with optional `local-training scrub` beforehand),
     3. runs dense-only Mac fine-tuning + calibration + iOS derivation
        (`ADR-0082`, `REQ-ONE-TRAINING`, zero leakage between train and
        held-out user split),
     4. runs `local-training measure-generalization` (`R5-06`, `MEAS-04`,
        combining metric-based generalization/calibration checks and
        always-local `verification_teacher` verification — zero cloud backend
        option), refusing packaging on `meas04_degraded`,
        `teacher_verification_failed`, or `meas04_and_teacher_failed`, and
     5. runs `decisions qualify` (pinned from `unpolar-inference`, `TOOL-01`)
        and packages the qualified offline bundle + Generalization &
        Local-Teacher Verification Report ready for user file import into
        `unpolar` (`BYOM-04` / `077`).
2. **Versioned R5 user guide & release tag (producer for `R5-04`'s `URL-01` pins):**
   - Publish and tag a clear, step-by-step R5 user & AI-assistant guide in
     `github.com/bajor/unpolar-post-training` documenting every command, how to
     download and SHA-256-verify the pinned `labeling_teacher` and
     `verification_teacher` weights on the `R5-01` DIY hardware floor, expected
     inputs/outputs, quarantine review, local-vs-cloud AI privacy guidance,
     Generalization & Local-Teacher Verification Report interpretation, and
     offline import steps, so
     [R5-04](R5-04-r5-user-self-export-and-data-ui-copy-ai-instructions.md)
     can pin immutable URLs against an already-published tag under `URL-01`.
3. **Synthetic end-to-end CI test (`TOOL-01`, `ATTR-01`, `MEAS-04`):**
   - Exercise the complete guide workflow in CI using a tiny synthetic fixture
     model, lightweight deterministic `LocalTeacherPort` CI fixtures (marked
     `fixture: true`, refused by real packaging), and a synthetic EN+PL
     `r5-local-export.schema.json` bundle: normal `--local-only` run produces a
     qualified dense bundle passing `MEAS-04` (metric + local teacher
     verification) and `decisions qualify`, while seeded `meas04_degraded`,
     `teacher_verification_failed`, and `meas04_and_teacher_failed` runs are
     blocked before packaging.

## Verification and acceptance

- `make check` in `github.com/bajor/unpolar-post-training` executes the full
  synthetic R5 workflow end to end (with `LocalTeacherPort` CI fixtures) and
  verifies the passing `--local-only` path as well as seeded `meas04_degraded`,
  `teacher_verification_failed`, and `meas04_and_teacher_failed` blocks.
- The tagged R5 guide is published on `github.com/bajor/unpolar-post-training`
  ready for `R5-04` to pin under `URL-01`.

## Stop conditions

Do not bundle any part of this workflow into `github.com/bajor/unpolar`
(`REL-01`), do not admit MoE models (`ADR-0082`), and do not publish user data
to any remote repository.
