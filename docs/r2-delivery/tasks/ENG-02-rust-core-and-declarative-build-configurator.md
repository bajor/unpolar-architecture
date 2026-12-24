---
type: Issue
id: "ENG-02"
trail: ENG
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-01", "FV-01"]
status: Deferred
release: R2
---
# ENG-02. Shared Rust core workspace, declarative build configurator and `BUILD-01` checks

**[design choice, 2026-12-18 UTC]** Establishes the shared Rust core workspace
and declarative `cargo xtask` build configurator in
`github.com/bajor/unpolar-inference`, producing target-specific libraries with
compile-time backend isolation and automated pre- and post-build verification
([ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
`BUILD-01`).

## Read first

- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
- [ENG-01 spike measurement record](ENG-01-ios-rust-staticlib-and-tokenizer-memory-spike.md)
- [Declarative build config example](../../specs/engine-build-config.example.yaml)
- `BUILD-01` and `PERF-08` in the [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Create the Cargo workspace in `github.com/bajor/unpolar-inference`:
   - `crates/unpolar-core` (`#![no_std]` + `extern crate alloc` under `PURE-01`:
     pure declarative decision contract, prompt rendering, option-logit readout,
     deterministic execution policy, backend & tokenizer traits; zero `std::` IO/clocks/randomness)
   - `crates/unpolar-admission` (`#![no_std]` + `extern crate alloc` under
     `PURE-01`: pure static GGUF/manifest/archive validator, zero IO/clocks/randomness)
   - `crates/ggml-sys` (**single shared** CMake/FFI build crate for all ggml
     backends, parameterized by Cargo features `cpu`, `accelerate`, `metal`,
     `cuda` so co-enabled backends like Metal+CPU or CUDA+CPU compile ggml once
     with zero duplicate `ggml_*` linker symbols; the profile backend entry
     `backend-ggml-cpu-accelerate` maps explicitly to `crates/backend-ggml-cpu`
     with `crates/ggml-sys` features `cpu` + `accelerate`, compiling CMake with
     `GGML_BLAS=ON` and `GGML_BLAS_VENDOR=Apple`)
   - `crates/unpolar-ffi` (`staticlib`/`cdylib` flat `extern "C"` C ABI +
     `cbindgen` header, `panic = "abort"`, `TrackingSystemAlloc` over
     `std::alloc::System` on iOS enforcing `0 B` Rust heap alloc during
     `eval_item` per [ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md),
     zero-panic lints, fallible `try_reserve` -> `UNPOLAR_ERR_OOM`, no heap
     allocation on error formatting, and mandatory C++ `try/catch` shims so zero
     C++ exceptions unwind across FFI)
   - `xtask/` (declarative build configurator CLI: `cargo xtask check-config`
     also validating `static_arena_and_formal_policy` and
     `contract/hardware-tcb.yaml` schema, `cargo xtask build --config <profile>`,
     `cargo xtask verify-artifact`).
2. Implement `BUILD-01` configuration and linkage verification in `xtask`:
   - **Pre-compile fail-fast checks:** reject illegal platform/backend combos
     (e.g., `ios-decision` + `backend-ggml-metal` or `backend-ggml-cuda`),
     enforce single `crates/ggml-sys` compilation per profile (no duplicate ggml
     build crates), enforce `#![no_std]` + `alloc` (`PURE-01`) on
     `crates/unpolar-core` and `crates/unpolar-admission`, enforce
     `rust_ios_embedded_profile` forbidden-crate checks (`cargo tree` must
     contain zero `tokio`, `rayon`, `jemallocator`, `mimalloc` on iOS), enforce
     `single_vocab_ownership: true`, and validate schema fields.
   - **Compile-time isolation:** invoke `cargo build --release --no-default-features`
     with only the configured backend and tokenizer features for the profile's
     target triples.
   - **Post-build linkage audit:** on Apple targets, merge `libunpolar_ffi.a` +
     `libggml*.a` via `libtool -static` with explicit `libc++` linkage into a
     checksum-pinned `UnpolarEngine.xcframework` (`.binaryTarget(url:, checksum:)`
     per [ADR-0067](../../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)
     and [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md));
     run `nm` on static `.a` slices and unstripped test-linked images against
     `forbidden_links` (must be absent) and `required_symbols` (defined `T`
     symbols that must be present — on every Apple profile with
     `backend-ggml-cpu-accelerate`, `nm` MUST confirm `ggml_backend_blas_init`
     so CMake cannot silently drop `ggml-blas`, without requiring stripped
     Release `.appex`/`.app`/XPC binaries to retain global symbols), and run
     `otool -L` (Apple linked Mach-O images: CLI binaries such as
     `macos-cpu-ref`, a test-linked image for static `xcframework` slices, and
     final `.appex`/`.app`/XPC binaries, matching R1 `PERF-08`), `dumpbin
     /dependents` (Windows), or `ldd` (Linux) against `forbidden_links` and
     `required_links` (`Accelerate` on Apple `backend-ggml-cpu-accelerate`
     profiles), verify zero duplicate `ggml_*`
     symbols, and write a digest-bound `build-envelope.json` recording profile,
     features, target triple, compiler version, artifact SHA-256, the ggml
     upstream tag and source-tree SHA-256, and any `POL-01`-protected
     `ggml.patches[]` entries (`path`, `sha256`, `upstream_pr` per
     [ADR-0084](../../adr/0084-r2a-engine-first-type-design-and-hardening.md));
     `verify-artifact` fails any unlisted ggml diff or patch SHA-256 mismatch
     (still forbidding hand-written kernels from scratch per
     [ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).
   - **Pragmatic Rust type-level design (`ENG-02a`, [ADR-0084](../../adr/0084-r2a-engine-first-type-design-and-hardening.md)):**
     `unpolar-core` and `unpolar-admission` expose validated domain newtypes
     (`Bytes`, `AlignedOffset<const ALIGN: usize>`, `TokenId`, `SeqId`,
     `FiniteProb`, `VerifiedSha256`), the `UnverifiedPlan -> verify_plan ->
     VerifiedPlan -> BoundArena<'a>` proof token, `EngineSession<'a, Idle |
     Prefilled>` with RAII `HotPathGuard`, and ADTs (`Provenance`,
     `Calibration`), implemented and verified by
     [ENG-02a](ENG-02a-rust-type-level-design-and-typestates.md) before
     [FV-02](FV-02-static-arena-verify-plan-zero-alloc-and-ffi-kani.md).
3. Update `verify_inference_contract.py` and `tools/lib/source_checks.py` in
   `unpolar-inference` and wrap `UnpolarEngine.xcframework` inside `DecisionKit`
   as a thin Swift 6 adapter:
   - Extend `check_purity` (`PURE-01`) to scan Rust sources under
     `crates/unpolar-core` and `crates/unpolar-admission` for `#![no_std]`, zero
     forbidden `std::` modules (`fs`, `net`, `time`, `env`, `process`, `thread`),
     and zero impure crates in `Cargo.toml`.
   - Keep `DecisionContract` at `dependencies: []` and allow `ModelAdmission` to
     depend only on `DecisionContract` (plus pure `#![no_std]` Rust admission
     bindings when wired), keeping product `InferencePort` and `DecisionEngine`
     contracts unchanged (`DEP-01`, `PURE-01`).
4. Extend `verify-dead-code` of
   [DEAD-R2-01](DEAD-R2-01-dead-code-verification-skill.md) to the new crates
   (gate `DEAD-01`): the `rustc` `dead_code` and `unused` lints as errors,
   unused Cargo dependencies, and allowlist entries for the `extern "C"`
   exports of `unpolar-ffi` **[assumption: tool choice unchecked]**.

## Verification and acceptance

- A seeded unused function in a crate and a seeded unused Cargo dependency
  fail `verify-dead-code` (`DEAD-01`) and pass after removal; the
  `unpolar-ffi` `extern "C"` exports are allowlisted with reasons.
- Seeded illegal configs (`ios-decision` with Metal, `ios-decision` with CUDA,
  iOS profile pulling `rayon` or `jemalloc`, `single_vocab_ownership: false` on
  iOS) fail `cargo xtask check-config` before compilation starts.
- Seeded impure Rust code in `crates/unpolar-core` or `crates/unpolar-admission`
  (removing `#![no_std]` or importing `std::fs`/`std::time`) fails
  `verify_inference_contract.py` (`PURE-01`).
- Seeded C++ exception (`std::bad_alloc`, `std::runtime_error`) thrown inside a
  test C++ FFI shim returns `UNPOLAR_ERR_OOM` / `UNPOLAR_ERR_BACKEND` across
  `extern "C"` with zero `SIGABRT` / UB.
- Seeded forbidden linkage in a test slice fails `cargo xtask verify-artifact`
  (`BUILD-01`, `PERF-08`); a seeded `ios-decision`, `macos-decision`, or
  `macos-cpu-ref` static `.a` archive missing defined `ggml_backend_blas_init`
  fails `nm` `required_symbols`, and a seeded linked Mach-O image missing
  `Accelerate` fails `otool -L` `required_links` in `cargo xtask verify-artifact`
  (`BUILD-01`).
- A seeded unlisted ggml diff or `ggml.patches[]` SHA-256 mismatch fails
  `cargo xtask verify-artifact` (BUILD-01), while a listed `POL-01`-approved
  patch entry with matching SHA-256 and `upstream_pr` passes (`ADR-0084`).
- `ios-decision`, `macos-decision`, and `macos-cpu-ref` build cleanly from
  declarative configs (linking `crates/ggml-sys` once with zero duplicate
  `ggml_*` symbols, merged via `libtool -static` into `UnpolarEngine.xcframework`)
  with matching `build-envelope.json` digests and zero regression on R1
  `DEC-01` / `MODEL-05` fixtures.
