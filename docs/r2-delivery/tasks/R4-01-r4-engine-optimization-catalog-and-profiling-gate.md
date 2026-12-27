---
type: Issue
id: "R4-01"
trail: R4-CORE
release: R4
repository: github.com/bajor/unpolar-architecture
depends_on: ["R3-05", "R4-00b"]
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
  and [ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)
- [Task R4-00a](R4-00a-r4-linux-multitrack-supervisor-and-host-provisioning.md)
  and [Task R4-00b](R4-00b-r4-osie-pre-triage-and-parallel-analysis-completion.md)
- [`opt-trial-guard.example.yaml`](../../specs/opt-trial-guard.example.yaml)
- [Section 38: R4 Engine Optimization Program](../../38-r4-engine-optimization.md)
- [Section 34: Inference optimization program](../../34-inference-optimization.md)
- [Gate catalog (`OPT-01`, `PERF-13`, `MODEL-05`, `TCB-01`, `MOD-01`, `BUILD-01`, `LIC-01`)](../../20-enforcement.md#203-gate-catalog)
- [`github.com/bajor/open-source-inference-engines`](https://github.com/bajor/open-source-inference-engines) (`analyses/unpolar.toml`, `analyses/README.md`)

## Deliver

1. **Frozen snapshot & strict `unpolar`-chance filtering of `github.com/bajor/open-source-inference-engines`:**
   - Pin the completed `main` commit SHA of `open-source-inference-engines`
     produced by `R4-00b` (after pre-triage and `N = 4` parallel analysis
     completion of all relevant remaining engines beyond `8f4d729`'s `19`
     engines / `179` techniques).
   - Classify every entry in `analyses/unpolar.toml` into:
     (a) already adopted or superseded in R1–R3 (`O01`–`O15`, `ENG-*`, `R3-02`, `R3-06`),
     (b) out of scope (excluded `Hexagon` NPU / `OpenCL`-Adreno / `WebGPU` / `WASM`
     backends and excluded OS/browser targets; R5 Core ML ANE; R6 CUDA/HIP/SYCL —
     while `Android arm64 CPU` is IN scope when admitted by `R3-05` per
     [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)),
     (c) rejected at triage as low-chance / non-applicable for `unpolar`'s
     batch-1 `qwen35` 24-layer short-prefill decision workload (with explicit
     rationale so dead ends are not retried), or
     (d) **active R4 trial candidate** (`OPT-R4-<nnn>`) with a realistic chance
     of beating noise on `unpolar-inference`, mapped to exactly one
     implementation workstream (`R4-02`..`R4-07`), tagged with its **disjoint
     crate/file ownership set** (so `next-ticket-r4` dispatches up to `N = 3`
     conflict-free parallel worktrees on `linux-opt-host`), and verified for
     license compatibility (`LIC-01`).
2. **Post-R3 multi-platform profiling baseline (M1–M6 & `PhaseTimingsUs`) + `linux-opt-host` screening baseline:**
   - Capture or consolidate the frozen post-R3 `PERF-13` profile (`M1`–`M6`,
     `PhaseTimingsUs`, `ru_majflt`, `cold_to_warm_ratio`) on every owned floor
     device admitted by `R3-05` (`floor-mobile`, `floor-mac`, `floor-windows`
     no-dGPU laptop, `floor-linux` no-dGPU laptop, and `floor-android` if
     admitted by `R3-05`) **plus** the initial `opt/linux-frontier` CPU/Vulkan
     screening baseline on `linux-opt-host` (Ryzen 5 2600X + RTX 2060 under
     `bench-lock`) so R4 candidates are ranked by real measured bottlenecks,
     not assumptions.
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

Do not start before `R3-05` and `R4-00b` are `Done`. Do not start
`R4-02`..`R4-08` without explicit owner approval of `R4-01`. Zero BYOM, Core
ML ANE, imported sites, training, collection, or paid-feature scope may enter
R4.
