---
name: verify-engine-formal
description: Use before pushing any R2 change in unpolar-inference that touches crates/unpolar-core, crates/unpolar-admission, crates/unpolar-arena, crates/unpolar-tokenizer, crates/unpolar-ggml-spi, crates/backend-ggml-cpu, crates/backend-ggml-metal, crates/unpolar-ggml-runtime, crates/ggml-sys, crates/unpolar-ffi, formal/kani, formal/tla, or formal/hardware-tcb.yaml. Runs MOD-01 modularity check, parametric Kani + Miri + split ASan/UBSan/TSan/CPU-only Swift sanitizers + cargo-fuzz corpus (FORM-02), EngineSessionIsolation.tla via /statechart on ubuntu-latest (FORM-01), checks per-module rebase-invariant module_tree_sha256 against covered files (refreshing only impacted proofs locally; full suite on PR CI), and verifies TCB-01 residual parity. Never weakens assertions or adds unjustified kani::assume calls.
---

# verify-engine-formal (draft)

Draft for `github.com/bajor/unpolar-inference`, R2 only. Rules come from
ADR-0080, ADR-0084, ADR-0085, gates FORM-01, FORM-02, and TCB-01, and
architecture sections 23.3 and 27. Card `FV-03` qualifies this skill using
`create-formal-verification-skill` and keeps it synchronized with
`maintain-formal-verification-skill`; until `FV-02` and `FV-03` land, report
unavailable commands honestly.

## Coverage record (filled and maintained by FV-02 / FV-03)

- **`module_tree_sha256` (per-module rebase-invariant hashes + dependency matrix, ADR-0085):**
  - `core`: `<sha256>` -> `crates/unpolar-core/src/**` (`verify_arena_layout`, Static Arena bounds & disjoint liveness, `EngineSessionIsolation` state machine, cross-item KV/GDN state isolation and cancel safety)
  - `admission`: `<sha256>` -> `crates/unpolar-admission/src/**` (GGUF/archive `MODEL-06` integer-overflow bounds, `PromptFit`, `verify_profile_policy`, memory cap checks; depends on `core`)
  - `arena`: `<sha256>` -> `crates/unpolar-arena/src/**` (pure `ArenaSlicer` and `slab_align` vs `tensor_align` slicing math, zero `ggml-sys`, verified directly by `Kani` and `Miri`; depends on `core`)
  - `tokenizer`: `<sha256>` -> `crates/unpolar-tokenizer/src/**` (`.uvocab` v1 `mmap` `parse_layout`, `piece_hash_table` termination, `verify_canonical_sha256`, `<= 16 MiB` streaming compiler, BPE encoder; depends on `core`)
  - `ggml_spi`: `<sha256>` -> `crates/unpolar-ggml-spi/src/**` (`GgmlBackendProvider` trait boundary between `backend-ggml-*` and `unpolar-ggml-runtime`; depends on `core`, `ggml_sys`)
  - `backend_cpu`: `<sha256>` -> `crates/backend-ggml-cpu/src/**` (CPU + Accelerate BLAS `GgmlBackendProvider`, `ggml_threadpool_t`/QoS; depends on `core`, `ggml_spi`, `ggml_sys`)
  - `backend_metal`: `<sha256>` -> `crates/backend-ggml-metal/src/**` (Metal `GgmlBackendProvider`, `.mm` `@try/@catch`, `@autoreleasepool`, residency/no-copy alignment; depends on `core`, `ggml_spi`, `ggml_sys`)
  - `ggml_runtime`: `<sha256>` -> `crates/unpolar-ggml-runtime/src/**` (two-domain Static Arena `SteadyStateArena` + dry-run `ggml_backend_sched_reserve_size` / frozen compute scratch binding, `GraphProvider`, `arena_ptr + offset` bounds, non-faulting `BoundArena::drop`; depends on `core`, `admission`, `arena`, `ggml_spi`, `ggml_sys`)
  - `ggml_sys`: `<sha256>` -> `crates/ggml-sys/**` (pinned upstream `ggml/` FFI bindings, C++ `try/catch` + ObjC++ `.mm` `@try/@catch` shims, `ggml.patches[]` surface)
  - `ffi`: `<sha256>` -> `crates/unpolar-ffi/src/**` (versioned `extern "C"` ABI contracts including `unpolar_engine_diagnostics` and `unpolar_engine_warmup`, stable TLS `.try_with()` fail-open `TrackingSystemAlloc` `0 B` hot-path guard; depends on `core`, `admission`, `tokenizer`, `ggml_runtime`, `backend_cpu`, `backend_metal`)
  - `kani`: `<sha256>` -> `formal/kani/**` (sole legal path for `kani::assume(...)` annotations, protected under `POL-01`)
  - `tla`: `<sha256>` -> `formal/tla/**` (`EngineSessionIsolation.tla` state-machine specification and invariants; depends on `core`)
  - `hardware_tcb`: `<sha256>` -> `formal/hardware-tcb.yaml` (calibrated TCB residuals for `TCB-01`, outside `contract/` under `POL-01`)

## Steps

1. **Scope, `MOD-01`, and per-module rebase-invariant drift check.** Recompute
   `module_tree_sha256` per module over the coverage record above and run
   `cargo xtask check-modularity` (`MOD-01`). If every module hash matches its
   pinned entry, report "verify-engine-formal not applicable" and stop.
   Locally, compute the transitive impacted set from the dependency matrix
   above so only proofs affected by changed modules re-run (e.g., editing
   `tokenizer` refreshes only `.uvocab`/tokenizer proofs and leaves `arena`
   and `EngineSessionIsolation.tla` hashes intact); PR CI always executes the
   full correctness-first suite. If a covered file changed outside a
   formal-update workflow, run `maintain-formal-verification-skill` before
   advancing its `module_tree_sha256` entry.
2. **Full `FORM-02` (parametric `Kani` + `Miri` + `trybuild` + split sanitizer matrix + `cargo-fuzz` corpus — correctness-first, ADR-0084 / ADR-0085).**
   Run `cargo xtask check-formal --suite <kani|miri|fuzz-replay|fuzz-nightly|tla>`
   and the split sanitizer CI jobs (`inference-ci.example.yml`):
   - parametric small-`N` Kani harnesses under `formal/kani/**` (included via
     `#[cfg(kani)] #[path = "../../formal/kani/..."]`) with explicit
     `#[kani::unwind(K)]` bounds, `MIN_VOCAB` + `kani::cover!(res.is_ok())`
     non-vacuity guards, and a `30 min` hard wall-clock timeout
     (`unpolar-ffi` Kani isolated behind `--no-default-features`; `.uvocab`
     `parse_layout` split from `verify_canonical_sha256`/`body_crc32` to avoid
     SHA-256 SAT explosion);
   - `Miri` on pure/unsafe slice unit and property suites (including
     `unpolar-arena`);
   - `trybuild` compile-fail typestate tests (8 core + #9 `--no-default-features
     --features ios-decision`);
   - **split sanitizer matrix** (never combining ASan + TSan, never combining
     ASan with `global-tracking-alloc` / `strict-alloc-audit`, never exporting
     global `CFLAGS` into `build.rs`, never mixing Rust nightly `compiler-rt`
     with Xcode `libclang_rt.*.dylib`):
     - `ubuntu-latest` job 1 (`ASan` Rust+C + `UBSan` C++ harness) with
       target-scoped `CFLAGS_x86_64_unknown_linux_gnu` and pinned `clang`
       without `global-tracking-alloc`;
     - `ubuntu-latest` job 2 (`TSan` with `-Z build-std` + `rust-src`) with
       target-scoped `CFLAGS_x86_64_unknown_linux_gnu` and pinned `clang`
       without `global-tracking-alloc`;
     - `macos-26` separate CPU-only `UNPOLAR_SANITIZER_BACKEND=cpu-ref swift
       test --sanitize=address` and `--sanitize=thread` steps over
       `UnpolarReference` (root `Package.swift`, zero Metal under sanitizers);
   - committed deterministic `.uvocab` v1, GGUF, and pinned Hugging Face
     `tokenizers` BPE differential `cargo-fuzz` corpus (`-runs=0` replay on PRs;
     250k mutation on Nightly);
   - `LINT-01` verifying zero `kani::assume(...)` directives outside
     `formal/kani/**` and zero unjustified `kani::assume(...)` directives
     inside `formal/kani/**`.
   Do not downgrade to a fast PR subset to save CI runtime: engine CI optimizes
   strictly for correctness.
3. **C/C++ `libmalloc` hot-path check (ADR-0084 / ADR-0085).** Confirm tests
   and `bench/` enforce both stable TLS `.try_with()` fail-open
   `TrackingSystemAlloc` (`0 B` Rust heap alloc during `eval_item`, asserted
   via per-thread `HOT_PATH_VIOLATIONS_TLS` delta `== 0` in
   `HotPathGuard::drop` / post-`eval_item` under `strict-alloc-audit` with zero
   `SIGABRT` inside `GlobalAlloc`) and backend-aware `MemoryTelemetry`
   stability (`delta(10->200) <= max_jitter_kib && delta(100->200) <=
   max_jitter_kib` evaluated separately for Darwin
   `malloc_statistics_t.size_in_use` + `vm_deallocate` and
   `ledger_phys_footprint` after `ggml_backend_synchronize` +
   `@autoreleasepool` drain over 200 iterations of one fixed worst-case
   prompt; excluded from App Store release).
4. **`FORM-01` (`EngineSessionIsolation.tla`).** When `unpolar-core` session
   state machine or cancellation/eviction handling changed, check
   `EngineSessionIsolation.tla` (including `Done` stutter) via `cargo xtask
   check-formal --suite tla` (`ubuntu-latest`, pinned SHA-256 `tla2tools.jar`)
   and `/statechart` against `NoEvalOnDirtyArena`,
   `Seq0MatchesActiveItemAndLang`, `MonotonicGenerationNoStaleWrite`, and
   `CleanAfterResetOrEvict` within explicit bounds (`MaxItems = 2`,
   `MaxLangs = 2`, `MaxChunks = 2`, `MaxGenerations = 3`); require zero
   invariant violations, non-zero explored states, and no timeout.
5. **Seeded-break verification (when adding or editing a harness or TLA+ model).**
   Introduce a scratch defect in the guarded production code (for example,
   removing a bounds check, `try_reserve`, `occupied < capacity`, or state
   clear on `cancel`), confirm the check fails with a counterexample, then
   revert the scratch defect and confirm the clean pass.
6. **`TCB-01` parity check.** Confirm `formal/hardware-tcb.yaml` matches the
   latest `PERF-11` / `PERF-13` floor-device residual measurements
   (`measured_residual_mib <= total_tcb_mib` on pre-touched Domain A + Domain B
   arenas, non-double-counted Metal scratch, and `calibrated_on` policy obeyed).
7. **Advance `module_tree_sha256`.** Recompute and update only the changed
   entries of `module_tree_sha256` after confirming every impacted harness and
   TLA+ model accurately describes the covered files.

## Never

- Place `kani::assume(...)` outside `formal/kani/**`, or add one without
  citing the exact contract invariant it represents and without maintainer
  approval under `POL-01`.
- Combine ASan + TSan, combine ASan with `global-tracking-alloc`, or mix Rust
  nightly `compiler-rt` with Xcode `libclang_rt.*.dylib` in one binary.
- Weaken an assertion, lower a Kani unwind bound silently, or skip a failing
  TLA+ invariant to make CI green.
- Edit product code during a `maintain-formal-verification-skill` audit pass
  without explicit user direction; report real code counterexamples as bugs.

## Acceptance

Every affected harness, `MOD-01` check, split sanitizer job, and TLA+ model
passes with zero errors, every entry in `module_tree_sha256` matches the
verified covered files, any new or modified check passed a seeded-break test,
and `TCB-01` shows non-negative `tcb_headroom_mib`.
