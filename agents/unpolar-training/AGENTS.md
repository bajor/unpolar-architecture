# AGENTS.md: et/unpolar/unpolar-training

This repository is the open-source training framework, `local-training`
(architecture sections 8.8, 8.10 and 8.11, ADR-0036): clustering of collected
rows, matching clusters to the user's filters, training of the Mac model with
basal's tools and derivation of the iOS model. All commands start in R3,
except the project's one-time vocabulary trim that produces the R1 iOS
default, with `check` and `package`. Training runs on hardware the user
controls, or later in Premium. Nothing here ships in the signed app, the
product repository never depends on this one, and importing a model into the
app needs neither this framework nor its reports.

- Python with uv, pyright strict and ruff. Pure functions for deduplication,
  clustering decisions and lineage; files, GPUs and models only in adapters.
- Nobody annotates collected rows and no model is evaluated or compared
  (ADR-0029). Never add an annotation input, a quality metric or a model
  comparison. `basal-finetune` and `basal-calibrate` reports are discarded;
  only the refit temperatures are kept (8.8).
- Training examples come only from `cluster`: drop clusters below the minimum
  size, match each kept cluster to one of the user's exported filters or a
  suggested filter by basal decisions, and pass rows to a model only as a
  format-2 state (CAT-01). No model writes text. With too few rows, write no
  release; never ask the user to annotate.
- Run basal's tools only at the pinned basal tag. Use only basal models and
  models derived from them (REQ-BASAL-MODELS).
- Every artifact carries base, fused adapter, tokenizer, calibration file,
  runtime, quantization, basal lineage, trained and suggested filters and
  dataset lineage.
- Read only inputs that are `approved` in this repository's `licenses.yaml`
  (LIC-01, architecture section 14). Never add an excluded or unlisted model,
  dataset or corpus; `licenses.yaml` is protected. Run the personal-data scrub before any corpus is used and record
  it in the corpus manifest (section 14).
- The project and Premium build releases only with the public framework
  commands (`scrub`, `cluster`, `train`, `derive`, `check`, `package`, section
  8.11). Never add a private training path or a second implementation of a
  check (TOOL-01).
- `check` reuses the app-owned model-management validation, built from the
  product commit recorded in `model-import.lock.json`; never reimplement a
  check, loosen the pinned contract or make app import depend on this CLI or
  its report (TOOL-01, MODEL-08).
- `model-import.lock.json` is protected: it names the product commit, the
  contract `VERSION` and a tree hash per contract path. Update it in its own
  change, with the checker rerun, and never point it at an untagged or edited
  commit. What a device may import is defined in the product repository
  (architecture sections 8.5 and 30.4); this repository cannot widen it.
- Only the Mac (primary) model is trained on examples. Never add a training
  path, example input or example-fitted prototype for the iOS model; the iOS
  model comes only from `derive` (MODEL-04).
- Every training and answer request is basal's format-2 prompt with the
  filter's question in it, built by basal's own tools; the state is the stored
  window, never cut further (REQ-RUNTIME-PROMPTS, DEC-02). Never bake a
  question into weights or add a category head (ADR-0032).
- `derive` trims the vocabulary once per primary, or distills a student on
  answers from the exact shipped primary tuple (the exported GGUF and its
  calibration file, `basal-serve --mode gguf`), never from training-time float
  weights. Fuse every adapter with `basal-fuse-adapter` and export it with
  `basal-export-gguf` before release; never ship an unfused adapter. Every
  derived artifact records `derived_from`, the recipe digest and its derivation
  record, and keeps pico's architecture (MODEL-04).
- Report no metric you did not measure. CI uses synthetic fixtures only.
