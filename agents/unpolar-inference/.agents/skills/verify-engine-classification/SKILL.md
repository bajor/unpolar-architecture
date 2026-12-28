---
name: verify-engine-classification
description: Use after writing the R2 Rust engine (ENG-04b/ENG-04c/CLASS-R2-01/ENG-05), before every R2 O12 or R3 R3-02..R3-08 optimization merge, and whenever classification-critical crates, tokenizer, format-2 prompts, or ggml kernels change in unpolar-inference. Enforces blocking gate CLASS-01: verifies the engine works end-to-end and classifies equally well on the exact same R1 models (basal-omni-pico and pico-t) against frozen R1 llama.cpp b12110 references across EN and PL, checks per-module module_tree_sha256 anti-drift, runs 7 seeded negative proofs, and pinpoints diverging layers via DebugTap on failure.
---

# verify-engine-classification (draft)

Draft local formal verification skill for `github.com/bajor/unpolar-inference`,
R2 and R3+ (installed and qualified by R2 card `CLASS-R2-01` using
`create-formal-verification-skill` and maintained via
`maintain-formal-verification-skill`, under blocking gate **`CLASS-01`** and
[ADR-0096](../../../../../docs/adr/0096-r2-r3-formal-engine-classification-parity-verification.md)).
Until `CLASS-R2-01` lands `cargo xtask verify-classification` and
`formal/engine-classification-parity.yaml`, report unavailable commands
honestly and never fabricate parity evidence.

## Coverage record (filled and maintained by `CLASS-R2-01`)

- **`module_tree_sha256` (per-module rebase-invariant hashes over
  classification-critical files):**
  - `core`: `<sha256>` -> `crates/unpolar-core/src/**` (`BasalFormat2` prompt rendering, option-code mapping, calibration, softmax/temperature, `FilterGate` semantics)
  - `tokenizer`: `<sha256>` -> `crates/unpolar-tokenizer/src/**` (Unicode 15.1.0 NFC normalizer, `.uvocab` v1 reader, `tok-bpe-bytelevel` encoder)
  - `ggml_runtime`: `<sha256>` -> `crates/unpolar-ggml-runtime/src/**` (Qwen3.5 hybrid 18-GDN + 6-GQA graph, `seq_copy`, `LangSwitchReprefill`, sliced `lm_head`, state reset)
  - `backend_cpu`: `<sha256>` -> `crates/backend-ggml-cpu/src/**` (CPU quantized GEMM, Accelerate/ISA dispatch, GDN/attention CPU kernels)
  - `backend_metal`: `<sha256>` -> `crates/backend-ggml-metal/src/**` (Metal GDN/attention/GEMM kernels, FP32 accumulation guards, sync barriers)
  - `ggml_sys`: `<sha256>` -> `crates/ggml-sys/**` (pinned `ggml/` sources and `ggml.patches[]`)
  - `ffi`: `<sha256>` -> `crates/unpolar-ffi/src/**` (logit/probability marshaling, session reset/cancel boundary)
  - `parity_contract`: `<sha256>` -> `formal/engine-classification-parity.yaml`, `contract/basal-format2/**`, `bench/fixtures/picot-golden-pl-en.jsonl`, `perf/parity-ref-b12110-*.jsonl`

## Invariants (never violate)

1. **Exact same R1 models, non-chaining frozen R1 anchor:** EVERY run compares
   directly against `POL-01`-protected frozen R1 `llama.cpp b12110` references
   (`perf/parity-ref-b12110-{floor-mobile,floor-mac}.jsonl`) on the exact same
   bundled models (`basal-omni-pico` Q8_0 248k and `pico-t` 40k). NEVER chain
   parity against a prior R2 or R3 commit.
2. **Real-model functional sanity ("actually works"):** every readout is
   finite and sums to `1.0 ± 1e-4`; corpus probability standard deviation
   `>= 0.05` (no collapsed/constant outputs); unambiguous EN and PL golden
   discrimination probes pass with `100%` accuracy and `>= 0.30` pos-vs-neg
   confidence separation.
3. **Exact post-NFC tokenization identity:** `100%` of corpus posts (EN and PL)
   produce identical post-NFC `token_ids`, `state_end`, and option `code_ids`
   under `.uvocab` v1 (`canonical_vocab_sha256` match) as frozen R1 `b12110`.
4. **Per-model AND per-language (`en` and `pl` separately) classification
   parity & non-inferiority:**
   - `FilterGate.covers` Flip Rate `<= 0.5%` on `overall`, `en`, AND `pl` at
     thresholds `0.5`, `0.7`, and `0.85` (target `0%` on same-device/same-kernel);
   - On ground-truth labeled items (`reference_label` in
     `bench/fixtures/picot-golden-pl-en.jsonl`), per-model AND per-language:
     `Delta Accuracy >= -0.005`, `Delta F1 >= -0.005`,
     `Delta Brier <= +0.005`, and `Delta ECE (10-bin) <= 0.005` vs R1 `b12110`;
   - Numerical bounds: centered option-logit
     `|(z_i - mean(z))_rust - (z_i - mean(z))_ref| <= 1e-2`, calibrated
     probability diff `<= 0.01`, top-16 last-position logit cosine similarity
     `>= 0.9999` (same-device/same-kernel) and `>= 0.999` (cross-backend).
5. **Multi-question `seq_copy` & sequential order invariance (zero cross-post
   bleed):** 1/3/9-question `seq_copy` matches independent full decode within
   `<= 0.01` prob diff and `0` flips outside the `0.01` threshold band;
   forward vs reversed vs seeded-shuffled (with EN↔PL `LangSwitchReprefill`)
   sequential runs produce identical decisions (`<= 0.01` prob diff, `0`
   unexpected flips).

## Steps

1. **Scope & per-module rebase-invariant drift check:**
   Recompute `module_tree_sha256` over the coverage record above. If every
   covered module hash matches its pinned entry and no new R2/R3 release gate
   requires fresh physical evidence, report
   "verify-engine-classification not applicable" and stop.
2. **CI / fast deterministic mode (`--mode ci-synthetic`):**
   ```sh
   cargo xtask verify-classification --mode ci-synthetic
   ```
   Verifies schema integrity of `formal/engine-classification-parity.yaml`,
   `module_tree_sha256` freshness, synthetic-model parity, all 7 seeded
   negative proofs (`SEED-CLASS-01`..`SEED-CLASS-07`), and committed physical
   evidence records under `docs/measurements/classification-parity/`.
3. **Linux screening mode (`--mode linux-screening`, R3 `R3-02`..`R3-05` on
   `linux-opt-host` via `OPT-GUARD-01` Tier 2):**
   ```sh
   cargo xtask verify-classification --mode linux-screening
   ```
   Runs `DEV-REACH-01` host check (`linux-opt-host`), loads the real local
   SHA-256-verified `basal-omni-pico` and `pico-t` models + `.uvocab` v1 on
   Linux `x86_64` CPU, and verifies all `CLASS-01` invariants against frozen R1
   references before any trial proceeds to Tier 3/4 or merges onto
   `opt/linux-frontier`.
4. **Authoritative physical Apple device mode (`--mode full-models`, R2
   `CLASS-R2-01` / `ENG-05` / `O12` / `REL-R2-01` and R3 `R3-06` / `R3-07b` /
   `R3-08` on `floor-mac` and `floor-mobile`):**
   ```sh
   cargo xtask opt-trial --check-reachability
   cargo xtask verify-classification --mode full-models --device floor-mac
   cargo xtask verify-classification --mode full-models --device floor-mobile
   ```
   Runs under `DEV-REACH-01` + `tools/device-lock` (zero simulator
   substitution) on:
   - `floor-mac` (`Mac16,12`): `basal-omni-pico` (`macos-decision` Metal +
     `macos-cpu-ref`) and `pico-t` (`macos-cpu-ref`);
   - `floor-mobile` (`iPad Air M3`): `pico-t` (`ios-decision` ARM64 CPU).
   Archives timestamped JSON + Markdown parity reports under
   `docs/measurements/classification-parity/<YYYY-MM-DD>-<sha>-<device>.{json,md}`
   (bound to commit SHA, model SHA-256s, `.uvocab` `canonical_vocab_sha256`,
   and frozen R1 reference digests).
5. **Automatic `DebugTap` fault localization on failure:**
   If ANY invariant fails on a real model, run `decisions debug-tap-compare`
   against `perf/debug-tap-ref-b12110-{floor-mobile,floor-mac}.jsonl`
   (`ENG-04c`) to identify the exact first diverging layer index and operator
   before proposing any fix.
6. **Seeded-break verification (whenever editing `verify-classification` or
   `formal/engine-classification-parity.yaml`):**
   Confirm all 7 seeded negative defects (`SEED-CLASS-01`..`SEED-CLASS-07`)
   fail deterministically with explicit `CLASS-01` failure codes, then advance
   only the changed entries of `module_tree_sha256`.

## Never

- Chain `CLASS-01` against a prior R2/R3 optimization commit instead of the
  immutable frozen R1 `llama.cpp b12110` reference.
- Substitute an iOS Simulator, mock tensor stub, or English-only subset for a
  physical `floor-mac` or `floor-mobile` `--mode full-models` qualification.
- Relax flip-rate, `Delta F1`, `Delta Accuracy`, `Delta ECE`, or centered
  option-logit thresholds, or edit `perf/parity-ref-b12110-*.jsonl` /
  `bench/fixtures/picot-golden-pl-en.jsonl` on an `opt/*` branch.

## Acceptance

`cargo xtask verify-classification` passes all 6 `CLASS-01` invariants across
both bundled R1 models (`basal-omni-pico` and `pico-t`), both languages (`en`
and `pl` separately), all three thresholds (`0.5`, `0.7`, `0.85`), multi-question
`seq_copy`, and sequential order-invariance; all 7 seeded negative defects fail
deterministically; `module_tree_sha256` matches the verified files; and
physical parity reports are archived under
`docs/measurements/classification-parity/`.
