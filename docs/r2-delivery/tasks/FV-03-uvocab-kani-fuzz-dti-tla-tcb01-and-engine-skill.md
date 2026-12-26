---
type: Issue
id: "FV-03"
trail: FV
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-03", "ENG-04b", "FV-02", "PERF-R2-02"]
owner_gate: false
status: Deferred
release: R2
---
# FV-03. `.uvocab` v1 `Kani`/`Miri`/`cargo-fuzz`, `EngineSessionIsolation.tla`, blocking `TCB-01`, and `verify-engine-formal` skill

*(Note: this file retains its historical `-dti-` filename slug for link
stability; deterministic inference `DTI` was withdrawn by
[ADR-0083](../../adr/0083-withdraw-deterministic-inference.md), `FV-A14`.)*

**[user requirement, 2026-12-21 UTC]** Completes engine-side formal
verification, full-stack `DecisionKit` sanitizer verification, and blocking
hardware-TCB calibration before `ENG-05` replaces `llama.cpp`
([ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md)).

## Read first

- [ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md) and [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)
- [`uvocab-v1-format.md`](../../specs/uvocab-v1-format.md) and [`inference-ci.example.yml`](../../specs/inference-ci.example.yml)
- [ENG-03](ENG-03-independent-tokenizer-and-deterministic-checks.md), [ENG-04](ENG-04-pluggable-backend-adapters-apple-and-cuda.md), [ENG-04b](ENG-04b-qwen35-hybrid-graph-and-sliced-lm-head.md), [FV-02](FV-02-static-arena-verify-plan-zero-alloc-and-ffi-kani.md), and [PERF-R2-02](PERF-R2-02-engine-configuration-performance-matrix.md)
- Draft skill [`verify-engine-formal`](../../../agents/unpolar-inference/.agents/skills/verify-engine-formal/SKILL.md)
- `FORM-01`, `FORM-02`, `TCB-01`, and `PERF-13` in the [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Extend `FORM-02` in `github.com/bajor/unpolar-inference` ([ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)):
   - **Parametric small-`N` `Kani` (under `formal/kani/**`) + pure-slice
     `Miri`** harnesses over `.uvocab` v1 ([`uvocab-v1-format.md`](../../specs/uvocab-v1-format.md)):
     **split `UvocabView::parse_layout`** (Kani bounded `<= 512 B` buffer:
     256-byte header, `normalizer_id`/flags, section `(offset, len)` bounds
     `<= file_len`, `8 B`/`4 B` alignment on `aarch64`, and open-addressed
     `piece_hash_table` termination `occupied < capacity = 2^k` proved
     symbolically at `capacity <= 8` with inductive step) **from
     `verify_canonical_sha256`** (covered by unit tests and `cargo-fuzz` to
     avoid CBMC SAT explosion on SHA-256; `FV-A03`), plus
     `StreamingBudgetTracker` for the 2-pass `<= 16 MiB` compiler state
     machine;
   - **Committed deterministic `cargo-fuzz` + `proptest` differential fuzzer**
     exercising `.uvocab` v1 and GGUF parsers up to 250k vocabularies **and**
     differentially fuzzing `unpolar-tokenizer` against **pinned Hugging Face
     `tokenizers`** (frozen deterministic corpus + dev-only `fuzz/` crate) as
     the permanent differential-fuzzing oracle surviving `ENG-05`'s removal of
     `llama.cpp` (`FV-A12`; NFD Polish, ZWJ emoji, invalid UTF-8, nested
     special tokens asserting `encode_ordinary` emits zero special IDs, and
     2,400 B worst-case inputs asserting linear time and `0 B` hot-path alloc)
     in `cargo xtask check-formal` on PR Stage `B`, Nightly, and release;
   - **Final full-stack `DecisionKit` sanitizer verification (`FV-A01`,
     `FV-A02`):** run the split sanitizer CI matrix
     ([`inference-ci.example.yml`](../../specs/inference-ci.example.yml)) over
     the real `ENG-04b` Qwen3.5 runtime (`eval_item` + `cancel` + `unload` +
     `PromptFitPort` concurrency): `ubuntu-latest` separate `ASan+UBSan` and
     `TSan` (`-Z build-std` + `rust-src`) jobs without `global-tracking-alloc`,
     plus `macos-26` separate `swift test --sanitize=address` and
     `swift test --sanitize=thread` jobs over `DecisionKit` + Apple-Clang
     `ggml-sys` (including real Metal `@autoreleasepool` checks).
2. Add `formal/tla/EngineSessionIsolation.tla` (`FORM-01`, checked via pinned
   JRE/TLC and `/statechart`) modeling the 9 `ADR-0085` actions
   (`PrefillChunk`, `EvalChunk`, `seq_copy`, `LangSwitchReprefill` [EN↔PL
   `seq 0` re-prefill], mid-op `AbortToDirty` [`ggml_abort_callback`],
   `SupersedeTimeout`, `Reset`, `Evict`, and `Reload`) over the Rust core of
   `ENG-04b` with explicit TLC exploration bounds (`MaxItems = 2`,
   `MaxLangs = 2`, `MaxChunks = 2`, `MaxGenerations = 3`) and explicit TLA+
   invariants (`FV-A10`):
   - `NoEvalOnDirtyArena` (no `EvalChunk` or `seq_copy` runs while
     `ArenaState = Dirty`);
   - `Seq0MatchesActiveItemAndLang` (`seq 0` KV/GDN state matches the active
     item ID and language before any question evaluation);
   - `MonotonicGenerationNoStaleWrite` (superseded or timed-out generations
     never write results into the current generation);
   - `CleanAfterResetOrEvict` (`Reset` and `Evict` always restore `ArenaState
     = Clean` and clear active item/language bindings);
   paired with a stateful `proptest` trace-refinement suite driving the real
   `unpolar-ffi` handle while poisoning KV+GDN arena bytes between sessions
   ([ADR-0083](../../adr/0083-withdraw-deterministic-inference.md),
   [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)).
3. Wire blocking gate **`TCB-01`** into `make check-device-perf` (`PERF-11`),
   building on [PERF-R2-02](PERF-R2-02-engine-configuration-performance-matrix.md)'s
   `cargo xtask perf-matrix compare` (`PERF-13`) `TCB-01` check and confirming
   that `macos-decision.allocator_slack_mib` was calibrated in `PERF-R2-02`
   ahead of `FV-03`'s blocking `TCB-01` (`DC-16`):
   - **pre-touch `SteadyStateArena`** before `TCB-01` baseline measurement (or
     track `dirty_arena_mib` explicitly) so demand-paged untouched arena pages
     never mask TCB residuals, and verify Metal compute scratch accounted in
     `compute_arena_mib` (`ggml_backend_sched_get_buffer_size()`) is **not
     double-counted** in `kernel_scratch_mib` (`FV-A05`);
   - verify `certified_arena_mib`, `measured_residual_mib = engine_peak_mib -
     certified_arena_mib` (on empty-cache `bench/` runs; `product_reserve_mib`
     checked separately in `verify_plan`), and `tcb_headroom_mib =
     total_tcb_mib - measured_residual_mib` against `contract/hardware-tcb.yaml`
     with explicit **`calibrated_on` mismatch policy** (`warn` when
     `tcb_headroom_mib >= 0` on non-release runs; `fail` when
     `tcb_headroom_mib < 0` or on release builds; `FV-A05`) and stale-slack
     warning when `tcb_headroom_mib > stale_slack_warn_mib` on `floor-mobile`
     and `floor-mac`;
   - block merge/release on `tcb_headroom_mib < 0`, `null` TCB entries on
     release, `HOT_PATH_VIOLATIONS > 0` (asserted in `HotPathGuard::drop` /
     post-`eval_item`), or backend-aware `native_alloc_stability` failure
     (`delta(10->200) <= max_jitter_kib && delta(100->200) <= max_jitter_kib`
     evaluated separately for `malloc_get_all_zones` and
     `ledger_phys_footprint`, with `@autoreleasepool` on Metal, `FV-A04`,
     [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md));
   - publish the Static Arena vs TCB residual split in `unpolar-performance`
     reports (`PERF-12`, `pamiec.html` / `raporty.html`).
4. Generate and qualify `.agents/skills/verify-engine-formal/SKILL.md` using
   `create-formal-verification-skill` (from the draft, covering
   `crates/unpolar-core/src/**`, `crates/unpolar-admission/src/**`,
   `crates/unpolar-tokenizer/src/**`, `crates/unpolar-ggml-runtime/src/**`,
   `crates/ggml-sys/**`, `crates/unpolar-ffi/src/**`, `formal/kani/**`, and
   `contract/hardware-tcb.yaml`), recording exact covered files and
   `sync_commit`, and wire `sync_commit` drift detection into
   `verify_inference_contract.py`.

## Verification and acceptance

- `cargo xtask check-formal` (parametric small-`N` Kani with `30 min` timeout
  on `parse_layout` without SHA-256 CBMC blow-up, Miri, split sanitizer jobs
  over the real `ENG-04b` `DecisionKit` + `ggml` boundary, and `cargo-fuzz` +
  pinned Hugging Face `tokenizers` differential corpus), `/statechart` on
  `EngineSessionIsolation.tla` (all 4 invariants green within TLC bounds), and
  `TCB-01` (pre-touched `SteadyStateArena`, non-double-counted Metal scratch,
  `calibrated_on` mismatch policy, calibrated `macos-decision.allocator_slack_mib`,
  backend-aware `delta(10->200)` / `delta(100->200)` `<= max_jitter_kib` over
  `malloc_get_all_zones` and `ledger_phys_footprint`, `@autoreleasepool` on
  Metal) on `floor-mobile` and `floor-mac` all pass with zero errors.
- Seeded breaks each fail deterministically:
  - removing `occupied < capacity` in `.uvocab` v1 fails `FORM-02`;
  - removing state clear on `cancel` violates `NoEvalOnDirtyArena` /
    `CleanAfterResetOrEvict` with a `/statechart` counterexample in
    `EngineSessionIsolation.tla`;
  - lowering `total_tcb_mib` below measured residual (or mismatching
    `calibrated_on` on a release build) fails blocking `TCB-01`;
  - editing a covered Rust or `ggml-sys` file without updating `sync_commit`
    flags drift.
