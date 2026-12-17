---
type: Issue
id: "PE-10"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-08", "PE-16"]
status: Deferred
tier: Free
release: R2
---
# PE-10. Metal backend for macOS

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. Native MSL, starting from existing open-source kernels
**[user requirement, 2026-12-17 UTC]**: the owner asked whether the
backend can start from llama.cpp's Metal kernels and, if it can, to keep
that ([backends §10](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/backends.md#10-where-the-metal-kernels-start)).

## Read first

- [Engine backends §10](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/backends.md#10-where-the-metal-kernels-start),
  the kernel sources and their licences

- [Section 37.4](../../37-portable-inference-engine.md#374-type-level-design)
- [Section 30.4](../../30-inference-placement.md#304-macos-profile-macos-decision)
- PERF-01 and PERF-08 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The `metal` backend in `engine/crates/backends/metal/` for the macOS
   build target only, implementing the backend contract of PE-16: MSL
   kernels in its `kernels/`, command passes as typestate, and
   compile-time layout checks of shared argument structs.
2. Metal validation in the merge workflow, and agreement with the CPU
   reference build (PERF-01).
3. Kernels started from the sources of backends §10, each file with its
   upstream path, tag or commit, and licence notice: the Q8_0
   matrix-vector and matrix-matrix kernels of llama.cpp `b12110` (MIT),
   with ggml's argument structs replaced by the plan's; the chunked Gated
   DeltaNet prefill kernel of MLX (MIT), instantiated for `pico-t`'s 16
   heads of 128; the host side modelled on `candle-metal-kernels`
   (MIT OR Apache-2.0). No file from a repository without a licence file.
4. A `floor-mac` record that compares the chunked Gated DeltaNet kernel
   with llama.cpp's token-by-token one, on the same fixtures.

## Open decisions parked here

**[user requirement, 2026-12-17 UTC]** Still open after the owner's iPad
review of 2026-12-17; the owner asked to park unanswered questions on the
cards they block. The step a question affects does not start before the
owner answers it in the engine's
[open questions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions),
where its proposed default stands.

- **Q6.** May a minimal Metal path on iOS be measured (memory and speed, a few kernels)? PERF-08 forbids Metal in iOS builds until a measurement and the owner change it.

## Verification and acceptance

Differential tests against `CpuRef` and MODEL-05 pass, Metal validation
reports no error, and a `floor-mac` record states M1 to M3. The iOS build
targets still link no Metal.
