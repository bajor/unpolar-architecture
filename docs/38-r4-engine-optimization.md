---
type: Specification
status: Proposed
---
# 38. R4 Engine Optimization Program (Open-Source Inference Engines Catalog)

**[user requirement, 2026-12-27 UTC; [ADR-0091](adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)]**
This chapter is the single home for **Release R4**, an entire release dedicated
exclusively to **systematic, measurement-driven optimization of the project's
modular Rust inference engine (`github.com/bajor/unpolar-inference`)** grounded
in the techniques cataloged in
[`github.com/bajor/open-source-inference-engines`](https://github.com/bajor/open-source-inference-engines)
(published catalog view for unpolar:
<https://bajor.github.io/open-source-inference-engines/unpolar/>).

R4 runs **after `R3-05`** (once the R2 Rust engine and R3 Chrome + Firefox
native builds are shipped and measured across the admitted R1–R3 operating
systems: `iOS/iPadOS`, `macOS`, `Windows 11 x64`, `Linux x86_64`, and
`Android arm64` CPU when admitted by `R3-05`,
[ADR-0093](adr/0093-r3-add-firefox-desktop-and-android-companion.md)) and **before R5**
(BYOM, Core ML ANE, and imported site documents). It is **100% Free & Open
Source (Apache-2.0)** and adds zero BYOM, zero Core ML ANE, zero imported site
documents, zero training, zero data collection, zero iCloud sync, and zero paid
features (`REL-01`). Every R4 implementation card (`R4-02`..`R4-08`) is blocked
behind the hard owner catalog & profiling gate
[`R4-01`](r2-delivery/tasks/R4-01-r4-engine-optimization-catalog-and-profiling-gate.md).

## 38.1 Authoritative source catalog (`open-source-inference-engines`)

**[verified, 2026-12-27 UTC]** At `origin/main` commit `8f4d729` of
`github.com/bajor/open-source-inference-engines`, the machine-validated index
`analyses/unpolar.toml` lists **179 rated techniques** (**26 `high` fit** and
**153 `partial` fit**), each pinned to a specific report heading and full
40-character upstream commit SHAs across **19 analyzed open-source engines**:

- **Reference & mobile/edge engines:** `ggml-org/llama.cpp` (46),
  `pytorch/executorch` (19), `trymirai/uzu` (18), `alibaba/MNN` (17),
  `mlc-ai/mlc-llm` (14), `ikawrakow/ik_llama.cpp` (10),
  `google-ai-edge/LiteRT-LM` (8), `cactus-compute/cactus` (6),
  `UbiquitousLearning/mllm` (5).
- **Local CPU/GPU engines:** `turboderp-org/exllamav3` (8),
  `EricLBuehler/candle-vllm` (5), `OpenNMT/CTranslate2` (4),
  `lucienhuangfu/eLLM` (4), `turboderp-org/exllamav2` (4),
  `foldl/chatllm.cpp` (3), `crabml/crabml` (3), `lucasjinreal/Crane` (2),
  `kkokosa/dotLLM` (2), `Betelgeuse-AI/Betelgeuse` (1).
- **Open queue ingested at `R4-01` start:** any additional engine analyses
  landed in `analyses/unpolar.toml` before `R4-01` freezes (including queued
  mobile/small/Apple engines such as `PowerServe`, `InferLLM`, `quant.cpp`,
  `TinyChatEngine`, `MLX Swift LM`, `ANEMLL`, `SIE`, and `mistral.rs` listed in
  `analyses/README.md`).

**Platform filtering rule [design choice]:** R4 targets strictly the shipped
R1–R3 platform matrix:
- **`iOS / iPadOS` (`ios-decision`, ARM64 CPU)** — tightest memory (`124 MiB`
  cap / `< 115 MiB` real-load gate `078p`) and prefill latency envelope;
- **`Android` (`android-decision`, `arm64` CPU, `16 KiB` pages, when admitted by `R3-05`, [ADR-0093](adr/0093-r3-add-firefox-desktop-and-android-companion.md))** —
  mobile CPU prefill, RSS/LMK headroom, and thermal efficiency on owned `floor-android`;
- **`macOS Apple Silicon` (`macos-decision` Metal + `macos-cpu-ref`)** — shared
  by Safari XPC and R3 Chrome & Firefox `unpolar-host`;
- **`Windows 11 x64` and `Linux x86_64` (`ggml-cpu` and `ggml-vulkan`)** —
  explicitly optimizing no-dGPU floor laptops alongside iGPU/dGPU Vulkan paths.

Techniques that apply exclusively to excluded backends/platforms or future
releases are filtered out in `R4-01` and never enter R4 implementation:
- **Excluded backends & platforms ([ADR-0089](adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md), [ADR-0093](adr/0093-r3-add-firefox-desktop-and-android-companion.md)):**
  `Hexagon` NPU, Adreno `OpenCL`, Android host-pointer OpenCL, and
  in-browser `WebGPU`/`WASM` paths (`llama.cpp T62/T63/T65`, `MNN T20`,
  `crabml T14`, `MLC LLM T54`, `LiteRT-LM T17`).
- **Deferred releases:** Core ML / ANE (`ANE-01`, R5) and dedicated NVIDIA CUDA
  / HIP / ROCm / SYCL (`ENG-R6-01`, R6).

## 38.2 R4 workstream taxonomy and mapping to backlog cards

Every in-scope technique from `analyses/unpolar.toml` maps cleanly into six
measurable engineering workstreams (`R4-02`..`R4-07`), bookended by the hard
prioritization gate (`R4-01`) and cross-platform closure (`R4-08`):

| Card | Trail | Workstream & target platforms | Representative catalog techniques (`open-source-inference-engines` `8f4d729`) | Primary metrics targeted |
|---|---|---|---|---|
| [`R4-01`](r2-delivery/tasks/R4-01-r4-engine-optimization-catalog-and-profiling-gate.md) | `R4-CORE` | **Catalog freeze, post-R3 profiling & `OPT-01` gate** (owner gate) | Full `analyses/unpolar.toml` audit (`8f4d729` + newer), deduplication vs `O01`–`O15`/`ENG-*`/`R3-02`, post-R3 `PhaseTimingsUs` profile on all floor devices, `ggml.patches[]` / kernel-admission policy | Baseline M1–M6, predicted gain ranking |
| [`R4-02`](r2-delivery/tasks/R4-02-r4-cpu-quantized-gemm-panel-dequant-and-isa-dispatch.md) | `R4-CORE` | **CPU Quantized GEMM, panel dequantization & multi-ISA dispatch** (`iOS` & `Android` ARM64, `Windows`/`Linux` x86_64) | Panel/sliced dequantization (`ExLlamaV2 T5`, `ExLlamaV3 T6`); direct int8 Q8_0×Q8_0 / dynamic activation quantization (`llama.cpp T1/T13/T14/T16`, `MNN T1`, `ExecuTorch T2`, `LiteRT-LM T21`); on-the-fly tile repacking & `iqk_mul_mat` (`ik_llama.cpp T1/T3/T36`); runtime ISA dispatch (`Cactus T17`, `MNN T7`); read-only `MAP_SHARED` packed weight cache (`MNN T16`, `ExecuTorch T14`, `LiteRT-LM T7`) | M1 (prefill ms), M2 (removing `25.6 MiB` F32 scratch), M3 (`<= 0.01`) |
| [`R4-03`](r2-delivery/tasks/R4-03-r4-gated-deltanet-prefill-and-cpu-operator-fusions.md) | `R4-CORE` | **18-layer Gated DeltaNet CPU prefill & operator fusions** (`iOS` & `Android` ARM64, `Windows`/`Linux` CPU) | Two-pass & register-resident fused GDN recurrence (`ik_llama.cpp T11`, `MNN T10`, `mllm T7`, `uzu T20`, `CTranslate2 T29`); chunked WY/UT & FLA GDN prefill (`ChatLLM.cpp T2`, `Crane T2`, `ExecuTorch T9`, `uzu T5`, `ExLlamaV3 T15`, `llama.cpp T43`); streaming `conv1d` & GDN/norm/residual/FFN fusions (`ExLlamaV3 T17/T18`, `uzu T21/T47`, `candle-vllm T16/T29`, `MLC LLM T16/T17`, `ik_llama.cpp T8`, `llama.cpp T21/T45/T47/T48`); tiled CPU FlashAttention (`llama.cpp T33`, `ik_llama.cpp T6`, `MNN T8`) | M1 (prefill + per-question ms across 18 GDN + 6 attn layers), M6 op share |
| [`R4-04`](r2-delivery/tasks/R4-04-r4-memory-footprint-zero-init-kv-and-state-compression.md) | `R4-CORE` | **Memory footprint, zero-init elimination, compressed KV/GDN state & Static Arena** (`iOS` primary, `Android`/desktop RSS) | Zero-init (`memset`) elimination on graph metadata, KV & scratch + in-place view reuse (`llama.cpp T6` #34030, `T11` #32043, `crabml T5`, `LiteRT-LM T19`, `uzu T42/T17`, `ExecuTorch T17/T29`); `n_outputs_max = 1` & tight logit reservation (`llama.cpp T8`, `ExecuTorch T8`, `Cactus T10`, `MLC LLM T6/T8`, `uzu T18`, `LiteRT-LM T31`); drift-bounded KV quantization & FP16 GDN/conv state (`MNN T9/T11`, `ChatLLM.cpp T5/T7`, `ExLlamaV3 T10/T16`, `ExLlamaV2 T11`, `Betelgeuse T13`, `ik_llama.cpp T13`, `dotLLM T14`, `ExecuTorch T23`, `uzu T13`, `MLC LLM T19`); 1-question `n_seq_max = 1` / partial snapshot trade-off (`llama.cpp T44`, `MLC LLM T30`, `LiteRT-LM T11`) | M2 (`phys_footprint`, `cap_headroom_mib`, `TCB-01`), M3 (`<= 0.01`), M1 (`n_ubatch` headroom) |
| [`R4-05`](r2-delivery/tasks/R4-05-r4-threadpool-pcore-prefix-reuse-and-cold-start-prefetch.md) | `R4-CORE` | **Threadpool P-core scheduling, 37-token prefix reuse & cold-start prefetch/warmup** (all OSes) | Persistent P-core-only threadpool, spin/pause power saving, grain threshold & `userInteractive` QoS (`CTranslate2 T8`, `llama.cpp T17` #32378, `ExecuTorch T10/T11`, `MLC LLM T27`); 37-token system prefix reuse (`SystemPrefix3Slot` on desktop & headroom-gated mobile study: `llama.cpp T34`, `CTranslate2 T17`, `ExLlamaV2 T9`, `ExLlamaV3 T19`, `candle-vllm T18`, `Cactus T15/T16`, `uzu T24`, `MLC LLM T60`); selective `madvise(MADV_WILLNEED)` / `F_RDADVISE`, startup warmup & artifact cache (`llama.cpp T5/T12`, `ExecuTorch T13/T31`, `LiteRT-LM T5`) | M1 (cold + warm item ms), M5 (battery/thermal), `cold_to_warm_ratio`, `ru_majflt` |
| [`R4-06`](r2-delivery/tasks/R4-06-r4-macos-metal-gdn-fusions-and-command-pipelining.md) | `R4-BACKENDS` | **macOS Apple Metal backend optimizations** (`macos-decision`: Safari XPC + Chrome/Firefox `unpolar-host`) | Fused/chunked GDN & `SSM_CONV+SiLU` on Metal (`llama.cpp T46/T53/T58`, `MNN T19`, `uzu T5/T22`, `Crane T2`); async command buffers / `commitAndContinue`, concurrent dispatches & shader pipeline precompilation at load (`llama.cpp T50/T51/T52/T56`, `ExecuTorch T41`); Metal Q8_0 GEMM, Split-K & causal-triangle FlashAttention skipping (`MNN T17/T18`, `uzu T6/T33`); FP32 accumulation guarding `0.01` parity vs `macos-cpu-ref` (`MLC LLM T52`) | M1 (3- and 9-question Mac ms), `model_load_cold_ms`, `wired_memory_delta_mib`, M3 |
| [`R4-07`](r2-delivery/tasks/R4-07-r4-windows-linux-vulkan-pipeline-cache-and-coopmat.md) | `R4-BACKENDS` | **Windows 11 x64 & Linux x86_64 Vulkan backend optimizations** (`floor-windows`, `floor-linux`) | Persistent on-disk Vulkan pipeline cache, push constants, timeline semaphores & reduced host barriers/copies (`llama.cpp T59`, `ExecuTorch T47`, `uzu T59`, `crabml T15`, `MNN T21`); Vulkan `coopmat1`/`coopmat2` & W8A8/int8 GEMM + FlashAttention (`llama.cpp T60`, `MNN T21`) | M1 (Windows/Linux iGPU & dGPU ms), cold first-item ms, M2 RSS, M3 (`<= 0.01`) |
| [`R4-08`](r2-delivery/tasks/R4-08-r4-engine-optimization-release-signoff-and-r5-unlock.md) | `R4-CORE` | **R4 release sign-off, cross-platform `PERF-13` qualification & R5 unlock** (owner gate) | Integrated engine cutover in `unpolar`, full multi-OS `PERF-13` + `OPT-01` audit (Apple, Windows, Linux, and Android if admitted), adopted/rejected ledger publication on `unpolar-performance`, owner distribution sign-off, R5 unlock | Full M1–M6 across all admitted R1–R4 floor devices |

```text
Legend: --> must finish before; [ ] R4 backlog card.

[R3-05] (R3 Chrome + Firefox release closed)
   |
   v
[R4-01] (HARD R4 CATALOG & PROFILING GATE, owner_gate: true)
   |
   +--> [R4-02] CPU GEMM, panel dequant & ISA dispatch
   +--> [R4-03] 18-layer Gated DeltaNet CPU prefill & fusions
   +--> [R4-04] Memory footprint, zero-init, KV/GDN state & arena
   +--> [R4-05] P-core threadpool, 37-tok prefix reuse & prefetch
   +--> [R4-06] macOS Metal GDN, fusions & command pipelining
   +--> [R4-07] Windows/Linux Vulkan pipeline cache & coopmat
   |
   +----------------------------------------------------+
                                                        v
                                                     [R4-08] (R4 closure,
                                                              owner gate)
                                                        |
                                                        v
                                                [R5: BYOM + ANE + Sites]
```

## 38.3 Discipline, invariants, and blocking gate `OPT-01`

R4 inherits every experiment rule of [section 34.4](34-inference-optimization.md#344-rules-for-every-experiment)
and adds release-level enforcement via blocking gate **`OPT-01`**
([section 20.3](20-enforcement.md#203-gate-catalog)):

1. **Traceability to catalog evidence (`REQ-ENGINE-OPT-CATALOG`):** every
   candidate experiment in `R4-02`..`R4-07` cites its exact entry in
   `github.com/bajor/open-source-inference-engines` (`analyses/unpolar.toml`
   engine, technique heading `T<n>`, and upstream commit SHAs) or a dated
   analysis record committed there before measurement.
2. **One change and pre-run prediction:** each optimization PR isolates one
   technique (or one tightly coupled kernel pair), writes its predicted M1, M2,
   and M3 delta (plus M5 where energy/thermal is targeted, and the refutation
   criterion) into its measurement record before measuring, demonstrates a
   qualifying improvement in M1, M2, or M5 beyond noise threshold, and compares
   against the frozen post-R3 baseline and the last adopted R4 state.
3. **Zero regressions on any platform or language (`PERF-13`):** an optimization
   that accelerates one platform or language (`en`) while regressing another
   (`pl`, `ios-decision`, `android-decision`, `macos-decision`, `windows-decision`, or
   `linux-decision`)
   is rejected or scoped cleanly via declarative profile flags in
   `engine-build-config.yaml` (`BUILD-01`).
4. **Hard correctness, memory, and modularity boundaries:**
   - **Numerical drift (`MODEL-05`):** `<= 0.01` max probability delta and
     `<= 1e-2` centered option-logit delta against the frozen reference
     (never chaining drift across steps).
   - **Static Arena & TCB (`TCB-01`, `FORM-02`):** `0 B` Rust heap allocation
     and bounded native `libmalloc` delta during `eval_item`, verified under
     `Kani`, `Miri`, `cargo-fuzz`, and split `ASan`/`UBSan`/`TSan`; read-only
     `mmap` weights remain intact (any offline-packed weight cache must stay
     read-only `MAP_SHARED` outside `phys_footprint` and fail-safe to stock
     GGUF).
   - **Crate isolation (`MOD-01`):** `cargo xtask check-modularity` must remain
     green; optimizations may never leak backend symbols into `unpolar-core`,
     `unpolar-arena`, `unpolar-tokenizer`, or `unpolar-ffi`.
   - **Licensing & patch governance (`LIC-01`, `POL-01`, `BUILD-01`):** any
     ported code must be MIT/Apache-2.0/BSD-compatible (`LIC-01`); `ggml`
     patches stay in `POL-01`-protected `ggml.patches[]` with mandatory
     `verify_test`. Raising `max_active_patches` or admitting scoped kernel
     implementations requires an explicit owner ADR in `R4-01`.
5. **Rejected techniques keep their records:** every tested technique from the
   catalog that produces no qualifying gain (within noise threshold) or breaks
   a limit keeps its dated measurement record and appears in the R4 summary on
   `github.com/bajor/unpolar-performance` so the same dead ends are never
   re-attempted.
