---
type: Issue
id: "CLASS-R2-01"
trail: FV
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-04b", "ENG-04c", "FV-03"]
owner_gate: false
status: Deferred
release: R2
---
# CLASS-R2-01. Formal same-model engine classification parity gate (`CLASS-01`) and `verify-engine-classification` skill for R2 and R3

**[user requirement, 2026-12-28 UTC; Deferred to R2 immediately after writing
the Rust engine (`ENG-04b`, `ENG-04c`, `FV-03`), gating `ENG-05` and
`OPT-GUARD-R2-01`; [ADR-0096](../../adr/0096-r2-r3-formal-engine-classification-parity-verification.md)]**
Install blocking gate **`CLASS-01`** and repo-local verification skill
**`verify-engine-classification`** in `github.com/bajor/unpolar-inference` so
that immediately after the R2 Rust engine is written (before `ENG-05` removes
`llama.cpp`) and across every R2 `O12` and R3 `R3-02`..`R3-08` optimization,
the engine is formally verified to work end-to-end and classify real EN+PL
posts at least as well as R1 `llama.cpp b12110` on the exact same bundled
models (`basal-omni-pico` and `pico-t`).

## Read first

- [ADR-0096](../../adr/0096-r2-r3-formal-engine-classification-parity-verification.md)
  and [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)
- [`engine-classification-parity.example.yaml`](../../specs/engine-classification-parity.example.yaml)
- [`picot-benchmark-golden.schema.json`](../../specs/picot-benchmark-golden.schema.json)
- Draft skill [`verify-engine-classification`](../../../agents/unpolar-inference/.agents/skills/verify-engine-classification/SKILL.md)
- [ENG-04b](ENG-04b-qwen35-hybrid-graph-and-sliced-lm-head.md),
  [ENG-04c](ENG-04c-debug-tap-layer-by-layer-parity-verification.md),
  [FV-03](FV-03-uvocab-kani-fuzz-dti-tla-tcb01-and-engine-skill.md),
  [ENG-05](ENG-05-replace-llama-cpp-with-the-rust-engine.md), and
  [OPT-GUARD-R2-01](OPT-GUARD-R2-01-autonomous-perf-hillclimbing-guardrails.md)
- Gate `CLASS-01` in [section 20.3](../../20-enforcement.md#203-gate-catalog)
  and [`inference-ci.example.yml`](../../specs/inference-ci.example.yml)

## Deliver

1. **Pin `POL-01`-protected classification parity contract
   (`formal/engine-classification-parity.yaml`):**
   - Copy and pin [`engine-classification-parity.example.yaml`](../../specs/engine-classification-parity.example.yaml)
     into `formal/engine-classification-parity.yaml` (outside `contract/` so
     reference metadata updates do not force a `MODEL-08` MAJOR bump) and add
     `formal/engine-classification-parity.yaml`,
     `docs/measurements/classification-parity/**`, and
     `.agents/skills/verify-engine-classification/**` to
     `tools/protected-paths.yaml` (`POL-01`).
   - Extend the frozen R1 `llama.cpp b12110` parity reference format
     (`perf/parity-ref-b12110-{floor-mobile,floor-mac}.jsonl`, frozen while
     `llama.cpp` is still present before `ENG-05` removes it) so each record
     captures exact post-NFC `token_ids`, `state_end`, option `code_ids`,
     pre-temperature option logits, top-16 last-position logits, calibrated
     probabilities, `FilterGate.covers` decisions at `0.5`/`0.7`/`0.85`, and
     per-language (`en`, `pl`, `overall`) baseline classification metrics
     (`Accuracy`, `F1`, `Precision`, `Recall`, `Brier`, `10-bin ECE`) on
     `bench/fixtures/picot-golden-pl-en.jsonl` plus dedicated unambiguous EN+PL
     golden discrimination probes.
2. **Implement `cargo xtask verify-classification` (`CLASS-01`):**
   - Implement three explicit modes governed by
     `formal/engine-classification-parity.yaml`:
     - **`--mode ci-synthetic`:** runs on `ubuntu-latest` PR Stage `B`
       (`linux-classification-parity` in `inference-ci.example.yml`): validates
       `formal/engine-classification-parity.yaml`, checks per-module
       `module_tree_sha256` drift, executes the harness on a deterministic
       synthetic fixture model, executes all 7 seeded negative defects
       (`SEED-CLASS-01`..`SEED-CLASS-07`), and validates committed physical
       parity reports under `docs/measurements/classification-parity/`.
     - **`--mode linux-screening`:** runs on `linux-opt-host` in R3
       `OPT-GUARD-01` Tier 2 (`R3-02`..`R3-05`) on real SHA-256-verified
       `basal-omni-pico` and `pico-t` GGUF + `.uvocab` v1 models against frozen
       R1 `b12110` references.
     - **`--mode full-models --device <floor-mac|floor-mobile>`:** runs locally
       under `DEV-REACH-01` + `tools/device-lock` (zero simulator substitution)
       on owned Apple hardware (`floor-mac` `Mac16,12`: `basal-omni-pico`
       `macos-decision` Metal + `macos-cpu-ref` and `pico-t` `macos-cpu-ref`;
       `floor-mobile` `iPad Air M3`: `pico-t` `ios-decision` ARM64 CPU),
       enforcing all 6 `CLASS-01` invariants:
       1. `100%` exact post-NFC `token_ids`, `state_end`, and option `code_ids`
          match (`canonical_vocab_sha256` verified);
       2. finite probabilities summing to `1.0 ± 1e-4`, non-degenerate corpus
          stddev `>= 0.05`, and `100%` accuracy with `>= 0.30` separation on
          unambiguous EN+PL discrimination probes;
       3. non-chaining comparison strictly against frozen R1 `b12110`
          references: per-model AND per-language (`overall`, `en`, `pl`
          separately) `Flip Rate <= 0.5%` at `0.5`/`0.7`/`0.85`,
          `Delta Accuracy >= -0.005`, `Delta F1 >= -0.005`,
          `Delta Brier <= +0.005`, `Delta ECE <= 0.005`, centered option-logit
          diff `<= 1e-2`, calibrated prob diff `<= 0.01`, and top-16 logit
          cosine `>= 0.9999` (same-device) / `>= 0.999` (cross-backend);
       4. multi-question `seq_copy` parity (1/3 on iOS, 1/3/9 on macOS,
          `<= 0.01` prob diff, `0` flips outside `0.01` band) + `n_ubatch`/
          `n_batch` chunk boundaries (`63/64/65/511/512/513`) + sequential
          order-invariance (`forward`, `reversed`, `seeded_shuffle_with_lang_switch`
          without unloading the model, `<= 0.01` prob diff, `0` unexpected
          flips);
       5. automatic invocation of `decisions debug-tap-compare` (`ENG-04c`) on
          any parity breach to pinpoint the exact first diverging layer/op;
       6. structured JSON + Markdown report archived under
          `docs/measurements/classification-parity/` bound to commit SHA,
          model digests, `.uvocab` digests, and frozen R1 reference digests.
3. **Generate and qualify `.agents/skills/verify-engine-classification/SKILL.md`:**
   - Generate from the draft via `create-formal-verification-skill`, populate
     the per-module rebase-invariant `module_tree_sha256` map (`core`,
     `tokenizer`, `ggml_runtime`, `backend_cpu`, `backend_metal`, `ggml_sys`,
     `ffi`, `parity_contract`), and wire `module_tree_sha256` drift detection
     into `verify_inference_contract.py`.
4. **Wire into CI (`inference-ci.example.yml`) and run initial post-engine
   qualification:**
   - Add `linux-classification-parity` to `.github/workflows/ci.yml` and
     require it in `ci-gate`.
   - Run `cargo xtask verify-classification --mode full-models` on the newly
     written `ENG-04b` Rust engine on owned `floor-mac` and `floor-mobile`
     (`iPad Air M3`) against the frozen R1 `b12110` baseline and archive the
     passing qualification report under
     `docs/measurements/classification-parity/` ahead of `ENG-05`.
5. **7 seeded negative tests (`@task-CLASS-R2-01`):**
   - Prove every seeded defect in `formal/engine-classification-parity.yaml`
     (`SEED-CLASS-01`..`SEED-CLASS-07`) fails closed with an explicit
     `CLASS-01` error code:
     1. swapped answer option index;
     2. centered option-logit bias `+0.05` even under saturated softmax;
     3. Polish-only NFC/tokenization corruption while English passes;
     4. stale GDN state bleed across sequential posts;
     5. collapsed constant `0.5/0.5` probabilities;
     6. chained-reference drift bypass pointing at a non-frozen prior run;
     7. borderline perturbation causing `> 0.5%` `FilterGate.covers` flip rate
        at `0.7` on `pl` or `en`.

## Verification and acceptance

- `cargo xtask verify-classification --mode ci-synthetic` and CI job
  `linux-classification-parity` pass with all 7 seeded negative defects
  failing deterministically as expected.
- `cargo xtask verify-classification --mode full-models` passes on owned
  `floor-mac` (`basal-omni-pico` Metal + CPU, `pico-t` CPU) and `floor-mobile`
  (`pico-t` ARM64 CPU on `iPad Air M3`) against frozen R1 `llama.cpp b12110`
  references across `overall`, `en`, and `pl` slices with zero `CLASS-01`
  violations, and its JSON + Markdown reports are committed under
  `docs/measurements/classification-parity/`.
- `.agents/skills/verify-engine-classification/SKILL.md` and
  `formal/engine-classification-parity.yaml` are protected in
  `tools/protected-paths.yaml`, and editing a covered crate without updating
  its `module_tree_sha256` entry fails `verify_inference_contract.py`.

## Stop conditions

Do not start before `ENG-04b`, `ENG-04c`, and `FV-03` are `Done`. Never allow
`ENG-05` to remove `llama.cpp` if `CLASS-01` fails on either `basal-omni-pico`
or `pico-t` or on either language (`en` or `pl`), and never substitute a
simulator or chained non-frozen reference to pass `CLASS-01`.
