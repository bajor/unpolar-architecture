---
type: Issue
id: "R4-02"
trail: R4-CORE
release: R4
repository: github.com/bajor/unpolar-inference
depends_on: ["R4-01"]
status: Deferred
---
# R4-02. CPU quantized GEMM, panel dequantization, runtime ISA dispatch, and packed weight cache studies

**[user requirement, 2026-12-27 UTC; Deferred to R4; [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)]**
Implement and benchmark the CPU matrix-multiplication, dequantization, and ISA
dispatch optimizations prioritized in `R4-01` from
`github.com/bajor/open-source-inference-engines` across `iOS/iPadOS` ARM64,
`Android` `arm64` CPU (when admitted by `R3-05`, [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)),
`macOS` CPU reference, and `Windows 11 x64` / `Linux x86_64` no-dGPU laptops.

## Read first

- [Task R4-01](R4-01-r4-engine-optimization-catalog-and-profiling-gate.md)
- [Section 38](../../38-r4-engine-optimization.md)
- [Section 34](../../34-inference-optimization.md)
- [Gate catalog (`OPT-01`, `PERF-13`, `MODEL-05`, `TCB-01`, `MOD-01`, `BUILD-01`, `LIC-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Panel / sliced weight dequantization (eliminating large F32 scratch):**
   - Evaluate fixed-buffer panel/slice dequantization on the CPU BLAS fallback
     path (adapting the bounded-buffer slicing pattern from `ExLlamaV2 T5`
     `max_dq_size` and `ExLlamaV3 T6` `MAX_RECONSTRUCT_SLICE_N`, originally
     designed for GPU reconstruction, to CPU `ggml-blas`/panel GEMM) wherever
     the CPU path still allocates a full-matrix F32 dequant buffer, measuring
     peak `phys_footprint` (`M2`) and `n_ubatch` headroom on `floor-mobile`.
2. **Direct int8 GEMM & on-the-fly tile repacking (`Q8_0 × Q8_0` / `iqk`):**
   - Benchmark direct int8 quantized GEMM with dynamically quantized
     activations and on-the-fly tile repacking (`llama.cpp T1/T13/T14/T16`,
     `ik_llama.cpp T1/T3/T36`, `MNN T1`, `ExecuTorch T2`, `LiteRT-LM T21`) on
     ARM64 (`SDOT`/`i8mm`/`SME`) and x86_64 (`AVX2`/`AVX-512`), comparing
     prefill latency (`M1`), peak memory (`M2`), and drift (`MODEL-05 <= 0.01`,
     `M3`) against the post-R3 baseline.
3. **Single-binary runtime CPU ISA dispatch:**
   - Where `R4-01` selects instructions unavailable on every admitted floor CPU
     (e.g., `i8mm` on A17+/M2+ vs M1 iPad, or `AVX-512` vs `AVX2` on x86_64),
     implement safe runtime feature dispatch (`MNN T7`, `Cactus T17`) gated by
     `BUILD-01` and tested on lowest-common-denominator floor hardware.
4. **Offline-packed read-only `MAP_SHARED` weight cache study (optional adopt):**
   - Measure whether an explicit-version, read-only `MAP_SHARED` packed weight
     file outside `phys_footprint` (`MNN T16`, `ExecuTorch T14`, `LiteRT-LM T7`,
     [section 34.5](../../34-inference-optimization.md#345-leads)) yields a
     qualifying gain over direct on-the-fly int8 GEMM without breaking
     read-only weight mapping, disk caps, or stock-GGUF fallback.
5. **Parallel trial execution (`next-ticket-r4` / `OPT-GUARD-01`), `opt/linux-frontier` integration & 3-repo docs:**
   - Execute each `OPT-R4-<nnn>` candidate in an isolated `git worktree` via
     `opt-hillclimb` and `cargo xtask opt-trial` (primary crate scope:
     `crates/backend-ggml-cpu`, `crates/ggml-sys` patches; serialized Linux
     screening under `bench-lock`), auto-merging Linux-verified Pareto winners
     onto `opt/linux-frontier` (`frontier-merge-lock`) for authoritative Apple
     promotion in `R4-07b`, archiving dated records for every rejected trial,
     and documenting every merged winner across `unpolar-inference`,
     `unpolar-architecture`, and `unpolar-performance` ([ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)).

## Verification and acceptance

- Every adopted technique passes `OPT-01`, `PERF-13` (zero regressions across
  all active `(configuration × language)` rows), `MODEL-05` (`<= 0.01` drift),
  `TCB-01`, `MOD-01`, `BUILD-01`, and `FORM-02`.
- Rejected candidates retain dated measurement records explaining why they were
  not adopted.

## Stop conditions

Do not start before `R4-01` is owner-approved. Never adopt a technique that
copies weights into writable heap memory, breaks `REQ-DEVICE-FLOOR` on M1 /
AVX2 floor hardware, or drifts beyond `MODEL-05`.
