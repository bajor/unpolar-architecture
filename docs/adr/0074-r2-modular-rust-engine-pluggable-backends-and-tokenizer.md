---
type: ADR
status: Proposed
amends: "ADR-0037 (R2 modular Rust core, pluggable backend adapters, independent tokenizer with Single Vocab Ownership and declarative build configurator behind DecisionEngine; R1 unchanged), ADR-0055 (reframes the DSS AI Edition June 2027 talk narrative around the modular on-device inference engine and scopes unpolar-performance to track R1 optimizations and R2 modular configurations while keeping R1 inference-only), ADR-0071 (extends R2 BYOM-01 engine architecture with pluggable backend adapters, 3-tier deterministic tokenizer verification and declarative target builds)"
amended_by: "0075 (R2 ships before the talk; llama.cpp is removed in R2 by ENG-05; no kernel of the project's own, so backend-custom-pico is withdrawn)"
---
# ADR-0074: R2 modular Rust inference core, pluggable backend adapters, single-ownership tokenizer, and declarative build configurator

**Amended on 2026-12-18 UTC by
[ADR-0075](0075-r2-before-the-talk-and-one-rust-engine.md):** R2 ships
before the June 2027 talk, and this engine is the talk's subject. The Rust
core is the project's own engine on existing kernels: it links ggml's
backends, not llama.cpp's model layer, and card ENG-05 removes llama.cpp and
`BasalRuntime` in R2. The project writes no kernel, so `backend-custom-pico`
is withdrawn and Gate G1 is decided. Without `llama_vocab`, Single Vocab
Ownership holds by construction.

## Context

**[user requirement, 2026-12-18 UTC; design choice where marked]**
R1 ships `DecisionKit` in Swift 6 over source-built `llama.cpp b12110` XCFrameworks
for iOS/iPadOS (`GGML_METAL=OFF` + Accelerate BLAS) and macOS (`GGML_METAL=ON` in
the persistent XPC service), strictly for bundled `basal` defaults until the
June 2027 talk ([ADR-0037](0037-inference-repository.md),
[ADR-0055](0055-inference-only-until-dss-2027.md),
[ADR-0072](0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)).

For R2 (after the talk and `BYOM-01`), three pressures converge:

1. **Multi-model BYOM and multi-backend execution:**
   [ADR-0071](0071-r2-custom-model-import-and-free-local-collection-export.md)
   opens R2 to arbitrary compliant non-basal models across architectures and
   quantizations, while `ANE-01` adds a Core ML / ANE (`MLState`) backend and
   future targets extend beyond Apple (`windows-cuda`, `linux-cuda`). Maintaining
   ad-hoc CMake flags and duplicate XCFrameworks with colliding symbols does not
   scale cleanly to multiple backends and operating systems.
2. **Independent tokenizer shared across backends and UI:**
   In R1, runtime tokenization depends on `llama_tokenize` inside `llama.cpp`,
   which allocates `14.02 MiB` for `pico-t` (`68.7 MiB` for full `pico`,
   **[measured, M-2026-11-24]**) and cannot serve Core ML (`ANE-01`) or non-GGUF
   backends. Meanwhile, pairing a wrong tokenizer with a custom R2 model causes
   silent quality collapse unless checked deterministically.
3. **Avoiding custom-kernel scope explosion while respecting iOS Jetsam limits:**
   The technical evaluation in
   [research 2026-12-18](../research/2026-12-18-r2-modular-rust-engine-and-configurator.md)
   establishes two key constraints:
   - Writing custom CPU/Metal/CUDA kernels from scratch for arbitrary BYOM models
     would stall R2 and bypass Gate G1 ([section 34.6](../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)).
   - Rust itself has negligible runtime dirty-memory overhead on iOS (`System`
     allocator, clean `__TEXT`, no GC/ARC), **but** naive Rust integration in
     `SafariWebExtensionHandler` (`180.00 MiB` Jetsam / `124 MiB` cap) would break
     headroom if it duplicated `llama.cpp`'s vocabulary in RAM, parsed JSON DOMs
     with large transient peaks, or pulled in `rayon`/`tokio`/`jemalloc`.

**R1 is strictly unchanged.** Per [ADR-0055](0055-inference-only-until-dss-2027.md),
this ADR adds zero R1 cards, zero R1 gates, and zero changes to the R1 Swift
`DecisionKit` or `llama.cpp b12110` build.

## Decision

**[user requirement, 2026-12-18 UTC; design choice where marked]**

1. **Shared Rust core with pluggable backend adapters (no custom kernels from scratch in R2).**
   In R2, `github.com/bajor/unpolar-inference` adopts a modular Rust workspace
   (`unpolar-core`, `unpolar-admission`, `unpolar-tokenizer`, `unpolar-ffi`) as
   the single cross-platform owner of the declarative decision contract, static
   model admission, prompt rendering, option-logit readout, deterministic
   execution policy (`DEC-03`), memory-envelope checks, and C ABI boundary.
   Compute execution lives in **independent, compile-time-selectable backend
   adapter crates** implementing a shared backend trait:
   - `backend-ggml-cpu` (`ios-decision` with Apple Accelerate BLAS; CPU reference; Linux/Windows CPU),
   - `backend-ggml-metal` (`macos-decision` XPC service; strictly forbidden on iOS `.appex`),
   - `backend-ggml-cuda` (`windows-cuda` and `linux-cuda` targets),
   - `backend-coreml-ane` (R2 `ANE-01` Core ML / ANE `MLState` adapter),
   - optional `backend-custom-pico` **only** if Gate G1 (`O09`) adopts Branch B
     for `pico-t` based on physical-device measurements.
   Writing custom GPU/CPU kernels from scratch for general BYOM models is
   explicitly rejected for R2.

2. **Independent, selectable tokenizer with mandatory Single Vocab Ownership (`TOK-02`).**
   - Compile-time **tokenizer engines** (`tok-bpe-bytelevel`, `tok-unigram-spm`,
     `tok-wordpiece`) are selected independently in the build configurator, while
     vocabulary **data** loads at runtime from the verified model bundle.
   - The same Rust tokenizer serves runtime inference, UI `PromptFitPort`,
     offline `decisions qualify`, and `OnDeviceQualificationProbe` across all
     backends (including `ANE-01` Core ML).
   - **Single Vocab Ownership (mandatory on iOS/iPadOS):** a process MUST NOT
     hold two copies of a model's vocabulary in RAM. When `unpolar-tokenizer` is
     active alongside a `ggml`/`llama.cpp` backend, the backend must skip
     allocating `llama_vocab` (or share a single read-only `mmap`-backed binary
     vocabulary index) so the `14.02 MiB` `pico-t` charge is never doubled.

3. **3-tier deterministic tokenizer-model compatibility verification (`TOK-02`).**
   Every build configuration with a pinned model, every static import check
   (`StaticAdmissionValidator`), every offline `decisions qualify` run, and every
   on-device probe (`OnDeviceQualificationProbe`) enforces deterministic
   compatibility across three tiers:
   - **Tier 1 (structural, zero weight allocation):** tokenizer engine algorithm
     and pre-tokenizer family match model metadata; `vocab_size <= embed_tokens.shape[0]`
     and `max_token_id < embed_rows` (accounting for padded embedding rows);
     required special/chat tokens and all 2–5 option codes map to single token IDs.
   - **Tier 2 (canonical cryptographic binding):** SHA-256 over canonical
     `(algorithm, pretokenizer_id, ordered_tokens, merges_or_scores, special_tokens)`
     matches the embedded GGUF vocabulary table bit-for-bit (or the manifest's
     pinned `tokenizer_canonical_sha256` bound to `weights_sha256`).
   - **Tier 3 (golden-vector & semantic sanity probe):** `TOK-01` exact token IDs
     on EN/PL/NFD/diacritic/special-token vectors plus 1–3 deterministic fixture
     forward passes during `qualify` and `OnDeviceQualificationProbe` to catch
     mismatched same-`vocab_size` tokenizers on metadata-free weight files.

4. **Declarative build configurator and post-build verification (`BUILD-01`).**
   Each target library/binary is defined in a declarative profile manifest
   ([`engine-build-config.example.yaml`](../specs/engine-build-config.example.yaml))
   executed by `cargo xtask build --config <profile>`:
   - **Fail-fast config verification before compilation:** rejects illegal
     platform/backend pairings (including `ios-decision` + `Metal` or `CUDA`),
     verifies iOS embedded Rust profile constraints (`std::alloc::System`, zero
     `tokio`/`rayon`/JSON-DOM vocab crates), verifies `single_vocab_ownership: true`,
     and runs Tier 1–2 tokenizer checks for any pinned default model.
   - **Compile-time isolation:** builds with `--no-default-features` and only the
     configured backend adapter and tokenizer engine features.
   - **Post-build linkage verification (`BUILD-01`, extending `PERF-08`):** runs
     `nm` and `otool -L` (Apple), `dumpbin /dependents` (Windows), or `ldd`/`nm`
     (Linux) to prove zero symbols or dynamic links from `forbidden_links`, and
     emits a digest-bound `build-envelope.json`.
   - **Target artifacts:** Apple targets package the Rust `staticlib` + C ABI into
     an `XCFramework` behind a thin Swift `DecisionKit` wrapper (keeping product
     `InferencePort` and `DecisionEngine` unchanged); Windows/Linux CUDA targets
     build native `.dll`/`.lib`/`.so` + C header + CLI on their respective GitHub
     Actions OS runners (`macos-26`, `windows-latest`, `ubuntu-latest`).

5. **Mandatory iOS Safari Extension memory spike gate (`ENG-01`).**
   Full iOS migration to the Rust core is gated by task
   [ENG-01](../r2-delivery/tasks/ENG-01-ios-rust-staticlib-and-tokenizer-memory-spike.md),
   which measures a minimal Rust `staticlib` + `unpolar-tokenizer` inside the real
   `SafariWebExtensionHandler` on `floor-ipad` (`iPad Air M3`):
   - `System` allocator (`libmalloc`), `#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic)]`,
     and fallible `try_reserve` allocations across the FFI boundary (fail-open).
   - Peak delta `<= +2.0 MiB` before `llama_vocab` deduplication (target: `<= 0 MiB`
     net savings after Single Vocab Ownership), total peak strictly `<= 124 MiB`
     (`< 115 MiB` real-load gate), and post-free footprint `<= 20 MiB`.
   - If `ENG-01` fails the memory gate on physical hardware, iOS keeps the Swift
     shell while adopting only the parts proven within budget (owner decision).

6. **DSS AI Edition June 2027 talk narrative & `unpolar-performance` regression-support role [user requirement, 2026-12-18 UTC].**
   - The owner's June 2027 talk at Data Science Summit AI Edition focuses on the
     **modular on-device inference engine**: how physical device limits (`180 MiB`
     Jetsam / `124 MiB` cap, `70.6–72.5 MiB` Metal linkage charge, `14.02 MiB`
     vocabulary, `25.6 MiB` BLAS scratch) motivate compile-time modularity,
     how R1's measured optimization program (`docs/34`, `B0` through Gate G1)
     steers engine decisions with hard evidence, and how R2's modular design
     (shared Rust core, pluggable backend adapters, Single Vocab Ownership
     independent tokenizer, declarative configurator) generalizes that engine
     across models and targets without custom-kernel sprawl.
   - `github.com/bajor/unpolar-performance` acts as the dedicated performance
     and potential-degradation support repository: in R1 it tracks every engine
     optimization step and regression delta against `B0`; from R2 (`PERF-R2-01`,
     `ENG-01`..`ENG-04`, `PERF-12`), it additionally tracks baselines,
     headroom, and regressions per modular engine configuration
     `(profile × backend × tokenizer)` so modularity never introduces silent
     performance or memory degradation.

## Rejected alternatives

- **Writing custom Metal/CUDA/CPU kernels from scratch for R2 BYOM:** high multi-month
  R&D cost incompatible with arbitrary non-basal models (`ADR-0071`) and
  pre-empting Gate G1 (`O09`).
- **Burn + CubeCL JIT kernels:** runtime JIT compilation, IR/cache RAM overhead,
  and cold-start latency violate iOS `.appex` `124 MiB` and App Review 2.5.2 bounds.
- **Linking Metal on iOS `.appex`:** remains forbidden (`70.6–72.5 MiB` charge
  even at `n_gpu_layers = 0`, `M-2026-11-24`, `PERF-08`).
- **Keeping `llama_vocab` resident beside an external Rust tokenizer on iOS:**
  doubles vocabulary RAM (`+14.02 MiB` on `pico-t`), consuming the entire mobile
  headroom (`M-2026-12-09`).

## Consequences and verification

- [Section 36](../36-custom-model-verification-and-import.md) and
  `github.com/bajor/unpolar-inference/docs/r2-model-requirements.md` record the
  modular Rust core, pluggable backend adapters, Single Vocab Ownership, 3-tier
  tokenizer verification, and declarative build configurator under `BYOM-01`.
- [Section 20](../20-enforcement.md#203-gate-catalog) adds R2-only gates
  `TOK-02` and `BUILD-01`.
- [R2 delivery backlog](../r2-delivery/README.md) adds track `ENG`
  (`ENG-01`..`ENG-04`) after `BYOM-01` and aligns `BYOM-01..03`, `ANE-01`, and
  `DTI-02` with it.
- [Section 18](../18-risks-and-unknowns.md) registers the iOS Rust `staticlib` /
  double-vocab risk guarded by `ENG-01` and `TOK-02`.
- [`unpolar-performance`](https://bajor.github.io/unpolar-performance/) explains
  the R2 modular engine, Single Vocab Ownership, and iOS Rust spike gate without
  altering any R1 limit or measurement.

Acceptance: R1 remains 100% untouched (`ADR-0055`); `verify_architecture.py all`,
`next_ticket.py --check`, and `verify_performance_sync.py all` pass with zero
errors; R2 `BYOM-01` and Track `ENG` encode Single Vocab Ownership (`TOK-02`),
declarative config + linkage checks (`BUILD-01`), and the `ENG-01` physical iPad
spike gate before any R2 implementation starts.
