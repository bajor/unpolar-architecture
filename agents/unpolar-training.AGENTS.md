# AGENTS.md — unpolar-training

> Copy this file to the root of the `unpolar-training` repository as
> `AGENTS.md`. It extends the shared rules in the architecture repo (docs/15).

## Repository purpose

The self-hosted training pipeline and its transparency artifacts. It runs on the
**user's** machine (Linux/CUDA/Apple Silicon). It ingests an exported dataset,
deduplicates it, uses the `basal-2.0-max` teacher to label it against the fixed
taxonomy, runs `basal-finetune` to produce a LoRA adapter for `basal-2.0-mini`,
evaluates it, and writes a model card. It handles **no** user data of ours; there
is no server we operate in V1.

## You MAY modify

- Modules: `ingest`, `dedup`, `label` (teacher), `finetune`, `eval`, `cards`,
  `datasets` (manifest/datasheet).
- The public **dataset manifest** and **datasheet**, model-card templates, and the
  reproducible seed-fine-tune recipe.
- Tests and docs within this repo.

## You MUST NOT modify

- `unpolar-contracts` schemas or the taxonomy (consume them).
- On-device inference behavior (that is the app's).
- Dataset licenses — never relicense; the shipped model trains only on
  redistributable-licensed data (docs/14).

## Dependencies and stable contracts

- Depends on `unpolar-contracts` for the export-bundle and artifact schemas
  and the taxonomy.
- Produces a `ModelArtifact` conforming to `ModelArtifactMetadata`, pinning the
  `Dataset` revision and taxonomy version.

## Architectural invariants

- **Teacher labels, user feedback corrects.** User +/- is not the sole supervision
  for propaganda; it corrects labels and feeds preference, not the detector's
  definitions (ADR-0006, anti-filter-bubble).
- **Dataset→model traceability** is mandatory: every artifact names its dataset
  revision + source manifest + taxonomy version.
- **Clean-licensing rule**: restricted datasets (ToxiGen, PTC, CZLC) are mapped in
  the datasheet but excluded from any redistributed model.
- **Weights are never committed to git**; publish to Hugging Face / Releases and
  reference by URL + hash.
- Semantic **dedup happens here** (the server), not on the device.

## Testing responsibilities

- Dedup correctness; labeling-schema conformance; a tiny end-to-end `basal-finetune`
  smoke test; eval reproducibility (per-category precision/recall + calibration +
  a benign/controversial false-positive check). Do not invent metric values.

## Documentation responsibilities

- Keep the datasheet current (source, revision, license, redistribution status,
  categories supervised, language, known biases); every release updates a model
  card. State empirical assumptions explicitly.

## Cross-repository change protocol

- A change to the export bundle or artifact schema opens a project Trail with
  `unpolar-contracts` and `unpolar` (docs/15).

## Entire workflow expectations

- Capture enabled; private checkpoints; manual push. ML-specific review agent
  applies (docs/17): it inspects data licensing, leakage, calibration, and claims.

## Definition of done

Pipeline change verified on a smoke run; licenses respected; datasheet + model card
updated; traceability intact; metrics reported honestly (or marked as needing
measurement); Trail documents data provenance and risks.
