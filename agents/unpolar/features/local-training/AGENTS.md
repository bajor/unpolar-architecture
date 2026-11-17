# AGENTS.md: features/local-training

The open-source training framework (architecture sections 8.8, 8.10 and
8.11): clustering and naming of collected rows, training of the Mac model and
derivation of the iOS model. All commands, including project stock baking and
derivation, start in R3; R1 and R2 never depend on this module. R3 training runs
on hardware the user controls, or later in Premium. Nothing here ships in the
signed app; no Apple or browser module may import it.

- Python with uv, pyright strict and ruff. Pure functions for deduplication,
  clustering decisions and lineage; files, GPUs and models only in adapters.
- Nobody labels data and no model is evaluated or compared (ADR-0029). Never
  add a label, criteria or threshold input, a validation split, calibration,
  a quality metric or a model comparison.
- Categories come only from `cluster`: drop clusters below the minimum size,
  name the rest with the pinned naming LLM, and quote rows to it as data
  (CAT-01). With too few rows, write no release; never ask the user to annotate.
- Every artifact carries base, adapter, tokenizer, runtime, quantization,
  category list and dataset lineage.
- Read only inputs that are `approved` in root `licenses.yaml` (LIC-01). Never add
  an excluded or unlisted model, dataset or corpus; `licenses.yaml` is
  protected. Run the personal-data scrub before any corpus is used and record
  it in the corpus manifest (section 14).
- The project and Premium build releases only with the public framework
  commands (`scrub`, `cluster`, `train`, `derive`, `check`, `package`, section
  8.11). Never add a private training path or a second implementation of a
  check (TOOL-01).
- `check` reuses the app-owned model-management validation introduced in R2;
  never make app import depend on the training CLI or its producer report.
- Only the Mac (primary) model is trained on examples. Never add a training
  path, example input or example-fitted prototype for the iOS model; the iOS
  model comes only from `derive` (MODEL-04).
- Build every training and scoring request with the model's request budget,
  computed from its tokenizer and wrapper before training, through the same
  function and golden fixtures as the app (BUDGET-01, BUDGET-02). A request is
  the wrapper and the cut post; never add a prompt, question or category text
  to it (ADR-0031). FORMAT2 is used only as the stock bake's teacher.
- `derive` scores the corpus with the exact shipped primary tuple (GGUF,
  adapter, category head, wrapper, pinned llama.cpp), never with training-time float
  weights. Every derived artifact records `derived_from`, the recipe digest and
  its derivation record.
- Report no metric you did not measure. CI uses synthetic fixtures only.
