---
type: ADR
status: Accepted
amends: "0075 (adds formal blocking classification-parity gate CLASS-01 and verify-engine-classification skill before ENG-05 removes llama.cpp), 0080 (extends R2 pragmatic formal verification beyond memory/session safety to end-to-end real-model classification equivalence), 0084 (adds CLASS-R2-01 and CLASS-01 to R2 before ENG-05 and REL-R2-01), 0085 (extends frozen R1 b12110 parity references with per-language ground-truth classification metrics and seeded classification defect checks), 0091 (wires CLASS-01 into R3 Apple-first optimization trials and release sign-off), 0094 (adds CLASS-01 to OPT-GUARD-01 Tier 2 and protects formal/engine-classification-parity.yaml and docs/measurements/classification-parity/** from opt/* tampering), 0095 (enforces CLASS-01 across Linux screening and authoritative Apple Mac + iPad promotion in R3-07b and R3-08)"
---
# ADR-0096. Formal same-model classification parity gate (`CLASS-01`) and `verify-engine-classification` skill for R2 and R3

## Context

In R2, `github.com/bajor/unpolar-inference` replaces `llama.cpp`'s model layer
and `BasalRuntime` with the project's own modular Rust engine (`ENG-01`..`ENG-05`,
[ADR-0075](0075-r2-before-the-talk-and-one-rust-engine.md)), and in R3 the
engine undergoes intensive optimization across CPU GEMM, 18-layer Gated DeltaNet
prefill, memory layout / KV-GDN compression, threadpool/prefix reuse, and macOS
Metal kernels (`R3-02`..`R3-08`,
[ADR-0091](0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md),
[ADR-0095](0095-swap-r3-r4-apple-first-opt-rulesets-and-device-reachability.md)).

Existing R2 formal verification (`verify-engine-formal`, `FORM-01`, `FORM-02`,
`TCB-01`, [ADR-0080](0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md))
proves Static Arena bounds, zero Rust hot-path heap allocation, FFI/ABI safety,
`.uvocab` v1 parsing, and session state-machine isolation. However, a memory-safe,
UB-free, fast engine can still silently misclassify real posts on the same
bundled models that worked in R1 (`basal-omni-pico` Q8_0 248k on macOS and
`pico-t` 40k on iOS/iPadOS) due to subtle defects: swapped option-code
indexing, broken NFC/BPE tokenization, Polish-only regressions masked by an
English-heavy average, collapsed or saturated softmax outputs, KV/GDN state
bleed across sequential posts, or accumulated numerical drift across R2/R3
optimization steps.

**[user requirement, 2026-12-28 UTC]** Add a formal verification check and
verification skill in R2 and R3, activated immediately after writing the Rust
engine, to verify that the engine actually works end-to-end and classifies
correctly on the exact same models that worked equally well previously (the
frozen R1 `llama.cpp b12110` baseline).

## Decision

1. **Introduce blocking gate `CLASS-01` (Formal Same-Model Engine
   Classification Parity) in R2 and R3 (inherited by R4+):**
   - Defined in [section 20.3](../20-enforcement.md#203-gate-catalog) (Stage
     `P B R I`) and governed by machine-readable contract
     [`docs/specs/engine-classification-parity.example.yaml`](../specs/engine-classification-parity.example.yaml)
     (pinned in `github.com/bajor/unpolar-inference` at `POL-01`-protected
     `formal/engine-classification-parity.yaml`, outside `contract/` so
     reference metadata refreshes do not force a `MODEL-08` MAJOR bump).
   - Delivered in R2 by card
     [`CLASS-R2-01`](../r2-delivery/tasks/CLASS-R2-01-formal-engine-classification-parity-skill-and-gate.md)
     (`trail: FV`, `depends_on: ["ENG-04b", "ENG-04c", "FV-03"]`), which gates
     both **`ENG-05`** (prohibiting removal of `llama.cpp` until the Rust
     engine passes `CLASS-01` on the exact same models) and
     **`OPT-GUARD-R2-01`** (wiring `CLASS-01` into `cargo xtask opt-trial`
     Tier 2 for R2 `O12`, R3 `R3-02`..`R3-08`, and R4 `R4-05`).
2. **Enforce six formal classification-equivalence invariants on the exact
   same bundled R1 models (`basal-omni-pico` and `pico-t`):**
   - **Invariant 1 — Same-model & exact post-NFC tokenization identity:** run
     the exact R1 bundled GGUF models (`basal-omni-pico Q8_0` 248k on
     `macos-decision` Metal, `macos-cpu-ref`, and `linux-opt-host` CPU;
     `pico-t` 40k on `ios-decision` ARM64 CPU `floor-mobile`, `macos-cpu-ref`,
     and `linux-opt-host` CPU) with their compiled `.uvocab` v1
     (`canonical_vocab_sha256` verified) and require `100%` identical post-NFC
     `token_ids`, `state_end`, and option `code_ids` against the frozen R1
     `llama.cpp b12110` reference on every corpus post (EN and PL).
   - **Invariant 2 — End-to-end functional sanity ("actually works"):** every
     readout is finite and sums to `1.0 ± 1e-4`; probabilities across distinct
     corpus posts are non-degenerate (rejecting collapsed, constant, or uniform
     outputs); and dedicated unambiguous EN + PL golden discrimination probes
     (clear match vs clear non-match with fixed ground truth) pass with `100%`
     classification accuracy and calibrated confidence separation.
   - **Invariant 3 — Non-chaining per-model, per-language (`en` AND `pl`), and
     per-threshold (`0.5`, `0.7`, `0.85`) classification parity & quality
     non-inferiority:** compare EVERY R2 and R3 engine build directly against
     the immutable `POL-01`-protected frozen R1 `llama.cpp b12110` baseline
     (`perf/parity-ref-b12110-{floor-mobile,floor-mac}.jsonl`, never chaining
     against the prior R2/R3 commit) on the committed 200–300 post bilingual
     `bench/fixtures/picot-golden-pl-en.jsonl` corpus plus `DEC-01` golden
     vectors and `n_ubatch`/`n_batch` chunk boundaries (`63/64/65/511/512/513`):
     - `FilterGate.covers` Flip Rate `<= 0.5%` overall AND separately on `en`
       AND separately on `pl` at thresholds `0.5`, `0.7`, and `0.85` (target
       `0%` on same-device/same-kernel);
     - On items carrying ground-truth `reference_label`, classification quality
       must be non-inferior to the frozen R1 `b12110` baseline evaluated on the
       same model and language slice (`en` and `pl` separately):
       `Delta Accuracy >= -0.005`, `Delta F1 >= -0.005`,
       `Delta Brier <= +0.005`, and `Delta ECE (10-bin) <= 0.005`;
     - Numerical & logit bounds (preventing softmax saturation from hiding
       broken logits): centered option-logit
       `|(z_i - mean(z))_rust - (z_i - mean(z))_ref| <= 1e-2`, calibrated
       probability diff `<= 0.01`, and top-16 last-position logit cosine
       similarity `>= 0.9999` (same-device/same-kernel) / `>= 0.999`
       (cross-backend Metal vs CPU or Linux x86_64 vs Apple).
   - **Invariant 4 — Multi-question `seq_copy` & sequential order invariance
     (zero cross-post bleed):** 1-, 3-, and 9-question `seq_copy` evaluations
     match independent full decode within `<= 0.01` probability and `0` flips
     outside the `0.01` threshold band; running the bilingual corpus
     sequentially in forward order vs reversed/shuffled order (including EN↔PL
     `LangSwitchReprefill` without unloading the model) yields identical
     classifications (`<= 0.01` probability diff, `0` unexpected decision flips).
   - **Invariant 5 — Automatic `DebugTap` fault localization on breach:** when
     any `CLASS-01` check fails, `verify-engine-classification` runs two-process
     `decisions debug-tap-compare` (`ENG-04c`) against frozen
     `perf/debug-tap-ref-b12110-*.jsonl` to pinpoint the exact first diverging
     layer and operator.
   - **Invariant 6 — Rebase-invariant anti-drift, 7 seeded negative proofs, and
     `OPT-GUARD-01` anti-tamper:** `verify-engine-classification` tracks
     per-module `module_tree_sha256` over classification-critical files, proves
     7 seeded classification defects fail deterministically (swapped answer
     option index, logit bias shift `> 1e-2`, Polish-only NFC/tokenization
     break, stale GDN state leak across sequential posts, collapsed constant
     probabilities, chained-reference drift bypass, and threshold flip rate
     `> 0.5%`), and places `formal/engine-classification-parity.yaml`,
     `perf/parity-ref-b12110-*.jsonl`, `bench/fixtures/picot-golden-pl-en.jsonl`,
     and `.agents/skills/verify-engine-classification/**` under `POL-01` and
     `opt/*` anti-tamper protection.
3. **Add repo-local verification skill `verify-engine-classification` in
   `github.com/bajor/unpolar-inference`:**
   - Draft stored at
     [`agents/unpolar-inference/.agents/skills/verify-engine-classification/SKILL.md`](../../agents/unpolar-inference/.agents/skills/verify-engine-classification/SKILL.md)
     and qualified in `CLASS-R2-01` via `create-formal-verification-skill` /
     `maintain-formal-verification-skill`.
   - Runs in three explicit execution modes aligned with
     [ADR-0092](0092-local-only-device-testing-and-withdraw-self-hosted-runners.md)
     (zero self-hosted GitHub Actions runners) and
     [ADR-0095](0095-swap-r3-r4-apple-first-opt-rulesets-and-device-reachability.md)
     (`DEV-REACH-01`):
     1. `--mode ci-synthetic` (GitHub Actions `ubuntu-latest` PR Stage `B` job
        `linux-classification-parity`): runs the full `CLASS-01` harness on a
        synthetic fixture model, executes all 7 seeded negative proofs, checks
        per-module `module_tree_sha256` drift, and validates committed physical
        parity evidence records under `docs/measurements/classification-parity/`;
     2. `--mode linux-screening` (`linux-opt-host` during R3 `R3-02`..`R3-05`
        `OPT-GUARD-01` Tier 2): runs the real `basal-omni-pico` and `pico-t`
        GGUF + `.uvocab` v1 models on Linux `x86_64` CPU against frozen R1
        references before any trial enters Tier 3/4 or merges onto
        `opt/linux-frontier`;
     3. `--mode full-models --device <floor-mac|floor-mobile>` (local physical
        Apple hardware under `DEV-REACH-01` + `tools/device-lock` for R2
        `CLASS-R2-01`, `ENG-05`, `O12`, `REL-R2-01`, and R3 `R3-06`, `R3-07b`,
        `R3-08`): authoritatively qualifies `basal-omni-pico` (`macos-decision`
        Metal + `macos-cpu-ref`) and `pico-t` (`ios-decision` ARM64 CPU on
        `iPad Air M3` + `macos-cpu-ref`), archiving timestamped JSON + Markdown
        reports under `docs/measurements/classification-parity/`.

```text
Legend: --> gates / invokes; [ ] artifact or gate.

[ENG-04b + ENG-04c + FV-03] (Rust engine written)
   |
   v
[CLASS-R2-01] (installs CLASS-01 + verify-engine-classification + 7 seeded)
   |
   +--> [ENG-05] (cannot remove llama.cpp until CLASS-01 passes on same models)
   |       |
   |       v
   |    [ENG-05b] --> [REL-R2-01] (CLASS-01 mandatory R2 exit gate)
   |
   +--> [OPT-GUARD-R2-01] (wires CLASS-01 into opt-trial Tier 2 & opt-hillclimb)
           |
           v
        [R2 O12] & [R3-02..R3-06] (every trial screened against frozen R1 ref)
           |
           v
        [R3-07b + R3-08] (authoritative Mac+iPad CLASS-01 before main & R4)
```

## Consequences

- **Positive:**
  - Closes the gap between low-level memory/session formal proofs (`FORM-01`,
    `FORM-02`, `TCB-01`) and actual end-to-end post classification correctness
    on the exact R1 models (`basal-omni-pico`, `pico-t`).
  - Separates `en` and `pl` classification metrics (`Flip Rate`, `Delta F1`,
    `Delta Accuracy`, `Delta Brier`, `Delta ECE`) so an English-only win can
    never hide a Polish classification regression in R2 or R3.
  - Prevents drift accumulation across dozens of R3 `open-source-inference-engines`
    optimizations by anchoring every check directly to immutable frozen R1
    `llama.cpp b12110` references.
  - Integrates seamlessly into `OPT-GUARD-01` Tier 2, `DEV-REACH-01`, and
    GitHub Actions CI without introducing self-hosted runners or unrepeatable
    manual checks.
- **Trade-offs:**
  - Adds one focused R2 card (`CLASS-R2-01`, bringing active R2 cards in
    `docs/r2-delivery/tasks/` from `24` to `25`) and one additional `ubuntu-latest`
    CI job (`linux-classification-parity`).
  - Running the full 200–300 post corpus on real models takes extra time in
    `OPT-GUARD-01` Tier 2 and physical `R3-07b` promotion; this is explicitly
    accepted because correctness and same-model classification parity take
    precedence over raw CI speed ([ADR-0084](0084-r2-engine-first-type-design-and-hardening.md)).
