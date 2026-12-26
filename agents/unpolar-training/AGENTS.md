# AGENTS.md: github.com/bajor/unpolar-training

**Renamed and activated in late R1, 2026-12-19 UTC ([ADR-0077](../../docs/adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)):**
the canonical repository name is now **`github.com/bajor/unpolar-post-training`**,
whose active R1+ agent instructions live in
[agents/unpolar-post-training/AGENTS.md](../unpolar-post-training/AGENTS.md)
(late R1 runs weight-preserving BF16 -> `Q4_K_M`/`Q5_K_M`/`Q8_0` quantization,
40k EN+PL vocabulary trimming on `runpod.com`, and Mac-side public Hugging Face
publication in cards `071c`/`071d`/`071f`). The R5 open model tuning rules
below (`scrub`, `train`, `measure`, `OPEN-01`, `MEAS-01`, `MEAS-03`) remain
deferred to R5 (ADR-0081).

This repository is the public Apache-2.0 training framework, `local-training`
(architecture sections 8.8, 8.10 and 8.11, ADR-0036, ADR-0081), with which the
project tunes its models in the open in R5: ingest of openly licensed public
datasets, training of the Mac model with the pinned open-source
LoRA/GGUF/calibration toolchain (ADR-0090), derivation of the iOS
model, measurement of both against the original (8.9, ADR-0047) and
publication of each release with what is needed to repeat it
(REQ-OPEN-TRAINING, OPEN-01). All commands start in R5. The R1 trim and its
checks belong only to the inference repository. No user data reaches this
repository or a run: the app collects and exports nothing (REQ-NO-COLLECTION,
ADR-0081). The project's own runs use rented RunPod GPUs (ADR-0050). Nothing
here ships in the signed app, the product repository never depends on this
one, and importing a model into the app needs neither this framework nor its
reports; the app never downloads a release, the user imports the release
file.

- Python with uv, pyright strict and ruff. Pure functions for deduplication,
  split decisions and lineage; files, GPUs and models only in adapters.
- Nobody labels anything for a run (ADR-0029): examples come only from the
  published labels of approved public datasets. Never add an annotation
  input.
- Every model `train` produces, and every model `derive` makes from one, is
  measured against its original by `measure` and is released only with the
  verdict `noWorse` (REQ-MEASURED-RELEASE, 8.9, ADR-0047, MEAS-01). The
  statistics, the split rule, the seed, the margins and the retention suite
  are protected constants. Never add a flag, file or environment variable
  that changes them, an override that releases a withheld model, a
  comparison that changes a verdict, or a path by which
  a test item, an item of a test item's group or a retention-suite case
  reaches LoRA fine-tuning, temperature calibration or a distillation. Set the
  test items aside before anything else reads the corpus. `measure` refuses to
  run while a constant is unset; never fill one in to make a run pass. Tests
  pass fixture constants and a synthetic fixture suite to the function the
  command wraps.
- `measure` also asks the project's earlier releases it is given the same
  items and
  writes one label per gated statistic into the record: `better`, `worse`
  or `cannotTell` (REQ-MODEL-COMPARISON, 8.9, ADR-0048, MEAS-03). The
  verdict, the gated statistics and what `package` accepts must be the same
  for any set of earlier releases, including none. Compute the verdict
  first. Never serve a release whose record names another split rule, and
  never let a failure to read or serve an earlier release fail the run:
  list it as not compared.
- Training-time and calibration-time accuracy logs are discarded; only
  the refit temperatures are kept (8.8). They are not the measurement.
- Training examples come only from approved openly licensed public datasets
  and their published labels (8.9), passed to a model only as an admitted
  declarative decision prompt (`basal-format-2` or R4+ `declarative-v2`,
  ADR-0090); never from a user's data, which project runs never receive
  (REQ-OPEN-TRAINING, ADR-0081). No model writes text. With too few test
  items, write no release.
- `train` takes the settings it passes to the pinned open-source training
  toolchain only from the protected constants file; never add a flag, file or
  environment variable that changes them (TOOL-01).
- Run only the pinned lockfile/container open-source (`LIC-01`-approved
  permissive OSI) training toolchain and `unpolar-inference`'s `decisions` CLI
  (zero mandatory `basal` CLI dependency per ADR-0090). Admit only
  `LIC-01`-approved dense starting models (ADR-0082, ADR-0090).
- Every artifact carries base, fused adapter, tokenizer, calibration file,
  runtime, quantization, starting-model/contract lineage and dataset lineage,
  and a trained model its measurement record. A record holds numbers and
  digests only, never item text or one item's answer.
- Every published release carries the framework tag, the recipe and
  constants digest, the dataset revisions and digests, the run report, the
  measurement record, a datasheet and a model card; `package` refuses a
  release missing one (REQ-OPEN-TRAINING, OPEN-01).
- Read only inputs that are `approved` in this repository's `licenses.yaml`
  (LIC-01, architecture section 14). Never add an excluded or unlisted model,
  dataset or corpus; `licenses.yaml` is protected. Run `scrub` with this
  repository's own redaction configuration before any corpus is used and
  record it in the corpus manifest (section 14, PRIV-01).
- The project builds releases only with the public framework commands
  (`scrub`, `train`, `derive`, `measure`, `check`, `package`, section 8.11). Never add a private training path or a second implementation of a
  check (TOOL-01).
- `ops/` is the project's run tooling (ADR-0050, RUN-01). On a pod it runs
  only a public command or `ops/study evaluate`, which calls the framework's
  functions and computes no measurement statistic itself; `ops` only counts
  and tabulates results and imports none of numpy, scipy, pandas, torch or
  scikit-learn. Upload only what the run manifest names: approved, scrubbed
  corpora, inputs built from them on the Mac, published weights, fixtures
  and earlier project runs' outputs, and nothing else. Use only an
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
  checked against. Update each in its own change, with the checks rerun, and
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
- Every training and answer request uses an admitted declarative decision
  prompt (`basal-format-2` or R4+ `declarative-v2`, ADR-0090) with the
  filter's question in it; the state is the storage window, never cut further
  (REQ-RUNTIME-PROMPTS, DEC-02). Never bake a question into weights or add a
  category head (ADR-0032). Under `TOOL-01`, `local-training`'s prompt renderer
  must pass CI byte- and token-exact train/serve parity against pinned
  `unpolar-inference` frozen golden fixtures (`contract/basal-format2/` and
  `contract/declarative-v2/`, keyed by `(decision_contract,
  canonical_vocab_sha256, render_config_sha256)` per `uvocab-v1-format.md`
  §3.1) and, for synthetic fixture models, pinned `decisions render-prompt`
  output.
- `derive` trims the vocabulary once per primary, or distills a student on
  answers from the exact shipped primary tuple (the exported GGUF and its
  calibration file, served through `unpolar-inference`'s pinned `decisions`
  CLI per ADR-0090), never from training-time float weights. Merge/fuse every
  adapter and export it to GGUF before release; never ship an unfused adapter.
  Every derived artifact records `derived_from`, the recipe digest and its
  derivation record, and keeps its primary's dense architecture (MODEL-04).
- Before any push (from R5), run every verification skill in `.agents/skills/`.
  Run `.agents/skills/verify-performance-sync/SKILL.md` before every push
  whenever any training/derivation performance metric, limit, or
  `docs/measurements/history/` file changed, updating
  `github.com/bajor/unpolar-performance` if out of sync before pushing (task
  `066j`). The advisory `architecture-diagram` skill re-renders
  `docs/diagrams/architecture.svg` from the package manifests when run on
  demand or nightly (`DIAG-01`, ADR-0064). The `metrics-history` skill records
  the metrics with the UTC time and the measured commit under
  `docs/measurements/history/` (HIST-01); never hand-edit either output.
- Report no metric you did not measure. CI uses synthetic fixtures only
  (HIST-01).
