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
behind the Linux supervisor/OSIE prep (`R4-00a` -> `R4-00b`) and the hard owner
catalog & profiling gate
[`R4-01`](r2-delivery/tasks/R4-01-r4-engine-optimization-catalog-and-profiling-gate.md)
([ADR-0094](adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)).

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
- **Open queue completed in `R4-00b` before `R4-01` freezes:** at `8f4d729`,
  `analyses/README.md` still has `88` unchecked entries (`[ ]`). Card
  [`R4-00b`](r2-delivery/tasks/R4-00b-r4-osie-pre-triage-and-parallel-analysis-completion.md)
  first pre-triages all `88` entries (skipping excluded JS/WASM browser-only
  targets and thin API/UI wrappers with zero custom runtime) and then runs
  `N = 4` parallel analysis tracks on `linux-opt-host` via `next-ticket-r4` to
  finish every remaining relevant engine (`PowerServe`, `InferLLM`,
  `quant.cpp`, `TinyChatEngine`, `MLX Swift LM`, `ANEMLL`, `SIE`, `mistral.rs`,
  `FastLLM`, `torchchat`, `PMetal`, `Z-Ant`, etc.) and update
  `analyses/unpolar.toml` before `R4-01` filters strictly for `unpolar`.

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

| Card | Trail | Workstream & target platforms | Representative catalog techniques (`open-source-inference-engines` `8f4d729`+) | Primary metrics targeted |
|---|---|---|---|---|
| [`R4-00a`](r2-delivery/tasks/R4-00a-r4-linux-multitrack-supervisor-and-host-provisioning.md) | `R4-CORE` | **Linux multi-track supervisor (`next-ticket-r4`) & host provisioning** (`linux-opt-host`) | Local Linux equivalent of `next-ticket-r1`, `sccache`, `bench-lock` (with sibling compile pause), `formal-lock = 2`, `vulkan-lock = 1`, `frontier-merge-lock = 1`, Linear sync + commit/push/merge onto `opt/linux-frontier` | Parallel throughput, zero bench contention |
| [`R4-00b`](r2-delivery/tasks/R4-00b-r4-osie-pre-triage-and-parallel-analysis-completion.md) | `R4-CORE` | **OSIE pre-triage & `N = 4` parallel analysis completion** (`open-source-inference-engines`) | Pre-triage `88` unchecked entries (skip thin wrappers & JS/WASM browser-only), analyze all remaining relevant engines in `4` parallel worktrees, update `analyses/unpolar.toml` with 40-char SHAs | Complete verified candidate pool |
| [`R4-01`](r2-delivery/tasks/R4-01-r4-engine-optimization-catalog-and-profiling-gate.md) | `R4-CORE` | **Catalog freeze, `unpolar` filtering, post-R3 profiling & `OPT-01` gate** (owner gate) | Full `analyses/unpolar.toml` audit (`R4-00b` SHA), strict `unpolar`-chance filter, atomic `OPT-R4-<nnn>` trial queue with disjoint crate tags (`N = 3`), post-R3 `PhaseTimingsUs` + `linux-opt-host` screening baseline, `ggml.patches[]` policy | Baseline M1–M6, predicted gain ranking |
| [`R4-02`](r2-delivery/tasks/R4-02-r4-cpu-quantized-gemm-panel-dequant-and-isa-dispatch.md) | `R4-CORE` | **CPU Quantized GEMM, panel dequantization & multi-ISA dispatch** (`iOS` & `Android` ARM64, `Windows`/`Linux` x86_64) | Panel/sliced dequantization (`ExLlamaV2 T5`, `ExLlamaV3 T6`); direct int8 Q8_0×Q8_0 / dynamic activation quantization (`llama.cpp T1/T13/T14/T16`, `MNN T1`, `ExecuTorch T2`, `LiteRT-LM T21`); on-the-fly tile repacking & `iqk_mul_mat` (`ik_llama.cpp T1/T3/T36`); runtime ISA dispatch (`Cactus T17`, `MNN T7`); read-only `MAP_SHARED` packed weight cache (`MNN T16`, `ExecuTorch T14`, `LiteRT-LM T7`) | M1 (prefill ms), M2 (removing `25.6 MiB` F32 scratch), M3 (`<= 0.01`) |
| [`R4-03`](r2-delivery/tasks/R4-03-r4-gated-deltanet-prefill-and-cpu-operator-fusions.md) | `R4-CORE` | **18-layer Gated DeltaNet CPU prefill & operator fusions** (`iOS` & `Android` ARM64, `Windows`/`Linux` CPU) | Two-pass & register-resident fused GDN recurrence (`ik_llama.cpp T11`, `MNN T10`, `mllm T7`, `uzu T20`, `CTranslate2 T29`); chunked WY/UT & FLA GDN prefill (`ChatLLM.cpp T2`, `Crane T2`, `ExecuTorch T9`, `uzu T5`, `ExLlamaV3 T15`, `llama.cpp T43`); streaming `conv1d` & GDN/norm/residual/FFN fusions (`ExLlamaV3 T17/T18`, `uzu T21/T47`, `candle-vllm T16/T29`, `MLC LLM T16/T17`, `ik_llama.cpp T8`, `llama.cpp T21/T45/T47/T48`); tiled CPU FlashAttention (`llama.cpp T33`, `ik_llama.cpp T6`, `MNN T8`) | M1 (prefill + per-question ms across 18 GDN + 6 attn layers), M6 op share |
| [`R4-04`](r2-delivery/tasks/R4-04-r4-memory-footprint-zero-init-kv-and-state-compression.md) | `R4-CORE` | **Memory footprint, zero-init elimination, compressed KV/GDN state & Static Arena** (`iOS` primary, `Android`/desktop RSS) | Zero-init (`memset`) elimination on graph metadata, KV & scratch + in-place view reuse (`llama.cpp T6` #34030, `T11` #32043, `crabml T5`, `LiteRT-LM T19`, `uzu T42/T17`, `ExecuTorch T17/T29`); `n_outputs_max = 1` & tight logit reservation (`llama.cpp T8`, `ExecuTorch T8`, `Cactus T10`, `MLC LLM T6/T8`, `uzu T18`, `LiteRT-LM T31`); drift-bounded KV quantization & FP16 GDN/conv state (`MNN T9/T11`, `ChatLLM.cpp T5/T7`, `ExLlamaV3 T10/T16`, `ExLlamaV2 T11`, `Betelgeuse T13`, `ik_llama.cpp T13`, `dotLLM T14`, `ExecuTorch T23`, `uzu T13`, `MLC LLM T19`); 1-question `n_seq_max = 1` / partial snapshot trade-off (`llama.cpp T44`, `MLC LLM T30`, `LiteRT-LM T11`) | M2 (`phys_footprint`, `cap_headroom_mib`, `TCB-01`), M3 (`<= 0.01`), M1 (`n_ubatch` headroom) |
| [`R4-05`](r2-delivery/tasks/R4-05-r4-threadpool-pcore-prefix-reuse-and-cold-start-prefetch.md) | `R4-CORE` | **Threadpool P-core scheduling, 37-token prefix reuse & cold-start prefetch/warmup** (all OSes) | Persistent P-core-only threadpool, spin/pause power saving, grain threshold & `userInteractive` QoS (`CTranslate2 T8`, `llama.cpp T17` #32378, `ExecuTorch T10/T11`, `MLC LLM T27`); 37-token system prefix reuse (`SystemPrefix3Slot` on desktop & headroom-gated mobile study: `llama.cpp T34`, `CTranslate2 T17`, `ExLlamaV2 T9`, `ExLlamaV3 T19`, `candle-vllm T18`, `Cactus T15/T16`, `uzu T24`, `MLC LLM T60`); selective `madvise(MADV_WILLNEED)` / `F_RDADVISE`, startup warmup & artifact cache (`llama.cpp T5/T12`, `ExecuTorch T13/T31`, `LiteRT-LM T5`) | M1 (cold + warm item ms), M5 (battery/thermal), `cold_to_warm_ratio`, `ru_majflt` |
| [`R4-06`](r2-delivery/tasks/R4-06-r4-macos-metal-gdn-fusions-and-command-pipelining.md) | `R4-BACKENDS` | **macOS Apple Metal backend optimizations** (`macos-decision`: Safari XPC + Chrome/Firefox `unpolar-host`) | Fused/chunked GDN & `SSM_CONV+SiLU` on Metal (`llama.cpp T46/T53/T58`, `MNN T19`, `uzu T5/T22`, `Crane T2`); async command buffers / `commitAndContinue`, concurrent dispatches & shader pipeline precompilation at load (`llama.cpp T50/T51/T52/T56`, `ExecuTorch T41`); Metal Q8_0 GEMM, Split-K & causal-triangle FlashAttention skipping (`MNN T17/T18`, `uzu T6/T33`); FP32 accumulation guarding `0.01` parity vs `macos-cpu-ref` (`MLC LLM T52`) | M1 (3- and 9-question Mac ms), `model_load_cold_ms`, `wired_memory_delta_mib`, M3 |
| [`R4-07`](r2-delivery/tasks/R4-07-r4-windows-linux-vulkan-pipeline-cache-and-coopmat.md) | `R4-BACKENDS` | **Windows 11 x64 & Linux x86_64 Vulkan backend optimizations** (`floor-windows`, `floor-linux`) | Persistent on-disk Vulkan pipeline cache, push constants, timeline semaphores & reduced host barriers/copies (`llama.cpp T59`, `ExecuTorch T47`, `uzu T59`, `crabml T15`, `MNN T21`); Vulkan `coopmat1`/`coopmat2` & W8A8/int8 GEMM + FlashAttention (`llama.cpp T60`, `MNN T21`) | M1 (Windows/Linux iGPU & dGPU ms), cold first-item ms, M2 RSS, M3 (`<= 0.01`) |
| [`R4-07b`](r2-delivery/tasks/R4-07b-r4-apple-perf13-frontier-promotion-and-three-repo-docs.md) | `R4-CORE` | **Authoritative multi-OS physical `PERF-13` promotion (`Apple`, `Linux`, `Windows`, `Android`), bisect & 3-repo docs** (owner gate) | Local physical qualification of `opt/linux-frontier` on `floor-mobile` (`iPad Air M3`), `floor-mac` (`Mac16,12`), `floor-linux` (no-dGPU), `floor-windows` (Win 11), and `floor-android` (`arm64` CPU if admitted), automated `git bisect` for cross-OS regressions, `main` merge, 3-repo doc parity | Full M1–M6 across all 4 OS families, `TCB-01`, `078p` `< 115 MiB` |
| [`R4-08`](r2-delivery/tasks/R4-08-r4-engine-optimization-release-signoff-and-r5-unlock.md) | `R4-CORE` | **R4 release sign-off, cross-platform `PERF-13` qualification & R5 unlock** (owner gate) | Integrated engine cutover in `unpolar`, full multi-OS `PERF-13` + `OPT-01` audit (Apple, Windows, Linux, and Android if admitted), adopted/rejected ledger publication on `unpolar-performance`, owner distribution sign-off, R5 unlock | Full M1–M6 across all admitted R1–R4 floor devices |

```text
Legend: --> must finish before; [ ] R4 backlog card.

[R3-05] (R3 Chrome + Firefox release closed)
   |
   v
[R4-00a] (Linux supervisor next-ticket-r4 & Ryzen 2600X / RTX 2060 locks)
   |
   v
[R4-00b] (OSIE pre-triage & N=4 parallel completion of relevant engines)
   |
   v
[R4-01] (HARD R4 CATALOG & PROFILING GATE, owner_gate: true)
   |
   +--> [R4-02] CPU GEMM, panel dequant & ISA dispatch  \
   +--> [R4-03] 18-layer Gated DeltaNet CPU prefill     | N=3 Linux tracks
   +--> [R4-04] Memory footprint, zero-init, KV/GDN     | -> opt/linux-frontier
   +--> [R4-05] P-core threadpool, prefix & prefetch    | (bench-lock = 1)
   +--> [R4-07] Win/Linux Vulkan cache & coopmat        /
   +--> [R4-06] macOS Metal GDN & command pipelining (local floor-mac)
   |
   +----------------------------------------------------+
                                                        v
                                                     [R4-07b] (Multi-OS PERF-13
                                                               Apple+Lin+Win+And
                                                               frontier->main,
                                                               bisect & 3-repo
                                                               docs, owner)
                                                        |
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

## 38.4 Linux multi-track optimization server & track sizing (`linux-opt-host`)

**[user requirement, 2026-12-27 UTC; [ADR-0094](adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)]**
R4 parallel analysis and candidate optimization runs execute locally on the
owner's dedicated Linux screening server (`linux-opt-host`,
`role: screening_host_never_deciding` — distinct from no-dGPU `floor-linux`
laptop in section 37, with zero self-hosted GitHub Actions runners per
[ADR-0092](adr/0092-local-only-device-testing-and-withdraw-self-hosted-runners.md)),
controlled by the local Linux supervisor `next-ticket-r4` (`R4-00a`, Linux
counterpart of macOS `next-ticket-r1`) under [`opt-trial-guard.example.yaml`](specs/opt-trial-guard.example.yaml):

| Hardware component | Specification | Engineering constraint for parallelism |
|---|---|---|
| CPU | AMD Ryzen 5 2600X (`6C / 12T`, Zen+, `2 × 3`-core CCX, AVX2/FMA, `16 MiB` L3) | Cap `CARGO_BUILD_JOBS=3` (`2` while formal active); pin CPU benchmarks dynamically via sysfs `thread_siblings_list` (with single-CCX option) under exclusive `bench-lock` |
| Motherboard | MSI B450 Tomahawk (`MS-7C02`) | PCIe 3.0 x4 NVMe + AM4 single-socket |
| RAM | `32 GiB` DDR4-2666 (`4 × 8 GiB`, `~30.5 GiB` usable) | Reserve `~4 GiB` OS/supervisor; `formal-lock = 2` with `MemoryMax=10G` cgroup + `>= 10 GiB` free-RAM admission check; DDR4-2666 bandwidth is the CPU GEMM/GDN bottleneck -> cooperatively pause sibling compile jobs during benchmarks (never `SIGSTOP`ing active `Kani`/`TSan`) |
| GPU | NVIDIA RTX 2060 (`6 GiB` VRAM, Turing TU106, Vulkan 1.3 `coopmat1`) | Exclusive `vulkan-lock = 1`, `< 4.5 GiB` VRAM cap (`basal-omni-pico Q8_0 < 1 GiB`); CUDA stays in R6 `ENG-R6-01` |
| Storage | Crucial P3 Plus `4 TB` NVMe | Ample room for `4`+ isolated `git worktree`s + cloned OSIE repos; share `sccache` + `CARGO_HOME` to minimize QLC writes |

Workload-aware track concurrency (strict lock order `frontier-merge-lock ->
formal-lock -> bench-lock -> vulkan-lock`):
- **`R4-00b` (OSIE analysis):** **`N = 4`** concurrent agent tracks (`~1–1.5 GiB`
  RAM/track, LLM I/O bound) in `4` isolated worktrees of
  `open-source-inference-engines`, serialized by `git-merge-lock = 1`.
- **`R4-02`..`R4-05`, `R4-07` (optimization trials):** **`N = 3`** steady-state
  concurrent tracks (disjoint crate ownership), automatically stepping down to
  **`N = 2`** if available RAM `< 8 GiB` or swap `> 1 GiB`; heavy
  `Kani`/`TSan`/`ASan` bounded by `formal-lock = 2` (`MemoryMax=10G` per slot +
  `>= 10 GiB` free-RAM admission); all benchmarks strictly serialized behind
  exclusive `bench-lock = 1` (cooperatively pausing sibling compile jobs + `±5%`
  thermal canary) and `vulkan-lock = 1`. Rejected trial records are archived
  append-only under `docs/measurements/rejected/` on `opt/linux-frontier` (or
  `opt/rejected-trials`) before worktree cleanup.
- **`R4-06` (Metal) & `R4-07b` (multi-OS promotion):** `R4-06` Metal branches
  (`opt/metal-*`) run locally on `floor-mac` and join promotion directly in
  `R4-07b`; `R4-07b` qualifies across local physical `floor-mac` +
  `floor-mobile` (Apple), `floor-linux` (no-dGPU Linux), `floor-windows`
  (Windows 11 x64), and `floor-android` (`arm64` CPU when admitted by `R3-05`),
  `N = 1` per device under `tools/device-lock`.

## 38.5 Two-stage frontier promotion (`opt/linux-frontier -> main`) and 3-repo documentation

1. **Stage 1 (`opt/linux-frontier`):** passing Linux trials (`OPT-GUARD-01`
   Tiers 1–4 green, Pareto improvement beyond noise band on Linux CPU/Vulkan,
   zero Linux EN/PL regressions, `MODEL-05` + `MOD-01` + `FORM-01` + `FORM-02`
   green) are auto-merged by `next-ticket-r4` onto `opt/linux-frontier` under
   `frontier-merge-lock = 1` (rebasing and re-verifying if another track moved
   `opt/linux-frontier` first) with Linear sync + git push (triggering CI on
   `opt/**`).
2. **Stage 2 (`R4-07b` on `promote/r4-<YYYY-MM-DD>` -> `main`):**
   `opt/linux-frontier` (together with `R4-06` Metal branches) is promoted on a
   dedicated owner promotion branch `promote/r4-<YYYY-MM-DD>` (outside `opt/*`
   so any owner-approved `POL-01` profile-scoping flag in
   `engine-build-config.yaml` is permitted) to `unpolar-inference` `main`
   strictly after authoritative local physical `PERF-13` + `TCB-01` +
   `MODEL-05` + `FORM-01` + `FORM-02` qualification across **all four shipped
   OS families** admitted by `R3-05` — **Apple** (`floor-mobile` including
   iOS-only `078p` `< 115 MiB` real-load + `floor-mac`), **Linux**
   (`floor-linux` no-dGPU laptop), **Windows 11 x64** (`floor-windows` no-dGPU
   laptop), and **Android arm64** (`floor-android` `arm64` CPU when admitted by
   `R3-05`). Any win from the Ryzen 2600X / RTX 2060 screening server that
   regresses any of these OSes or languages is isolated by automated
   `git bisect` into an owner-approved `engine-build-config.yaml` profile flag
   or dropped with a dated rejection record.
3. **Mandatory 3-repo documentation for every merged optimization:**
   - `github.com/bajor/unpolar-inference`: dated record in `docs/measurements/`,
     `HIST-01` entry, regenerated `HIST-02` SVG charts, and `ARCH-SYNC-01` when
     topology/kernels change;
   - `github.com/bajor/unpolar-architecture`: updated adopted/rejected catalog
     status in this chapter and any changed limits/ADRs;
   - `github.com/bajor/unpolar-performance`: refreshed limits, `raporty.html`,
     `postep.html`, and `silnik-r2.html` via `refresh-limits` +
     `bro-visual-review` (`make build && make check`, pushed to `main`).
