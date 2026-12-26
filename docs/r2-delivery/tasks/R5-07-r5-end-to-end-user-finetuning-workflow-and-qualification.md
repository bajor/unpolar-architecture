---
type: Issue
id: "R5-07"
trail: R5-FT
release: R5
repository: github.com/bajor/unpolar-post-training
depends_on: ["R5-04", "R5-06"]
status: Deferred
---
# R5-07. R5 end-to-end external user fine-tuning workflow, qualification, and offline import guide

**[user requirement, 2026-12-26 UTC; Deferred to R5; [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)]**
Connects the full R5 user-owned fine-tuning pipeline end to end in
`github.com/bajor/unpolar-post-training` — from the user's `R5-04` local export
bundle through AI pair-to-question attribution (`R5-05`), dense-only
fine-tuning and iOS derivation, generalization/anti-forgetting verification
(`R5-06`), `decisions qualify`, and offline file import into `unpolar`
(`BYOM-04` / `077`) — and verifies the guide's complete workflow on synthetic
fixtures in CI.

## Read first

- [Task R5-04](R5-04-r5-user-self-export-and-data-ui-copy-ai-instructions.md),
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
   - Orchestrates the external local/RunPod workflow on a user's `R5-04` export
     file:
     1. validates `r5-local-export.schema.json` and verifies attributed pair
        count meets `M_min` (refusing silently under-sized runs unless the user
        runs an explicit diagnostic dry-run that writes no package),
     2. runs `local-training attribute` (`R5-05`, `ATTR-01`),
     3. runs dense-only Mac fine-tuning + calibration + iOS derivation
        (`ADR-0082`, `REQ-ONE-TRAINING`, zero leakage between train and
        held-out user split),
     4. runs `local-training measure-generalization` (`R5-06`, `MEAS-04`),
        refusing packaging if generalization degrades, and
     5. runs `decisions qualify` (pinned from `unpolar-inference`, `TOOL-01`)
        and packages the qualified offline bundle + Generalization Report ready
        for user file import into `unpolar` (`BYOM-04` / `077`).
2. **Versioned R5 user guide (target of `R5-04`'s `URL-01` pinned URLs):**
   - Publish a clear, step-by-step R5 user & AI-assistant guide in
     `github.com/bajor/unpolar-post-training` documenting every command,
     expected inputs/outputs, quarantine review, Generalization Report
     interpretation, and offline import steps, tagged for `R5-04`'s
     `immutable_pin` entries in `urls.json`.
3. **Synthetic end-to-end CI test (`TOOL-01`, `ATTR-01`, `MEAS-04`):**
   - Exercise the complete guide workflow in CI on a tiny synthetic fixture
     model and synthetic EN+PL `r5-local-export.schema.json` bundle: normal run
     produces a qualified dense bundle passing `MEAS-04` and `decisions qualify`,
     while a seeded generalization-degrading run is blocked before packaging.

## Verification and acceptance

- `make check` in `github.com/bajor/unpolar-post-training` executes the full
  synthetic R5 workflow end to end and verifies both the passing path and the
  seeded `MEAS-04` degradation block.
- Every URL in `R5-04`'s `urls.json` pointing to the tagged R5 guide passes
  `URL-01` offline and `--live`.

## Stop conditions

Do not bundle any part of this workflow into `github.com/bajor/unpolar`
(`REL-01`), do not admit MoE models (`ADR-0082`), and do not publish user data
to any remote repository.
