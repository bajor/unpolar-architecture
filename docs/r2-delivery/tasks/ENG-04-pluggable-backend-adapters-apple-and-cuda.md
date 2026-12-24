---
type: Issue
id: "ENG-04"
trail: ENG
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-03", "FV-02"]
status: Deferred
release: R2
---
# ENG-04. Pluggable backend adapter crates (Apple CPU/Metal, Windows/Linux CUDA, ANE slot) and multi-OS build matrix

**[design choice, 2026-12-18 UTC]** Implements the independent,
compile-time-selectable compute backend adapter crates behind `unpolar-core`'s
backend trait and wires the declarative GitHub Actions build matrix producing
target-specific libraries for Apple and CUDA platforms
([ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[engine-build-config.example.yaml](../../specs/engine-build-config.example.yaml)).
**[user requirement, 2026-12-18 UTC]** The adapters are modular so the
engine can later be built natively for other platforms (Windows, Android,
Linux) and device classes without changing the core; a new platform adds
a profile and, at most, an adapter over an existing kernel library
([ADR-0076](../../adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)).

## Read first

- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
- [ENG-02](ENG-02-rust-core-and-declarative-build-configurator.md) and [ENG-03](ENG-03-independent-tokenizer-and-deterministic-checks.md)
- [ANE-01](ANE-01-coreml-ane-mlstate-backend.md)
- [Section 34.6 Gate G1](../../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)

## Deliver

1. Implement thin backend adapter crates selected exclusively via Cargo
   features from `engine-build-config.yaml` (existing kernels only, none of the
   project's own). All ggml adapters share **one** `crates/ggml-sys` build crate
   (parameterized by Cargo features `cpu`, `accelerate`, `metal`, `cuda`) so
   profiles enabling two ggml backends (`macos-decision`, `windows-cuda`,
   `linux-cuda`) compile CMake `ggml` exactly once with zero duplicate `ggml_*`
   linker symbols, while every C++ shim crossing `extern "C"` catches all
   exceptions (`try/catch` -> typed error codes):
   - `crates/backend-ggml-cpu`: thin adapter over `crates/ggml-sys` (`cpu` +
     `accelerate` feature for profiles naming `backend-ggml-cpu-accelerate`,
     i.e. `ios-decision`, `macos-decision`, `macos-cpu-ref`; plain `cpu` for
     Linux/Windows CPU fallback), read-only `mmap`, no ggml `CPU_REPACK` buffer
     type, zero `mlock`, single-sequence decode, Single Vocab Ownership.
     Because upstream `ggml` exposes `ggml-blas` as a separate backend rather
     than an internal flag of `ggml-cpu`, enabling the `accelerate` feature
     MUST initialize both `ggml_backend_blas_init()` (Apple Accelerate BLAS)
     and `ggml_backend_cpu_init()` and wire them together through
     `ggml_backend_sched` so large `MUL_MAT` operations dispatch to Accelerate
     BLAS instead of silently falling back to plain CPU kernels; on unload/free,
     the adapter MUST free both the BLAS and CPU backends cleanly so the
     retained ~`25.6 MiB` BLAS scratch buffer is released (meeting
     `ios_memory_gate.max_post_free_mib <= 20 MiB` on `ios-decision`).
   - `crates/backend-ggml-metal`: thin adapter over `crates/ggml-sys` (`metal`
     feature for `macos-decision` XPC service only; `compile_error!` guard if
     targeted at `ios` / `.appex`).
   - `crates/backend-ggml-cuda`: deferred to **R3** card
     [ENG-R3-01](ENG-R3-01-windows-and-linux-cuda-full-builds.md)
     ([ADR-0084](../../adr/0084-r2a-engine-first-type-design-and-hardening.md));
     the `unpolar-core` backend trait stays platform-agnostic so R3 adds CUDA
     without changing the core.
   - Independent non-ggml extension slot (documented trait contract, zero
     dependency on `crates/ggml-sys`): `crates/backend-coreml-ane` (delivered by
     `ANE-01`). The optional `backend-custom-pico` is withdrawn: the project
     writes no kernel
     ([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).
   - Every adapter links ggml's backend, not llama.cpp's model layer
     (`llama_model`, `llama_context`, `llama_vocab`), so the Rust core
     builds each model's graph itself (ADR-0075).
   - The forward graphs of both bundled defaults (`pico-t` on iOS/iPadOS,
     `basal-omni-pico` on macOS) in the Rust core, built from ggml
     operations through these adapters on pre-allocated Static Arenas validated
     by `verify_plan` (`BoundedArenaBackend`, `0 B` Rust heap alloc during
     `eval_item` via `TrackingSystemAlloc`, [FV-02](FV-02-static-arena-verify-plan-zero-alloc-and-ffi-kani.md),
     [ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md)),
     with the tokenizer of ENG-03 and the
     core's option-code readout. An operation ggml's graph API does not
     expose is recorded as a refusal, never written as a kernel.
2. Add the R2a GitHub Actions build and portability matrix driven by
   `cargo xtask` ([ADR-0084](../../adr/0084-r2a-engine-first-type-design-and-hardening.md)):
   - `macos-26`: builds and verifies `ios-decision` (`XCFramework`, zero Metal),
     `macos-decision` (`XCFramework`, Metal), and `macos-cpu-ref` (CLI/ref).
   - **Portability check (no CUDA SDK in R2a):** `ubuntu-latest` runs pure
     `cargo check --target x86_64-unknown-linux-gnu` (and optionally
     `x86_64-pc-windows-msvc` without CUDA) to prove `unpolar-core` and
     `unpolar-admission` stay portable. Full `windows-cuda` and `linux-cuda`
     builds (`windows-latest` / `ubuntu-latest` CUDA Toolkit, `dumpbin`/`ldd`)
     move to **R3** card
     [ENG-R3-01](ENG-R3-01-windows-and-linux-cuda-full-builds.md).
   Each built Apple artifact publishes its `build-envelope.json` and passes
   `BUILD-01` linkage checks (`nm`/`otool -L`).
   Each built profile has its configurations in
   [`engine-perf-matrix.example.yaml`](../../specs/engine-perf-matrix.example.yaml)
   (`required` or `optional`), which
   [PERF-R2-02](PERF-R2-02-engine-configuration-performance-matrix.md)
   turns into gate PERF-13.
3. Verify numerical parity (`MODEL-05 <= 0.01` vs `macos-cpu-ref`) across
   each built profile, plus physical `floor-ipad` (`<= 124 MiB`, `< 115 MiB`
   real-load gate) and `floor-mac` (`<= 730 MiB` XPC service) runs (`PERF-01`,
   `PERF-11`). The Rust core's `PERF-08` settings check is first required in
   ENG-05 ([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).

## Verification and acceptance

- Every configured R2a Apple profile builds independently from one declarative
  config (including multi-backend `macos-decision` linking `crates/ggml-sys`
  once with zero duplicate `ggml_*` symbols) and passes `BUILD-01`
  (`forbidden_links` empty; `nm` confirms defined `required_symbols`
  `ggml_backend_blas_init` on static `.a` archives and unstripped test-linked
  images, and `otool -L` confirms `required_links` `Accelerate` on linked
  Mach-O images for `backend-ggml-cpu-accelerate` profiles) and `TOK-02`
  (Single Vocab Ownership + 3-tier checks), while `cargo check --target
  x86_64-unknown-linux-gnu` passes with zero errors (`windows-cuda` and
  `linux-cuda` full builds defer to R3 [ENG-R3-01](ENG-R3-01-windows-and-linux-cuda-full-builds.md)).
- Runtime backend registration and cleanup: on `ios-decision` and
  `macos-cpu-ref`, `ggml_backend_sched` registers both `BLAS` (Apple Accelerate)
  and `CPU` at runtime (verified on a prefill graph so large `MUL_MAT` ops
  dispatch to `ggml-blas`), and on `macos-decision`, `ggml_backend_sched`
  registers `Metal`, `BLAS`, and `CPU` (with `BLAS` handling CPU-fallback
  `MUL_MAT` ops). Context/model unload frees the BLAS backend cleanly on all
  three profiles (and meets `ios_memory_gate.max_post_free_mib <= 20 MiB` on
  `ios-decision`).
- Attempting to compile `backend-ggml-metal` for `ios-decision` or
  `backend-ggml-cuda` for Apple fails deterministically at config check and
  compile time.
- The Rust core builds the forward graphs of both bundled defaults
  (`pico-t`, `basal-omni-pico`) from ggml operations; an operation ggml's
  graph API does not expose is recorded as a refusal with the operation's
  name, and ENG-05 does not start until both graphs build.
- Physical `floor-ipad` and `floor-mac` runs meet `PERF-01`, `PERF-11` and
  `MODEL-05` parity against `macos-cpu-ref`.
