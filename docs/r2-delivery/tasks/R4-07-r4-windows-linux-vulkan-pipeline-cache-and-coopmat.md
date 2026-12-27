---
type: Issue
id: "R4-07"
trail: R4-BACKENDS
release: R4
repository: github.com/bajor/unpolar-inference
depends_on: ["R4-01"]
status: Deferred
---
# R4-07. Windows 11 x64 and Linux x86_64 Vulkan backend optimizations: pipeline cache, host overhead, and `coopmat`

**[user requirement, 2026-12-27 UTC; Deferred to R4; [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)]**
Optimize the `backend-ggml-vulkan` desktop backend on `Windows 11 x64` and
`Linux x86_64` (covering both no-dGPU iGPU laptops and optional dGPUs from R3)
using the Vulkan techniques cataloged in
`github.com/bajor/open-source-inference-engines`.

## Read first

- [Task R4-01](R4-01-r4-engine-optimization-catalog-and-profiling-gate.md)
- [Section 38](../../38-r4-engine-optimization.md)
- [Section 37: Cross-Platform Chrome and Firefox Limits and Native Builds (R3)](../../37-cross-platform-and-browser-limits.md)
- [Gate catalog (`OPT-01`, `PERF-13`, `PLAT-01`, `MODEL-05`, `MOD-01`, `BUILD-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Persistent on-disk Vulkan pipeline cache & fast cold start:**
   - Implement and measure persistent SPIR-V / Vulkan pipeline caching on disk
     plus reduced upload copies (`ExecuTorch T47`, `uzu T59`, `crabml T15`,
     `LiteRT-LM T5`), cutting cold-start first-item latency (`model_load_cold_ms`
     and `cold_to_warm_ratio`) for `unpolar-host` on `floor-windows` and
     `floor-linux`.
2. **Host submission overhead, push constants & timeline semaphores:**
   - Benchmark lighter Vulkan barriers, push constants, timeline semaphores,
     and watchdog-safe work splitting (`llama.cpp T59`, `uzu T59`, `crabml T15`,
     `MNN T21`), measuring end-to-end `unpolar-host` latency and RSS on iGPU
     laptops without dedicated GPUs.
3. **Cooperative matrix (`coopmat1`/`coopmat2`) & W8A8/int8 kernels:**
   - Benchmark Vulkan `coopmat1`/`coopmat2` and int8/W8A8 GEMM + FlashAttention
     (`llama.cpp T60`, `MNN T21`) with runtime Vulkan device capability
     detection so older iGPUs fall back cleanly to standard SPIR-V shaders or
     `backend-ggml-cpu`.
4. **Parallel trial execution (`next-ticket-r4` / `OPT-GUARD-01` on RTX 2060 + iGPU), `opt/linux-frontier` integration & 3-repo docs:**
   - Execute each Vulkan `OPT-R4-<nnn>` candidate in an isolated `git worktree`
     (primary crate scope: `crates/backend-ggml-vulkan`) via `opt-hillclimb`
     and `cargo xtask opt-trial` on `linux-opt-host` (RTX 2060 `6 GiB` Vulkan
     1.3 + `coopmat1` under exclusive `vulkan-lock`, `< 4.5 GiB` VRAM cap) for
     rapid screening, followed by no-dGPU iGPU verification on `floor-windows`
     and `floor-linux` (EN and PL `1,200`-char worst-case posts, `MODEL-05
     <= 0.01` vs CPU ref, clean `R3-05`-compatible `build-only` handling if an
     OS was deferred), auto-merging Linux-verified winners onto
     `opt/linux-frontier` for `R4-07b`, archiving dated rejection records, and
     documenting every merged winner across `unpolar-inference`,
     `unpolar-architecture`, and `unpolar-performance` ([ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)).

## Verification and acceptance

- Every adopted Vulkan optimization passes `OPT-01`, `PERF-13` on all
  `R3-01`-admitted Windows/Linux floor devices, `MODEL-05` (`<= 0.01` drift),
  `MOD-01`, `BUILD-01`, and `PLAT-01`.
- Rejected candidates retain dated measurement records.

## Stop conditions

Do not start before `R4-01` is owner-approved. If `R3-01`/`R3-02` shipped
strictly `backend-ggml-cpu` without `backend-ggml-vulkan` on Windows and/or
Linux, do not silently introduce a new GPU backend here: either record an
explicit owner-approved decision in `R4-01` authorizing Vulkan backend
activation as part of `R4-07` or close the unaffected OS rows as
`not-applicable (CPU-only in R3)` with a dated decision record. Do not add Android Vulkan, Hexagon, OpenCL, WebGPU, SYCL, or CUDA backends in
R4 (Android stays `arm64` CPU-only in R3/R4 per [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md);
CUDA stays in R6 `ENG-R6-01`; `Android × Chrome`, `iOS/iPadOS × Firefox`, and
`Edge` remain excluded).
