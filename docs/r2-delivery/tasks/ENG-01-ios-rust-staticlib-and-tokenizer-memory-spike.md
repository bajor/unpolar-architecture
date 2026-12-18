---
type: Issue
id: "ENG-01"
trail: ENG
repository: github.com/bajor/unpolar-inference
depends_on: ["BYOM-01", "PERF-R2-01"]
owner_gate: true
status: Deferred
tier: Free
release: R2
---
# ENG-01. Physical iOS Safari Extension memory spike for Rust `staticlib` and Single Vocab Ownership

**[design choice, 2026-12-18 UTC; owner gate before full iOS Rust migration]**
Measures the real dirty-memory (`phys_footprint`) and stability overhead of
linking a minimal Rust `staticlib` and an independent `mmap`-backed Rust
tokenizer into the real `SafariWebExtensionHandler` on `floor-ipad`
(`iPad Air M3`) before migrating `DecisionKit` internals to the shared Rust
core ([ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[research 2026-12-18](../../research/2026-12-18-r2-modular-rust-engine-and-configurator.md)).

## Read first

- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
- [Research 2026-12-18: Rust overhead on iOS Safari Extension](../../research/2026-12-18-r2-modular-rust-engine-and-configurator.md#3-rust-memory-overhead-in-ios-safari-web-extension-180-mib-jetsam--124-mib-cap)
- [Section 29.4 Memory ledger](../../29-device-performance.md#294-memory-ledger-and-weight-mapping) and [Section 29.8 Validation protocol](../../29-device-performance.md#298-validation-protocol-and-pass-or-fail)
- [M-2026-12-09 Safari handler baseline](../../measurements/2026-12-09-review-measurements/index.md)

## Deliver

1. Build a minimal Rust `staticlib` (`aarch64-apple-ios`) under the iOS embedded
   profile of
   [`engine-build-config.example.yaml`](../../specs/engine-build-config.example.yaml):
   - `#[global_allocator] static GLOBAL: std::alloc::System = std::alloc::System;`
   - `opt-level = "s"`, `lto = true`, `codegen-units = 1`, `strip = true`
   - `#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic)]`,
     fallible `try_reserve` allocations, zero `tokio`/`rayon`/`jemalloc`/`mimalloc`/JSON-DOM vocab crates.
2. Link the Rust `staticlib` + prototype `mmap`-backed BPE tokenizer into the
   `bench/` `SafariWebExtensionHandler` harness and run two measurements on
   physical `floor-ipad` (`iPad Air M3`, three fresh processes each, section 29.8):
   - **Case A (baseline delta):** Rust `staticlib` linked alongside existing
     `llama.cpp` `pico-t` decode without removing `llama_vocab`.
   - **Case B (Single Vocab Ownership):** `unpolar-tokenizer` owns the `mmap`
     vocabulary and `llama.cpp` skips allocating `llama_vocab` (`14.02 MiB`
     baseline), verifying bit-identical token IDs (`TOK-01`) and logits
     (`MODEL-05`, `DEC-03`).
3. Verify fail-open FFI resilience: seeded null pointers, malformed UTF-8,
   oversized inputs (`> 2,400 B`), and simulated allocation errors return typed
   errors to Swift with zero `SIGABRT`.
4. Record a dated measurement record in `unpolar-inference/docs/measurements/`
   with `ledger_phys_footprint_peak` (MiB), `cap_headroom_mib`, `jetsam_headroom_mib`,
   binary size delta, and post-free footprint, and obtain explicit owner approval
   before `ENG-02` begins.

## Verification and acceptance

- **Case A** `delta_peak_mib <= +2.0 MiB` vs the R1 `floor-ipad` handler baseline.
- **Case B (Single Vocab Ownership)** achieves `delta_peak_mib <= 0.0 MiB`
  (net reduction or neutral footprint vs `llama_vocab`) and stays strictly
  `<= 124 MiB` (`< 115 MiB` real-load gate), with post-free footprint `<= 20 MiB`.
- Zero `Metal` symbols (`nm` / `otool -L`) and zero `SIGABRT` across negative FFI cases.
- If the spike exceeds budget on physical hardware, stop and present evidence to
  the owner rather than proceeding to `ENG-02`.
