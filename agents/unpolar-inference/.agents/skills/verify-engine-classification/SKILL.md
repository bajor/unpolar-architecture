---
name: verify-engine-classification
description: Use after writing the R2 Rust engine (ENG-04b/ENG-04c/CLASS-R2-01/ENG-05), before every R2 O12 or R3 R3-02..R3-08 optimization merge, and whenever classification-critical crates, tokenizer, format-2 prompts, DecisionKit readout, engine-build-config.yaml, or ggml kernels change in unpolar-inference. Enforces blocking gate CLASS-01: verifies the engine works end-to-end and classifies equally well on the exact same R1 models (basal-omni-pico and pico-t) against frozen b12110 references across EN and PL, binds evidence to code_tree_hash in append-only reports, runs 7 seeded negative proofs, and pinpoints diverging layers via DebugTap on failure.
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

## Covered paths (hashed into append-only evidence reports, NOT into `SKILL.md`)

Coverage hashes (`code_tree_hash` + per-module `module_tree_sha256` across all
10 engine crates and config/readout paths) are recorded inside append-only
evidence reports under `docs/measurements/classification-parity/` so routine
engine PRs and `opt/*` trials NEVER need to edit `POL-01`-protected `SKILL.md`:

- `crates/unpolar-core/src/**`, `crates/unpolar-admission/src/**`,
  `crates/unpolar-arena/src/**`, `crates/unpolar-tokenizer/src/**`,
  `crates/unpolar-ggml-spi/src/**`, `crates/backend-ggml-cpu/src/**`,
  `crates/backend-ggml-metal/src/**`, `crates/unpolar-ggml-runtime/src/**`,
  `crates/ggml-sys/**`, `crates/unpolar-ffi/src/**`,
  `Sources/DecisionKit/**`, `engine-build-config.yaml`,
  `formal/engine-classification-parity.yaml`, `contract/basal-format2/**`,
  `bench/fixtures/picot-golden-pl-en.jsonl`,
  `bench/fixtures/class-probes-pl-en.jsonl`, `perf/parity-ref-b12110-*.jsonl`.

## Six invariants (never violate — numbered identically to ADR-0096 and §20.3)

1. **Same-model & exact post-NFC tokenization identity:** run the exact R1
   bundled models (`basal-omni-pico Q8_0` 248k and `pico-t Q8_0` 40k, plus any
   `071`-selected `pico-t` quantization frozen in `CLASS-R2-01`) with their
   compiled `.uvocab` v1 (`canonical_vocab_sha256` verified) and require `100%`
   identical post-NFC `token_ids`, `state_end`, and option `code_ids` against
   the pinned `llama.cpp b12110` reference on every corpus post (EN and PL).
2. **End-to-end functional sanity ("actually works"):** every readout is finite
   and sums to `1.0 ± 1e-4`; corpus probability standard deviation `>= 0.05`
   (no collapsed/constant outputs); unambiguous EN and PL golden discrimination
   probes (`bench/fixtures/class-probes-pl-en.jsonl`, admitted only when the
   frozen `b12110` reference itself passes them with `>= 0.30` separation) pass
   with `100%` accuracy and `>= 0.30` pos-vs-neg separation.
3. **Non-chaining per-model & per-language (`overall`, `en`, `pl`) parity and
   ground-truth non-inferiority (with `MODEL-05` `0.01` threshold band):**
   compare strictly against the immutable `POL-01`-protected `b12110` reference
   pinned by `frozen_reference_sha256` (`floor-mac`, `floor-mobile`, or
   `linux-x86_64`; NEVER chain against a prior R2/R3 commit):
   - **`0` `FilterGate.covers` flips outside the `0.01` threshold band
     (`|p_ref - threshold| > 0.01`)** on `overall`, `en`, AND `pl` at
     thresholds `0.5`, `0.7`, and `0.85` (raw total flip rate `<= 0.5%` on
     `same_device_same_kernel`, target `0%`; `<= 1.0%` diagnostic on
     `cross_backend`);
   - On ground-truth labeled items (`reference_label`,
     `min_labeled_items_per_slice >= 50`), per-model AND per-language:
     **`0` additional errors outside the `0.01` threshold band**,
     `Delta Accuracy >= -0.01`, `Delta F1 >= -0.01`,
     `Delta Brier <= +0.005`, and `Delta ECE (10-bin) <= 0.005` vs frozen
     `b12110`;
   - Numerical bounds: centered option-logit
     `|(z_i - mean(z))_rust - (z_i - mean(z))_ref| <= 1e-2`, calibrated
     probability diff `<= 0.01`, top-16 last-position logit cosine similarity
     `>= 0.9999` (same-device/same-kernel) and `>= 0.999` (cross-backend).
4. **Multi-question `seq_copy` & sequential order invariance (zero cross-post
   bleed):** 1/3/9-question `seq_copy` matches independent full decode within
   `<= 0.01` prob diff and `0` flips outside the `0.01` threshold band;
   `forward`, `reversed`, and `seeded_shuffle_with_lang_switch` (with EN↔PL
   `LangSwitchReprefill` without unloading) produce identical classifications
   (`<= 0.01` prob diff, `0` unexpected flips outside the `0.01` band).
5. **Automatic `DebugTap` fault localization on frozen probes & `DEC-01`
   prompts:** on any `CLASS-01` failure, run `decisions debug-tap-compare`
   against `perf/debug-tap-ref-b12110-{floor-mobile,floor-mac}.jsonl`
   (`ENG-04c` + `CLASS-R2-01` probe snapshots) to pinpoint the exact first
   diverging layer and operator, and log failing corpus post IDs, `token_ids`,
   option logits, and probabilities.
6. **Evidence-bound `code_tree_hash` anti-drift & 7 seeded negative proofs:**
   every physical report records `code_tree_hash`, per-module
   `module_tree_sha256`, model SHA-256s, `.uvocab` `canonical_vocab_sha256`,
   and `frozen_reference_sha256`; all 7 seeded defects
   (`SEED-CLASS-01`..`SEED-CLASS-07`) fail deterministically.

## Steps

1. **Scope & evidence-freshness check:**
   Compute `code_tree_hash` and per-module `module_tree_sha256` over the
   covered paths above and compare with the latest archived reports under
   `docs/measurements/classification-parity/`. If no covered path changed since
   the last verified report matching `code_tree_hash`, report
   "verify-engine-classification not applicable (evidence current)" and stop.
   Drift flags required re-verification (never edits `SKILL.md`).
2. **CI / fast deterministic mode (`--mode ci-synthetic`):**
   ```sh
   cargo xtask verify-classification --mode ci-synthetic
   ```
   Verifies `formal/engine-classification-parity.yaml`, synthetic-model parity,
   all 7 seeded negative proofs (`SEED-CLASS-01`..`SEED-CLASS-07`), append-only
   evidence integrity, and (on `main` and `promote/r<3|4>-*`) that latest
   archived physical `floor-mac` and `floor-mobile` reports match the current
   `code_tree_hash`.
3. **Fast Tier 2 canary mode (`--mode fast-canary`, `OPT-GUARD-01` Tier 2 on
   `linux-opt-host` or `floor-mac` CPU ref):**
   ```sh
   cargo xtask verify-classification --mode fast-canary
   ```
   Runs all unambiguous EN+PL probes (`bench/fixtures/class-probes-pl-en.jsonl`),
   a 64-post stratified EN/PL canary, order-invariance subset, and the 7 seeded
   proofs within the `~3 min` Tier 2 target.
4. **Full Linux screening mode (`--mode linux-screening`, `OPT-GUARD-01`
   Tier 4 on `linux-opt-host` under `bench-lock` for R3 `R3-02`..`R3-05`):**
   ```sh
   python3 ../unpolar-architecture/.agents/skills/verify-unpolar-architecture/scripts/device_reachability_check.py --ticket <ticket-id> --json
   cargo xtask verify-classification --mode linux-screening
   ```
   Runs full real `basal-omni-pico` and `pico-t` models on Linux `x86_64` CPU
   against frozen `perf/parity-ref-b12110-linux-x86_64.jsonl`.
5. **Authoritative physical Apple device mode (`--mode full-models`, R2
   `CLASS-R2-01` / `ENG-05` / `O12` / `REL-R2-01` and R3 `R3-06` / `R3-07b` /
   `R3-08` on `floor-mac` and `floor-mobile` under `DEV-REACH-01` +
   `tools/device-lock`):**
   ```sh
   python3 ../unpolar-architecture/.agents/skills/verify-unpolar-architecture/scripts/device_reachability_check.py --ticket <ticket-id> --json
   cargo xtask verify-classification --mode full-models --device floor-mac
   cargo xtask verify-classification --mode full-models --device floor-mobile
   ```
   Qualifies `basal-omni-pico` (`macos-decision` Metal + `macos-cpu-ref`) and
   `pico-t` (`ios-decision` ARM64 CPU on `iPad Air M3` + `macos-cpu-ref`) and
   writes append-only reports to
   `docs/measurements/classification-parity/<YYYY-MM-DD>-<code_tree_hash_prefix>-<device>.{json,md}`
   (zero simulator substitution).
6. **Automatic `DebugTap` fault localization on failure:**
   If any invariant fails, run `decisions debug-tap-compare` against frozen
   `perf/debug-tap-ref-b12110-{floor-mobile,floor-mac}.jsonl` (`ENG-04c` +
   `CLASS-R2-01` probe references) to locate the first diverging layer/op before
   proposing any fix.

## Never

- Chain `CLASS-01` against a prior R2/R3 optimization commit instead of the
  immutable frozen `llama.cpp b12110` reference pinned by
  `frozen_reference_sha256`.
- Substitute an iOS Simulator, mock tensor stub, or English-only subset for a
  physical `floor-mac` or `floor-mobile` `--mode full-models` qualification.
- Edit `SKILL.md` on `opt/*` branches or relax thresholds, delete/edit archived
  evidence under `docs/measurements/classification-parity/`, or modify
  `perf/parity-ref-b12110-*.jsonl` / `bench/fixtures/*.jsonl`.

## Acceptance

`cargo xtask verify-classification` passes all 6 `CLASS-01` invariants across
both bundled R1 models (`basal-omni-pico` and `pico-t`), all slices (`overall`,
`en`, `pl`), all three thresholds (`0.5`, `0.7`, `0.85` with `0` flips outside
the `0.01` threshold band), multi-question `seq_copy`, and sequential
order-invariance; all 7 seeded negative defects fail deterministically; and
append-only physical parity reports matching `code_tree_hash` are archived
under `docs/measurements/classification-parity/`.
