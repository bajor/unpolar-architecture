---
name: model-artifact-check
description: Use when producing or changing a model artifact or its export code in features/local-training or features/model-management - the derived ios-encoder Core ML model, its heads, the macos-decision GGUF or a model manifest. Validates size caps, lineage, licenses, numerical validity, allowed shapes and the load-time memory charge before the artifact can ship.
---

# model-artifact-check (draft)

Draft for the unpolar monorepo. Rules: `docs/architecture/08-ml-architecture.md`
section 8.10 and `29-device-performance.md` sections 29.3 and 29.4. The `make`
targets are proposed in bootstrap PRs [2/8] and [4/8].

## Export rules for `ios-encoder`

1. Pinned `coremltools` version from `uv.lock`; `mlprogram`; float16 compute.
2. Attention mask: a finite additive mask. The float32 minimum overflows in
   float16 and produced NaN outputs in M-2026-11-11.
3. int8 linear weights; 4-bit palettized embedding table; vocabulary trimmed
   to the derivation corpus.
4. One artifact holds batch 1 and batch 8, 128 tokens, with shared weights
   (enumerated shapes or multiple functions). Only shapes in the envelope.
5. Compile ahead of time with `xcrun coremlcompiler compile`. The handler never
   compiles.

For `macos-decision`: the GGUF file is pinned by SHA-256. No re-quantization
or format change without a new device measurement.

## Steps

1. Manifest: run `make check-models`. MODEL-01 (artifact bytes for all shapes
   together within the cap), MODEL-04 (`derived_from`, recipe and derivation
   record digests for `ios-encoder`), BUDGET-02 (a `macos-decision` manifest
   carries a request budget that matches its tokenizer and wrapper, a category
   head with one row per category, and no prompt text),
   BUDGET-03 (every budget number cites a measurement) and LIC-01 (every input
   approved in `licenses.yaml`) must pass.
2. Numerical validity: run `make check-artifact PROFILE=<profile> ARTIFACT=<path>`
   (MODEL-05).

   ```text
   # ios-encoder units: cpuOnly, cpuAndNeuralEngine; macos-decision: CPU
   fixtures = "perf/fixtures/model-inputs-v1.jsonl"
   for shape in artifact.shapes:
     reference = predict(artifact, cpuOnly, shape, fixtures)
     for unit in envelope.compute_units_allowed(profile):
       outputs = predict(artifact, unit, shape, fixtures)
       require all(isfinite(x) for x in every output)
       require max_abs_diff(outputs, reference) <= 0.01
   ```

3. Load charge: run `make artifact-load-delta PROFILE=<profile> ARTIFACT=<path>`
   on the host. In a fresh process, measure the footprint before and after load.
   The increment must not exceed the ledger entry. An increment close to the
   file size means the weights were copied: reject.
4. Derivation record: a student's record names its teacher's tuple hash and
   has a screen level (section 8.10 step 7). There is no quality check.
5. Device: hand the artifact to the `unpolar-model-artifact` Buildkite pipeline,
   which runs `device-perf` on the floor devices with 3 completions per case.

## Report

| Check | Result |
|---|---|
| Artifact bytes (all shapes) against cap | value and cap |
| MODEL-04 lineage, BUDGET-02, BUDGET-03, LIC-01 | pass or fail |
| MODEL-05 per compute unit and shape | finite yes or no; max difference |
| Load increment against ledger | value and entry |
| Derivation record | present, missing or not applicable |

## Never

- Ship two copies of the weights for two shapes.
- Train the iOS model on labels or add example-fitted prototypes; it comes
  only from `derive` (MODEL-04).
- Change the envelope, cap or ledger values in the same change as the artifact.

## Acceptance

All checks pass on the host, the report table is complete, and the
artifact pipeline is started for device validation.
