---
name: verify-engine-formal
description: Use before pushing any R2 change in unpolar-inference that touches crates/unpolar-core, crates/unpolar-admission, crates/unpolar-tokenizer, crates/unpolar-ggml-runtime, crates/ggml-sys, crates/unpolar-ffi, formal/kani, or contract/hardware-tcb.yaml. Runs parametric Kani + Miri + split ASan/UBSan/TSan/Swift sanitizers + cargo-fuzz corpus (FORM-02), EngineSessionIsolation.tla via /statechart (FORM-01), checks sync_commit coverage against covered files, and verifies TCB-01 residual parity. Never weakens assertions or adds unjustified kani::assume calls.
---

# verify-engine-formal (draft)

Draft for `github.com/bajor/unpolar-inference`, R2 only. Rules come from
ADR-0080, ADR-0084, ADR-0085, gates FORM-01, FORM-02, and TCB-01, and
architecture sections 23.3 and 27. Card `FV-03` qualifies this skill using
`create-formal-verification-skill` and keeps it synchronized with
`maintain-formal-verification-skill`; until `FV-02` and `FV-03` land, report
unavailable commands honestly.

## Coverage record (filled and maintained by FV-02 / FV-03)

- **`sync_commit`:** `<pinned commit SHA confirmed in FV-03>`
- **Covered files (`FV-A13`):**
  - `crates/unpolar-core/src/**` (`verify_arena_layout`, Static Arena bounds & disjoint liveness, `EngineSessionIsolation` state machine, cross-item KV/GDN state isolation and cancel safety)
  - `crates/unpolar-admission/src/**` (GGUF/archive `MODEL-06` integer-overflow bounds, `PromptFit`, `verify_profile_policy`, memory cap checks)
  - `crates/unpolar-tokenizer/src/**` (`.uvocab` v1 `mmap` `parse_layout`, `piece_hash_table` termination, `verify_canonical_sha256`, `<= 16 MiB` streaming compiler, BPE encoder)
  - `crates/unpolar-ggml-runtime/src/**` (two-domain Static Arena `SteadyStateArena` + dry-run `ggml_backend_sched_reserve_size` / frozen compute scratch binding, `arena_ptr + offset` bounds, non-faulting `BoundArena::drop`)
  - `crates/ggml-sys/**` (pinned upstream `ggml/` FFI bindings, C++ `try/catch` shims, `ggml.patches[]` surface)
  - `crates/unpolar-ffi/src/**` (versioned `extern "C"` ABI contracts, stable TLS fail-open `TrackingSystemAlloc` `0 B` hot-path guard)
  - `formal/kani/**` (sole legal path for `kani::assume(...)` annotations, protected under `POL-01`)
  - `contract/hardware-tcb.yaml` (calibrated TCB residuals for `TCB-01`)

## Steps

1. **Scope and drift check.** Diff `sync_commit..HEAD` against the covered
   files list. If no covered file changed, report "verify-engine-formal not
   applicable" and stop. If a covered file changed outside a formal-update
   workflow, run `maintain-formal-verification-skill` before advancing
   `sync_commit`.
2. **Full `FORM-02` (parametric `Kani` + `Miri` + `trybuild` + split sanitizer matrix + `cargo-fuzz` corpus — correctness-first, ADR-0084 / ADR-0085).**
   Run `cargo xtask check-formal` and the split sanitizer CI jobs
   (`inference-ci.example.yml`):
   - parametric small-`N` Kani harnesses under `formal/kani/**` with explicit
     `#[kani::unwind(K)]` bounds and a `30 min` hard wall-clock timeout
     (`unpolar-ffi` Kani isolated behind `--no-default-features`; `.uvocab`
     `parse_layout` split from `verify_canonical_sha256` to avoid SHA-256
     SAT explosion);
   - `Miri` on pure/unsafe slice unit and property suites;
   - `trybuild` compile-fail typestate tests of `ENG-02a`;
   - **split sanitizer matrix** (never combining ASan + TSan, never combining
     ASan with `global-tracking-alloc` / `strict-alloc-audit`, never mixing
     Rust nightly `compiler-rt` with Xcode `libclang_rt.*.dylib`):
     - `ubuntu-latest` job 1 (`ASan + UBSan`) over Rust + `ggml-sys` (CPU,
       matching Clang) + C `unpolar-ffi` harness without
       `global-tracking-alloc`;
     - `ubuntu-latest` job 2 (`TSan` with `-Z build-std` + `rust-src`) over
       Rust + `ggml-sys` (CPU, matching Clang) + C `unpolar-ffi` harness
       without `global-tracking-alloc`;
     - `macos-26` separate `swift test --sanitize=address` and
       `swift test --sanitize=thread` over `DecisionKit` + Apple-Clang
       `ggml-sys`;
   - committed deterministic `.uvocab` v1, GGUF, and pinned Hugging Face
     `tokenizers` BPE differential `cargo-fuzz` corpus up to 250k vocabularies;
   - `LINT-01` verifying zero `kani::assume(...)` directives outside
     `formal/kani/**` and zero unjustified `kani::assume(...)` directives
     inside `formal/kani/**`.
   Do not downgrade to a fast PR subset to save CI runtime: engine CI optimizes
   strictly for correctness.
3. **C/C++ `libmalloc` hot-path check (ADR-0084 / ADR-0085).** Confirm tests
   and `bench/` enforce both stable TLS fail-open `TrackingSystemAlloc` (`0 B`
   Rust heap alloc during `eval_item`, asserted via
   `assert_eq!(HOT_PATH_VIOLATIONS, 0)` in `HotPathGuard::drop` /
   post-`eval_item` under `strict-alloc-audit` with zero `SIGABRT` inside
   `GlobalAlloc`) and backend-aware `MemoryTelemetry` stability
   (`delta(10->200) <= max_jitter_kib && delta(100->200) <= max_jitter_kib`
   evaluated separately for `malloc_get_all_zones` and
   `ledger_phys_footprint`, with `@autoreleasepool` on Metal).
4. **`FORM-01` (`EngineSessionIsolation.tla`).** When `unpolar-core` session
   state machine or cancellation/eviction handling changed, check
   `EngineSessionIsolation.tla` with the `/statechart` skill (pinned JRE/TLC)
   against `NoEvalOnDirtyArena`, `Seq0MatchesActiveItemAndLang`,
   `MonotonicGenerationNoStaleWrite`, and `CleanAfterResetOrEvict` within
   explicit bounds (`MaxItems = 2`, `MaxLangs = 2`, `MaxChunks = 2`,
   `MaxGenerations = 3`); require zero invariant violations, non-zero explored
   states, and no timeout.
5. **Seeded-break verification (when adding or editing a harness or TLA+ model).**
   Introduce a scratch defect in the guarded production code (for example,
   removing a bounds check, `try_reserve`, `occupied < capacity`, or state
   clear on `cancel`), confirm the check fails with a counterexample, then
   revert the scratch defect and confirm the clean pass.
6. **`TCB-01` parity check.** Confirm `contract/hardware-tcb.yaml` matches the
   latest `PERF-11` / `PERF-13` floor-device residual measurements
   (`measured_residual_mib <= total_tcb_mib` on pre-touched `SteadyStateArena`,
   non-double-counted Metal scratch, and `calibrated_on` policy obeyed).
7. **Advance `sync_commit`.** Move `sync_commit` forward only after confirming
   every harness and TLA+ model accurately describes the code at the new commit.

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

Every affected harness, split sanitizer job, and TLA+ model passes with zero
errors, `sync_commit` matches the verified tree, any new or modified check
passed a seeded-break test, and `TCB-01` shows non-negative `tcb_headroom_mib`.
