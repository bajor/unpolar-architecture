# AGENTS.md: features/local-training

Self-hosted personal training (release R3). Runs on hardware the user controls.
Nothing here ships in the signed app; no Apple or browser module may import it.

- Python with uv, pyright strict and ruff. Pure functions for eligibility,
  deduplication, splits and lineage; files, GPUs and models only in adapters.
- Minus marks are collection signals, never rhetoric labels. Unmarked content is
  never a positive example. The system labels examples against the user's
  confirmed criteria; never ask the user to annotate.
- Skip training when data is insufficient or unreliable. Do not invent labels.
- Deduplicate before splitting into training, calibration and final evaluation.
  Never select a model on its final holdout.
- Every artifact carries base, adapter, tokenizer, runtime, quantization, fitted
  calibration, criteria revision and dataset lineage. Unknown license blocks.
- Report no metric you did not measure. CI uses synthetic fixtures only.
