---
type: Issue
id: "R5-06"
trail: R5-FT
release: R5
repository: github.com/bajor/unpolar-post-training
depends_on: ["R5-05"]
status: Deferred
---
# R5-06. R5 fine-tuning generalization and anti-forgetting guard (`MEAS-04`)

**[user requirement, 2026-12-26 UTC; Deferred to R5; [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)]**
Extends `github.com/bajor/unpolar-post-training` with a mandatory
**generalization and anti-forgetting evaluation** (`MEAS-04`) that measures
every user-fine-tuned model against its starting/original model across both
held-out attributed user pairs and a multi-domain, unseen-question EN+PL
generalization suite, refusing to package a model whose general capabilities or
calibration degrade beyond protected margins.

## Read first

- [Task R5-01](R5-01-r5-local-collection-attribution-and-generalization-design.md)
  (selected generalization datasets and margins)
- [Task R5-05](R5-05-r5-ai-pair-to-question-attribution-pipeline.md)
- [Section 8.9: Measurement against the original](../../08-ml-architecture.md#89-measurement-against-the-original)
  and [Task L1-02](L1-02-full-measurement-function.md)
- [ADR-0081](../../adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)
  and [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)
- [MEAS-01, MEAS-04 and LIC-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Multi-domain, unseen-question generalization suite (`LIC-01` approved):**
   - Integrate the openly licensed EN and PL public evaluation suites approved
     in `R5-01` (covering diverse topics and filter questions disjoint from the
     user's fine-tuning set, alongside the existing HateCheck EN+PL retention
     suite), pinned by exact dataset revision and SHA-256 digest.
   - Ensure zero generalization-suite items ever enter fine-tuning or
     temperature calibration (`MEAS-01` / `MEAS-04`).
2. **Generalization measurement command (`local-training measure-generalization`):**
   - Evaluates the fine-tuned candidate and its starting/original model on the
     same items through the exported GGUF + calibration tuple (never training
     weights):
     - **User held-out split:** strict zero-leakage group/dedup split of
       attributed user pairs (reporting whether the model improved on the
       user's own filter questions).
     - **Generalization & retention slices:** separation (AUROC), balanced
       decision accuracy, and calibration diagnostics (ECE and Brier score) per
       slice and language (EN, PL), computing one-sided paired bootstrap lower
       bounds against the original starting model.
   - Emits a machine-readable and human-readable **Generalization Report**
     recording every slice delta, confidence bound, and an overall verdict
     (`noWorse` vs `degraded` naming every failing slice and metric).
3. **Fail-closed user-run packaging gate (`MEAS-04`):**
   - The R5 user-run `package` path (strictly separate from R4 project
     `OPEN-01`/`DATA-01`/`MEAS-01` publication under `ops/publish-run`) refuses
     to emit a user model bundle when the generalization verdict is `degraded`,
     missing, or computed against a different model/constants digest, with zero
     silent override. Project releases remain strictly governed by `OPEN-01`
     and `MEAS-01`.

## Verification and acceptance

- `MEAS-04` property and fixture tests in `github.com/bajor/unpolar-post-training`:
  - A candidate identical to its original passes `noWorse` across every slice.
  - A seeded overfitted/catastrophically-forgotten candidate (improving on
    synthetic user pairs while degrading on an unseen-question EN or PL slice
    or calibration) yields `degraded`, names the degraded slice/metric, and is
    refused by `package`.
  - Any overlap between training inputs and generalization-suite items fails
    before training starts.

## Stop conditions

Do not use unapproved or non-commercial datasets (`LIC-01`), do not rely on a
single-question retention check alone, and do not add a silent override flag to
bypass a `degraded` generalization verdict.
