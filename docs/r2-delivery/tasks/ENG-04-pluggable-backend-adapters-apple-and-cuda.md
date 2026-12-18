---
type: Issue
id: "ENG-04"
trail: ENG
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-03"]
status: Deferred
tier: Free
release: R2
---
# ENG-04. Pluggable backend adapter crates (Apple CPU/Metal, Windows/Linux CUDA, ANE slot) and multi-OS build matrix

**[design choice, 2026-12-18 UTC]** Implements the independent,
compile-time-selectable compute backend adapter crates behind `unpolar-core`'s
backend trait and wires the declarative GitHub Actions build matrix producing
target-specific libraries for Apple and CUDA platforms
([ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[engine-build-config.example.yaml](../../specs/engine-build-config.example.yaml)).

## Read first

- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
- [ENG-02](ENG-02-rust-core-and-declarative-build-configurator.md) and [ENG-03](ENG-03-independent-tokenizer-and-deterministic-checks.md)
- [ANE-01](ANE-01-coreml-ane-mlstate-backend.md) and [DTI-02](DTI-02-deterministic-engine.md)
- [Section 34.6 Gate G1](../../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)

## Deliver

1. Implement independent backend adapter crates selected exclusively via Cargo
   features from `engine-build-config.yaml` (zero custom kernels from scratch):
   - `crates/backend-ggml-cpu`: CPU + Apple Accelerate BLAS (`ios-decision`,
     `macos-cpu-ref`, Linux/Windows CPU fallback), read-only `mmap`,
     `use_extra_bufts = false`, zero `mlock`, single-sequence decode, Single
     Vocab Ownership.
   - `crates/backend-ggml-metal`: Apple Silicon Metal (`macos-decision` XPC
     service only; compile-error guard if targeted at `ios` / `.appex`).
   - `crates/backend-ggml-cuda`: NVIDIA CUDA adapter (`windows-cuda` and
     `linux-cuda` targets, configurable `cuda_archs`).
   - Extension slots (documented trait contract, zero mandatory dependency):
     `crates/backend-coreml-ane` (delivered by `ANE-01`) and optional
     `crates/backend-custom-pico` (added only if Gate G1 `O09` adopts Branch B).
2. Add the multi-OS GitHub Actions build matrix driven by `cargo xtask`:
   - `macos-26`: builds and verifies `ios-decision` (`XCFramework`, zero Metal),
     `macos-decision` (`XCFramework`, Metal), and `macos-cpu-ref` (CLI/ref).
   - `windows-latest`: builds and verifies `windows-cuda` (`.dll`, `.lib`, `.h`, CLI).
   - `ubuntu-latest`: builds and verifies `linux-cuda` (`.so`, `.a`, `.h`, CLI).
   Each artifact publishes its `build-envelope.json` and passes `BUILD-01`
   linkage checks (`nm`/`otool -L`/`dumpbin`/`ldd`).
3. Verify numerical parity (`MODEL-05 <= 0.01` vs `macos-cpu-ref`) and
   same-device repeatability (`DEC-03`) across each built profile, plus physical
   `floor-ipad` (`<= 124 MiB`, `< 115 MiB` real-load gate) and `floor-mac`
   (`<= 730 MiB` XPC service) runs (`PERF-01`, `PERF-08`, `PERF-11`).

## Verification and acceptance

- Every configured profile builds independently from one declarative config and
  passes `BUILD-01` (`forbidden_links` empty) and `TOK-02` (Single Vocab
  Ownership + 3-tier checks).
- Attempting to compile `backend-ggml-metal` for `ios-decision` or
  `backend-ggml-cuda` for Apple fails deterministically at config check and
  compile time.
- Physical `floor-ipad` and `floor-mac` runs meet `PERF-01`, `PERF-02`,
  `PERF-08`, `MODEL-05`, and `DEC-03`; CUDA profiles pass host/GPU `MODEL-05`
  and `TOK-02` verification.
