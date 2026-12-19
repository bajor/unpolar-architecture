# AGENTS.md: github.com/bajor/unpolar-training

**Renamed and activated in late R1, 2026-12-19 UTC ([ADR-0077](../../docs/adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)):**
the canonical repository name is now **`github.com/bajor/unpolar-post-training`**,
whose active R1+ agent instructions live in
[agents/unpolar-post-training/AGENTS.md](../unpolar-post-training/AGENTS.md)
(late R1 runs weight-preserving BF16 -> `Q4_K_M`/`Q5_K_M`/`Q8_0` quantization,
40k EN+PL vocabulary trimming on `runpod.com`, and Mac-side public Hugging Face
publication in cards `071c`/`071d`/`071f`). The R2/R3 fine-tuning and
measurement rules below (`scrub`, `cluster`, `train`, `measure`, `CAT-01`,
`MEAS-01`, `MEAS-03`) remain deferred to R2/R3.

This repository is the open-source training framework, `local-training`
(architecture sections 8.8, 8.10 and 8.11, ADR-0036): clustering of collected
rows, matching clusters to the user's filters, training of the Mac model with
basal's tools, derivation of the iOS model and measurement of both against
the original (8.9, ADR-0047). All commands start in R2,
or later with the Premium program. The R1 trim and its checks belong only to
the inference repository. Training runs on hardware the user
controls outside the app, or as Premium's execution dependency; the free app
provides no collection, export, training guide or launcher (ADR-0058,
REQ-PREMIUM-DATA-TRAINING). The framework's license is unchanged. The project's
own runs use rented RunPod GPUs
(ADR-0050). Nothing here ships in the signed app, the
product repository never depends on this one, and importing a model into the
app needs neither this framework nor its reports.

- Python with uv, pyright strict and ruff. Pure functions for deduplication,
  clustering decisions and lineage; files, GPUs and models only in adapters.
- Nobody annotates collected rows (ADR-0029). Never add an annotation input.
- Every model `train` produces, and every model `derive` makes from one, is
  measured against its original by `measure` and is released only with the
  verdict `noWorse` (REQ-MEASURED-RELEASE, 8.9, ADR-0047, MEAS-01). The
  statistics, the split rule, the seed, the margins and the retention suite
  are protected constants. Never add a flag, file or environment variable
  that changes them, an override that releases a withheld model, a
  comparison that changes a verdict, or a path by which
  a test pair, a pair kept out with one or a retention-suite case reaches
  clustering, `basal-finetune`, `basal-calibrate` or a distillation. Set the
  test pairs aside before anything else reads the rows. `measure` refuses to
  run while a constant is unset; never fill one in to make a run pass. Tests
  pass fixture constants and a synthetic fixture suite to the function the
  command wraps.
- `measure` also asks the earlier releases it is given the same items and
  writes one label per gated statistic into the record: `better`, `worse`
  or `cannotTell` (REQ-MODEL-COMPARISON, 8.9, ADR-0048, MEAS-03). The
  verdict, the gated statistics and what `package` accepts must be the same
  for any set of earlier releases, including none. Compute the verdict
  first. Never serve a release whose record names another split rule, and
  never let a failure to read or serve an earlier release fail the run:
  list it as not compared.
- `basal-finetune` and `basal-calibrate` accuracy reports are discarded; only
  the refit temperatures are kept (8.8). They are not the measurement.
- A user's training examples come only from `cluster`: drop clusters below
  the minimum size, match each kept cluster to one of the user's exported
  filters or a suggested filter by basal decisions, and pass rows to a model
  only as a format-2 state (CAT-01). No model writes text. With too few rows,
  write no release; never ask the user to annotate. The project's own runs
  on approved public data, the constants study and dataset-tuned starting
  models, build examples from the data's published labels (8.9), never from
  a user's rows.
- `train` takes the settings it passes to basal's tools only from the
  protected constants file; never add a flag, file or environment variable
  that changes them (TOOL-01).
- Run basal's tools only at the pinned basal tag. Use only basal models and
  models derived from them (REQ-BASAL-MODELS).
- Every artifact carries base, fused adapter, tokenizer, calibration file,
  runtime, quantization, basal lineage, trained and suggested filters and
  dataset lineage, and a trained model its measurement record. A record
  holds numbers and digests only, never row text or one row's answer.
- Read only inputs that are `approved` in this repository's `licenses.yaml`
  (LIC-01, architecture section 14). Never add an excluded or unlisted model,
  dataset or corpus; `licenses.yaml` is protected. Run the personal-data scrub before any corpus is used and record
  it in the corpus manifest (section 14).
- The project and Premium build releases only with the public framework
  commands (`scrub`, `cluster`, `train`, `derive`, `measure`, `check`,
  `package`, section 8.11). Never add a private training path or a second implementation of a
  check (TOOL-01).
- `ops/` is the project's run tooling (ADR-0050, RUN-01). On a pod it runs
  only a public command or `ops/study evaluate`, which calls the framework's
  functions and computes no measurement statistic itself; `ops` only counts
  and tabulates results and imports none of numpy, scipy, pandas, torch or
  scikit-learn. Upload only what the run manifest names: approved, scrubbed
  corpora, inputs built from them on the Mac, published weights, fixtures
  and earlier project runs' outputs, never a snapshot or export. Use only an
  image that `ops/runpod/image.lock.json` on `main` lists. Build the pod
  environment from the allowlist; never pass a write credential. Terminate
  the pod in every outcome, because a stopped pod keeps its volume and its
  bill, and respect the GPU-hour budget. `local-training` never imports
  `ops`. Publish from the Mac after `check`, and run the `measure` whose
  record a release carries on the Mac, never on a pod.
- `check` runs `decisions check` from `github.com/bajor/unpolar-inference`, built
  from the tag recorded in `model-import.lock.json` (ADR-0037); never
  reimplement a check, loosen the pinned contract or make app import depend on
  this CLI or its report (TOOL-01, MODEL-08).
- `model-import.lock.json` is protected: it names the inference tag, the
  contract `VERSION` and a tree hash per contract path. `product.lock.json` is
  protected too: it names the product commit whose REQ table the tests are
  checked against and, from R2, whose redactor and dataset schema `scrub` and
  the importer use. Update each in its own change, with the checks rerun, and
  never point either at an untagged or edited revision. The pin-bump pipeline
  moves `model-import.lock.json` to each newer DecisionKit release, merges a
  MINOR one when the checks pass and leaves a MAJOR one to a maintainer
  (PIN-01, ADR-0052). What a device may
  import is defined by the contract the inference repository publishes and the
  app pins (architecture sections 8.5 and 30.4); this repository cannot widen
  it.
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
- Before any push (from R2+), run every verification skill in `.agents/skills/`.
  Run `.agents/skills/verify-performance-sync/SKILL.md` before every push
  whenever any training/derivation performance metric, limit, or
  `docs/measurements/history/` file changed, updating
  `github.com/bajor/unpolar-performance` if out of sync before pushing (task
  `066j`). The advisory `architecture-diagram` skill re-renders
  `docs/diagrams/architecture.svg` from the package manifests when run on
  demand or nightly (`DIAG-01`, ADR-0064). The `metrics-history` skill records
  the metrics with the UTC time and the measured commit under
  `docs/measurements/history/` (HIST-01); never hand-edit either output.
- Report no metric you did not measure. CI uses synthetic fixtures only, and
  no user's measurement record enters this repository or its metrics history
  (HIST-01).
