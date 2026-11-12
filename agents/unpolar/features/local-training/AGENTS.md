# AGENTS.md: features/local-training

Training of the Mac model and derivation of the iOS model (architecture
section 8.10). `derive` ships in R1, run by the project for the stock model;
personal training ships in R3 and runs on hardware the user controls. Nothing
here ships in the signed app; no Apple or browser module may import it.

- Python with uv, pyright strict and ruff. Pure functions for eligibility,
  deduplication, splits and lineage; files, GPUs and models only in adapters.
- Minus marks are collection signals, never rhetoric labels. Unmarked content is
  never a positive example. The system labels examples against the user's
  confirmed criteria; never ask the user to annotate.
- Skip training when data is insufficient or unreliable. Do not invent labels.
- Deduplicate before splitting into training, calibration and final evaluation.
  Never select a model on its final holdout.
- Every artifact carries base, adapter, tokenizer, runtime, quantization, fitted
  calibration, criteria revision and dataset lineage.
- Read only inputs that are `approved` in `licenses.yaml` (LIC-01). Never add
  an excluded or unlisted model, dataset or corpus; `licenses.yaml` is
  protected. Run the personal-data scrub before any corpus is used and record
  it in the corpus manifest (section 14).
- The project builds its releases only with the public toolkit commands
  (`scrub`, `train`, `derive`, `check`, `package`, section 8.11). Never add a
  private training path or a second implementation of a check (TOOL-01).
- Only the Mac (primary) model is trained on labels. Never add a training path,
  label input or example-fitted prototype for the iOS model; the iOS model comes
  only from `derive` (MODEL-04).
- `derive` scores the corpus with the exact shipped primary tuple (GGUF,
  adapter, prompt contract, calibration, pinned llama.cpp), never with
  training-time float weights. Every derived artifact records `derived_from`,
  the recipe digest and its agreement report.
- Report no metric you did not measure. CI uses synthetic fixtures only.
