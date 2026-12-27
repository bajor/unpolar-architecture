---
type: Issue
id: "R4-01"
trail: R4-CORE
release: R4
repository: github.com/bajor/unpolar-architecture
depends_on: ["R3-05"]
owner_gate: true
status: Deferred
---
# R4-01. R4 engine optimization catalog freeze, post-R3 profiling, and `OPT-01` prioritization gate

**[user requirement, 2026-12-27 UTC; HARD R4 PRE-IMPLEMENTATION DESIGN & CATALOG GATE; [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)]**
No R4 implementation card (`R4-02`..`R4-08`) may start until this catalog audit,
post-R3 profiling baseline, and prioritized optimization plan are completed and
explicitly approved by the product owner.

## Read first

- [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)
- [Section 38: R4 Engine Optimization Program](../../38-r4-engine-optimization.md)
- [Section 34: Inference optimization program](../../34-inference-optimization.md)
- [Gate catalog (`OPT-01`, `PERF-13`, `MODEL-05`, `TCB-01`, `MOD-01`, `BUILD-01`, `LIC-01`)](../../20-enforcement.md#203-gate-catalog)
- [`github.com/bajor/open-source-inference-engines`](https://github.com/bajor/open-source-inference-engines) (`analyses/unpolar.toml`, `analyses/README.md`)

## Deliver

1. **Frozen snapshot & triage of `github.com/bajor/open-source-inference-engines`:**
   - Pin the exact `main` commit SHA of `open-source-inference-engines` (starting
     from `8f4d729` with `179` rated techniques across `19` engines, plus any
     newly completed analyses from `analyses/README.md` such as `PowerServe`,
     `InferLLM`, `quant.cpp`, `TinyChatEngine`, `MLX Swift LM`, `SIE`, or
     `mistral.rs`).
   - Classify every entry in `analyses/unpolar.toml` into:
     (a) already adopted or superseded in R1–R3 (`O01`–`O15`, `ENG-*`, `R3-02`, `R3-06`),
     (b) out of scope (excluded `Hexagon` NPU / `OpenCL`-Adreno / `WebGPU` / `WASM`
     backends and excluded OS/browser targets; R5 Core ML ANE; R6 CUDA/HIP/SYCL —
     while `Android arm64 CPU` is IN scope when admitted by `R3-05` per
     [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)), or
     (c) active R4 candidate mapped to exactly one implementation card
     (`R4-02`..`R4-07`), with license compatibility verified (`LIC-01`).
2. **Post-R3 multi-platform profiling baseline (M1–M6 & `PhaseTimingsUs`):**
   - Capture or consolidate the frozen post-R3 `PERF-13` profile (`M1`–`M6`,
     `PhaseTimingsUs`, `ru_majflt`, `cold_to_warm_ratio`) on every owned floor
     device admitted by `R3-05` (`floor-mobile`, `floor-mac`, `floor-windows`
     no-dGPU laptop, `floor-linux` no-dGPU laptop, and `floor-android` if
     admitted by `R3-05`) so R4 candidates are ranked
     by real measured bottlenecks, not assumptions.
3. **Prioritized candidate matrix & patch/kernel governance decision:**
   - Rank active candidates for `R4-02`..`R4-07` by expected Amdahl speedup
     (`Σ share × (1 − 1 / speedup)`), memory headroom impact (`M2`/`TCB-01`),
     and numerical drift risk (`MODEL-05 <= 0.01`).
   - Record an explicit owner decision (and ADR amendment if needed) on whether
     R4 stays within `BUILD-01`'s `max_active_patches: 5` cap on `ggml` or
     raises the cap / admits MIT/Apache-2.0 kernel implementations inside
     `crates/backend-ggml-*` while preserving `MOD-01` and `POL-01`.
4. **Lock `OPT-01` acceptance rules & update specs:**
   - Finalize the R4 candidate table in
     [section 38](../../38-r4-engine-optimization.md) and confirm the `OPT-01`
     verification checklist for `R4-02`..`R4-08`.

## Verification and acceptance

- Every active R4 candidate traces to a pinned `open-source-inference-engines`
  commit SHA and technique heading with verified license compatibility.
- Post-R3 baseline profiles exist for all `R3-05`-admitted floor devices.
- Owner explicitly approves the prioritized R4 matrix and patch/kernel policy.
- `verify_architecture.py all` and `verify_performance_sync.py all` pass.

## Stop conditions

Do not start before `R3-05` is `Done`. Do not start `R4-02`..`R4-08` without
explicit owner approval of `R4-01`. Zero BYOM, Core ML ANE, imported sites,
training, collection, or paid-feature scope may enter R4.
