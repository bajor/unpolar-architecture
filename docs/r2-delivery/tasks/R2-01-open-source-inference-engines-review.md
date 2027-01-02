---
type: Issue
id: "R2-01"
trail: R2-RES
release: R2
repository: github.com/bajor/unpolar-architecture
depends_on: ["065a"]
owner_gate: false
status: Deferred
---
# R2-01. Review `open-source-inference-engines` for `pico-t`, iOS CPU, and macOS Metal

**[user requirement, 2027-01-01 UTC; [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
Research report only — **zero changes to product or engine code**. Audit
[`github.com/bajor/open-source-inference-engines`](https://github.com/bajor/open-source-inference-engines)
(`analyses/unpolar.toml`, `analyses/*.md`, and the published `unpolar/` view at
<https://bajor.github.io/open-source-inference-engines/unpolar/>) to identify
which concrete optimization techniques fit `unpolar`'s exact workload: batch-1
short prefill (`150–600` EN/PL tokens, `0` generated tokens, `2–5` option
logits) through `pico-t` (24 layers: 18 Gated DeltaNet + 6 attention, `Q8_0` or
R1-qualified `Q4_K_M`) on **iOS/iPadOS ARM64 CPU** (within the `124 MiB` cap /
`< 115 MiB` real-load gate, Metal unlinked) and **macOS Metal** (`basal-omni-pico`).

## Read first

- [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
- [Section 34: Inference optimization program](../../34-inference-optimization.md)
- [M-2026-12-09](../../measurements/2026-12-09-review-measurements/index.md):
  starting iPad Air M3 handler measurements (`967.08 ms` prefill, `192.51 ms`
  per question, `107.89 MiB` peak) and Mac M4 Metal (`337.1 ms`, `224.9 MiB`)
- `github.com/bajor/open-source-inference-engines` (`analyses/unpolar.toml`,
  `analyses/*.md`, and `site/` / `unpolar/`)

## Where we test (`homelab` vs Apple device)

- **`homelab` (`linux-opt-host`, AMD Ryzen 5 2600X `x86_64` `AVX2`/`FMA` + RTX
  2060):** clone/inspect `open-source-inference-engines` and run any static
  catalog parsing or link verification scripts. Zero runtime benchmarks needed
  here.
- **Apple device (`floor-mobile` / `floor-mac`):** none required for this
  literature/code review card (runtime measurements live in `O01`–`O04`, `O13`,
  and R3 experiments).

## Deliver

Write a dated research report under `docs/research/` covering:

1. **Pinned catalog snapshot:** exact `git` commit SHA of
   `github.com/bajor/open-source-inference-engines` reviewed, plus count of
   engines and techniques inspected.
2. **Applicable techniques table (Apple CPU + macOS Metal only):** for every
   candidate technique applicable to `pico-t` on iOS/iPadOS CPU or macOS Metal,
   record:
   - engine name, technique heading (`T<n>`), direct link to the analysis
     section in `open-source-inference-engines`, and pinned upstream commit
     SHA(s);
   - target layer/bottleneck (Q8_0/Q4 GEMM & `25.6 MiB` BLAS scratch, 18-layer
     Gated DeltaNet prefill, 6-layer attention, memory footprint / arena /
     `mmap` page-ins, threading / P-core scheduling, macOS Metal kernels /
     shader cache);
   - whether it requires a custom Rust engine or can be implemented as an
     upstreamable patch to `llama.cpp` / `ggml`;
   - expected memory impact against the `124 MiB` iOS cap and numerical drift
     risk against `MODEL-05` (`<= 0.01`);
   - what can be checked on `homelab` (`x86_64` `AVX2`/`FMA`, correctness,
     allocations, microbenchmarks) vs what requires physical Apple hardware
     (ARM `dotprod`/`i8mm`/`sme`, Apple Accelerate/AMX, Apple Metal, iOS
     Jetsam).
3. **Explicitly rejected techniques (with reasons):** autoregressive
   decode-only techniques (`0` generated tokens), MoE (`ADR-0082`), full heap
   weight repacking (`CPU_REPACK` breaching `124 MiB`), non-Apple GPU/NPU
   paths (`CUDA`, `Vulkan`, `OpenCL`, `Hexagon`, `WebGPU`), and techniques
   likely to breach `MODEL-05 <= 0.01`.

## Acceptance

- Report committed in `docs/research/` with pinned
  `open-source-inference-engines` commit SHA, exact analysis links, and
  upstream commit SHAs for every cited technique.
- Every numerical estimate tagged **[measured]**, **[computed]**, or
  **[assumption]**.
- Zero changes to product code, engine code, or R1 cards.
- `verify_architecture.py all` passes with 0 errors.
