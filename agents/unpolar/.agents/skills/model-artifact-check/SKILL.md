---
name: model-artifact-check
description: Use when a model artifact becomes a bundled default or a release candidate of this app - the macos-decision basal GGUF, the derived ios-decision GGUF (pico-t or a distilled student), a calibration file or a model manifest. Runs the pinned decisions check of github.com/bajor/unpolar-inference through this repository's make targets to validate size caps, the basal contract and lineage, conformance with the basal engine and numerical validity, then licenses and the load-time memory charge, before the artifact can ship.
---

# model-artifact-check (draft)

Draft for the unpolar monorepo. Rules: `docs/architecture/08-ml-architecture.md`
section 8.10, `30-inference-placement.md` sections 30.2 to 30.4 and
`29-device-performance.md` sections 29.3 and 29.4. The R1 `make` targets
(`check-models`, `check-conformance`, `check-artifact`, `model-size-built`) are
delivered in R1 cards `071a` and `072a` (`make artifact-load-delta` and the
`unpolar-model-artifact` GitHub Actions workflow activate in R2+, ADR-0070). The checks are the inference
repository's (ADR-0037): `check-models`, `check-conformance` and
`check-artifact` run `decisions check` from the tag `Package.resolved` pins and
never reimplement it.

## Export rules

1. Every model is a basal model directory: GGUF weights, `basal.json` with
   `"prompt": 2`, tokenizer, chat template and a calibration file of format 2
   that states its option orders. An adapter is fused into its base with
   `basal-fuse-adapter` and exported with `basal-export-gguf`; no adapter
   ships unfused. The lineage ends at a base in the basal register
   (REQ-BASAL-MODELS).
2. `macos-decision`: stock pico Q8_0, pinned by SHA-256. No re-quantization or
   format change without a new device measurement.
3. `ios-decision`, `pico-t`: in R1, initially produced as `Q8_0` (same quant as
   its parent) by `decisions derive` in `github.com/bajor/unpolar-inference`
   (`071`/`071b`, ADR-0055, ADR-0072), then upgraded in late R1
   (`071c`/`071d`/`071g`, ADR-0077) to weight-preserving single-step BF16 ->
   `Q4_K_M` (or `Q5_K_M`/`Q8_0` comparison variants) produced in
   `github.com/bajor/unpolar-post-training` and verified by `decisions check`
   from `github.com/bajor/unpolar-inference` (`071e`), against the pinned import
   contract (from R4, `local-training derive` in
   `github.com/bajor/unpolar-post-training` derives iOS variants from trained
   Mac primaries, ADR-0081, ADR-0084). It applies the deterministic,
   corpus-free, BPE-merge-closed Polish + English balanced trim (section 8.10):
   keeps all byte tokens, every format-2 code as a single token, the chat
   template's control tokens, and a balanced Polish + English Latin-script
   vocabulary up to the 40,000-token (`<= 572 MiB`, ADR-0072) budget with every
   token and merge on each kept token's merge chain, and drops the other
   embedding rows and merges.
4. `ios-decision`, student: pico's architecture with fewer layers and the
   trimmed tokenizer, distilled only on answers of the shipped primary tuple.
5. No file or manifest carries a category head, a question list or prompt text
   (DEC-02).

## Steps

1. Manifest: run `make check-models`. MODEL-01 (artifact bytes within the
   cap), MODEL-04 (`derived_from`, recipe and derivation record digests for
   `ios-decision`, the parent's architecture), DEC-02 (the basal contract and
   no baked task), BUDGET-03 (every budget number cites a measurement), LIC-01
   (every input approved in `licenses.yaml`), and — starting in R4 for
   trained models (`ADR-0055`, `ADR-0081`, `ADR-0084`) — MEAS-01 (a model with a fused adapter, or
   derived from one, lists a `noWorse` measurement record) must pass.
2. Conformance: run `make check-conformance ARTIFACT=<path>` on the macOS host
   (DEC-01): the model's DEC-01 golden prompts through `BasalRuntime`, then
   the
   unmodified `basal-selfcheck` at the pinned tag against the shipped
   reference of the base model; for a fused or trimmed model, against a
   reference made by `basal-selfcheck --make-reference` from `basal-serve` on
   that model's own files.
3. Numerical validity: run `make check-artifact PROFILE=<profile> ARTIFACT=<path>`
   (MODEL-05).

   ```text
   fixtures = "perf/fixtures/decision-prompts-v1.jsonl"
   for prompt in fixtures:
     p = readout(artifact, prompt)          # calibrated, one option order
     require all(isfinite(x) for x in p)
     if artifact.kind == "trim":
       require max_abs_diff(readout_from_identical_pieces(artifact, prompt),
                            readout(parent, prompt)) <= 0.01  # MODEL-05
     if envelope.state_reuse != "none":
       require max_abs_diff(readout_reused_state(artifact, prompt), p) <= 0.01
   ```

4. Load charge (R2+): run `make artifact-load-delta PROFILE=<profile> ARTIFACT=<path>`
   on the host. In a fresh process, measure the footprint before and after load.
   The increment must not exceed the ledger entry. An increment close to the
   file size means the weights were copied: reject.
5. Derivation record: it names its teacher's tuple hash, the recipe digest,
   the trim rule version or answer corpus digest and the tokenizer digest. It holds no
   quality number: a trained model's quality is in its measurement record
   (step 1), which this skill checks for presence and never recomputes.
6. Device (R2+): hand the artifact to the `unpolar-model-artifact` GitHub Actions
   `device-lab` workflow (`ADR-0070`), which runs `device-perf` on the floor devices with 3 completions per case.

## Report

| Check | Result |
|---|---|
| Artifact bytes against cap | value and cap |
| MODEL-04 lineage, DEC-02, BUDGET-03, LIC-01 | pass or fail |
| DEC-01 vectors and `basal-selfcheck` | pass or fail; agreement outside near ties |
| MODEL-05 readouts, trim and reused state | finite yes or no; max difference |
| Load increment against ledger | value and entry |
| Derivation record | present, missing or not applicable |

## Never

- Ship a model whose lineage does not end at a registered basal base.
- Bake a question into weights or add a category head (ADR-0032).
- Train the iOS model on labels; it comes only from `derive` (MODEL-04).
- Change the envelope, a model cap or an engine ledger value here: they belong
  to the inference contract and change there, in their own reviewed change,
  which this repository takes by moving its pin. Never in the same change as
  the artifact.

## Acceptance

All checks pass on the host, the report table is complete, and the
artifact pipeline is started for device validation.
