---
type: Issue
id: "ENG-02"
trail: ENG
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-01"]
status: Deferred
tier: Free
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
   - `crates/unpolar-core` (pure declarative decision contract, prompt rendering,
     option-logit readout, deterministic execution policy, backend & tokenizer traits)
   - `crates/unpolar-admission` (pure static GGUF/manifest/archive validator,
     zero IO/clocks/randomness)
   - `crates/unpolar-ffi` (`staticlib`/`cdylib` C ABI + `cbindgen` header,
     fail-open error mapping, `std::alloc::System` on iOS, zero-panic lints)
   - `xtask/` (declarative build configurator CLI: `cargo xtask check-config`,
     `cargo xtask build --config <profile>`, `cargo xtask verify-artifact`).
2. Implement `BUILD-01` configuration and linkage verification in `xtask`:
   - **Pre-compile fail-fast checks:** reject illegal platform/backend combos
     (e.g., `ios-decision` + `backend-ggml-metal` or `backend-ggml-cuda`),
     enforce `rust_ios_embedded_profile` forbidden-crate checks (`cargo tree`
     must contain zero `tokio`, `rayon`, `jemallocator`, `mimalloc` on iOS),
     enforce `single_vocab_ownership: true`, and validate schema fields.
   - **Compile-time isolation:** invoke `cargo build --release --no-default-features`
     with only the configured backend and tokenizer features for the profile's
     target triples.
   - **Post-build linkage audit:** run `nm` + `otool -L` (Apple), `dumpbin /dependents`
     (Windows), or `ldd` + `nm` (Linux) against `forbidden_links`, then write a
     digest-bound `build-envelope.json` recording profile, features, target triple,
     compiler version, artifact SHA-256, and the ggml upstream tag and source-tree
     SHA-256; `verify-artifact` fails a ggml tree that differs from the pinned
     one (seeded patched tree), until the owner decides whether a patch inside
     an existing kernel is allowed ([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).
3. Wrap the Apple `XCFramework` inside `DecisionKit` as a thin Swift 6 adapter
   so product `InferencePort` and `DecisionEngine` contracts remain unchanged
   (`DEP-01`, `PURE-01`).

## Verification and acceptance

- Seeded illegal configs (`ios-decision` with Metal, `ios-decision` with CUDA,
  iOS profile pulling `rayon` or `jemalloc`, `single_vocab_ownership: false` on
  iOS) fail `cargo xtask check-config` before compilation starts.
- Seeded forbidden linkage in a test slice fails `cargo xtask verify-artifact`
  (`BUILD-01`, `PERF-08`).
- A seeded ggml tree that differs from `ggml.source_sha256` fails
  `cargo xtask verify-artifact` (BUILD-01).
- `ios-decision`, `macos-decision`, and `macos-cpu-ref` build cleanly from
  declarative configs with matching `build-envelope.json` digests and zero
  regression on R1 `DEC-01` / `MODEL-05` fixtures.
