# `unpolar-ffi` C ABI, Lifecycle, Arena Sizing, and Packaging Specification

**[design choice, 2026-12-26 UTC; normative for R2 `ENG-02`, `ENG-02a`,
`ENG-04`, `ENG-04b`, `ENG-05`, `ENG-05b`, `FV-02`, `BUILD-01`, `PERF-08`,
[ADR-0074](../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[ADR-0080](../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md),
[ADR-0085](../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)]**

`crates/unpolar-ffi` exposes a flat, versioned, backend-agnostic `extern "C"`
ABI (`unpolar_ffi.h`, verified by `cargo xtask check-ffi-header`). It contains
zero Apple/Safari/XPC/App-Group concepts and zero direct `ggml-sys` calls.

## 1. ABI handshake, status codes, and layout safety

- **ABI version:** `#define UNPOLAR_FFI_ABI_VERSION 1u` returned by
  `uint32_t unpolar_abi_version(void)`. Callers verify
  `unpolar_abi_version() == UNPOLAR_FFI_ABI_VERSION` before creating any
  handle.
- **`struct_size` extensibility:** Every config and output struct begins with
  `uint32_t struct_size;` initialized by the caller to `sizeof(Struct)`. Rust
  rejects `struct_size < BASE_SIZE` with `UNPOLAR_STATUS_ABI_MISMATCH` and
  ignores trailing zero-initialized bytes when `struct_size > BASE_SIZE`.
- **Enum safety:** No raw `#[repr(C)] enum` crosses FFI. All enum parameters
  and return codes cross as `uint32_t` validated via `TryFrom<u32>`.
- **Error buffer:** Every fallible function accepts caller-owned
  `(char* err_buf, size_t err_buf_len)`. When `err_buf != NULL && err_buf_len > 0`,
  Rust writes a NUL-terminated UTF-8 diagnostic on failure. Shared static error
  buffers are forbidden.
- **Compile-time layout gates:** Rust `const { assert!(size_of / align_of /
  offset_of) }` + C `_Static_assert` + `cargo xtask check-ffi-header` diff gate
  (`BUILD-01`). `panic = "abort"` and C++ `try/catch` shims prevent unwinding
  across `extern "C"`.

### Canonical `UnpolarStatus` (`uint32_t`)

Legacy `UNPOLAR_ERR_*` names are **strictly forbidden** in headers, Rust code,
and Swift wrappers.

| Constant | Value | Meaning |
| --- | ---: | --- |
| `UNPOLAR_STATUS_OK` | `0` | Operation succeeded |
| `UNPOLAR_STATUS_INVALID_ARG` | `1` | Null pointer, zero/overflow length, invalid `uint32_t` tag, or bad UTF-8 |
| `UNPOLAR_STATUS_OOM` | `2` | Fallible allocation (`try_reserve`) or arena slab allocation failed |
| `UNPOLAR_STATUS_BACKEND` | `3` | Underlying `ggml`/Metal/BLAS backend execution failure |
| `UNPOLAR_STATUS_CANCELLED` | `4` | Cooperative `cancel_flag` observed; session transitioned to `Dirty` |
| `UNPOLAR_STATUS_DIRTY_SESSION` | `5` | Operation attempted on a `Dirty` session before `reset_or_cancel` |
| `UNPOLAR_STATUS_ABI_MISMATCH` | `6` | `struct_size < BASE_SIZE` or incompatible ABI version |
| `UNPOLAR_STATUS_PROMPT_TOO_LONG` | `7` | Token count exceeds `n_ctx` or profile `PromptFit` allowance |
| `UNPOLAR_STATUS_ADMISSION_REJECTED` | `8` | `unpolar-admission` / `verify_plan` rejected model or arena budget |
| `UNPOLAR_STATUS_VOCAB_MISMATCH` | `9` | Tokenizer `canonical_vocab_sha256` does not match admitted model |
| `UNPOLAR_STATUS_BUSY` | `10` | Engine already has a live session leased, or engine destroy called while leased |
| `UNPOLAR_STATUS_UNKNOWN` | `255` | Catch-all for unmapped internal/C++ exception |

## 2. Opaque handles, byte sources, and ownership rules

Handles are distinct incomplete C structs (never `void*`):

- `typedef struct UnpolarTokenizer UnpolarTokenizer;` — read-only, thread-safe
  (`Sync`), independent of model weights; shared between `PromptFitPort` and
  engine evaluation (`Single Vocab Ownership`, `TOK-02`).
- `typedef struct UnpolarEngine UnpolarEngine;` — owns `mmap`ped GGUF weights,
  verified two-domain Static Arena (`SteadyStateArena` + frozen
  `ggml_backend_sched` compute scratch), and per-engine `ggml_threadpool_t`.
- `typedef struct UnpolarSession UnpolarSession;` — exclusive execution lease
  over one `UnpolarEngine*` carrying runtime FSM state (`Idle | Prefilled |
  Dirty`), `active_lang`, and monotonic `generation_id`.

### Exclusive session lease (`AtomicBool`)

An `UnpolarEngine*` permits **at most 1 live `UnpolarSession*`** at any time,
guarded by an `AtomicBool` lease flag:

- `unpolar_session_create` performs `compare_exchange(false, true, AcqRel, Acquire)`.
  If already leased, it returns `UNPOLAR_STATUS_BUSY` without mutating state.
- `unpolar_session_destroy` resets/clears `seq0`+`seq1` if dirty and releases
  the lease (`store(false, Release)`).
- `unpolar_engine_destroy` checks the lease flag: if a session is still live,
  it returns `UNPOLAR_STATUS_BUSY` without freeing the engine (and aborts in
  debug/sanitizer builds to surface caller lifecycle bugs immediately).

### `UnpolarByteSource` ownership

```text
#[repr(C)] struct UnpolarByteSource {
    uint32_t kind;  // 1=PathUtf8, 2=PosixFd, 3=Win32Handle(R4), 4=MappedSlice
    uint32_t _pad;  // must be 0
    union {
        struct { const char* path; size_t path_len; } path_utf8;
        struct {
            int32_t fd; uint32_t _pad;
            uint64_t offset; uint64_t len;
        } posix_fd;
        struct {
            uintptr_t handle; uint64_t offset; uint64_t len;
        } win32_handle;
        struct {
            const uint8_t* ptr;
            size_t len;
            void (*release_cb)(void* ctx); // optional (may be NULL)
            void* release_ctx;
        } mapped_slice;
    } data;
};
```

- `PosixFd`: borrowed synchronously **only** during `unpolar_*_create` (`mmap`
  completes before `create` returns). The caller retains `fd` ownership and
  closes `fd` after `create` returns.
- `MappedSlice`: caller guarantees backing memory remains immutable and valid
  until handle destruction. `release_cb(release_ctx)` is invoked **ONLY** by
  `unpolar_*_destroy` on a successfully created handle and **NEVER** on a failed
  `create` (on any non-`OK` return from `create`, ownership stays with the caller).

## 3. Complete `extern "C"` function table

| Function | Signature summary | Notes |
| --- | --- | --- |
| `unpolar_abi_version` | `() -> uint32_t` | Returns `UNPOLAR_FFI_ABI_VERSION` (`1`) |
| `unpolar_capabilities` | `(UnpolarCapabilities* out) -> UnpolarStatus` | Reports compiled backends, tokenizers, ISA dispatch |
| `unpolar_tokenizer_create` | `(const UnpolarByteSource* src, const UnpolarTokenizerConfig* cfg, UnpolarTokenizer** out, char* err, size_t err_len) -> UnpolarStatus` | Maps `.uvocab` v1 read-only; zero heap DOM |
| `unpolar_tokenizer_destroy` | `(UnpolarTokenizer* tok) -> void` | Idempotent on `NULL`; invokes `release_cb` if `MappedSlice` |
| `unpolar_tokenizer_encode_ordinary` | `(const UnpolarTokenizer* tok, const uint8_t* utf8, size_t len, uint32_t* out_ids, size_t out_cap, size_t* out_len, char* err, size_t err_len) -> UnpolarStatus` | `SpecialTokenMode::Forbid`; safe for untrusted post text |
| `unpolar_tokenizer_encode_template_with_specials` | `(const UnpolarTokenizer* tok, const uint8_t* utf8, size_t len, uint32_t* out_ids, size_t out_cap, size_t* out_len, char* err, size_t err_len) -> UnpolarStatus` | Greedy longest-match special tokens for trusted prompt templates |
| `unpolar_tokenizer_count_tokens` | `(const UnpolarTokenizer* tok, const uint8_t* utf8, size_t len, uint32_t mode, size_t* out_count, char* err, size_t err_len) -> UnpolarStatus` | `PromptFitPort` counting (`mode`: `0 = ordinary`, `1 = template_with_specials`) |
| `unpolar_engine_create` | `(const UnpolarByteSource* model_src, const UnpolarEngineConfig* cfg, UnpolarEngine** out, char* err, size_t err_len) -> UnpolarStatus` | Runs `unpolar-admission`, dry-run scratch reserve, `verify_plan`, and once-only arena bind |
| `unpolar_engine_destroy` | `(UnpolarEngine* eng) -> UnpolarStatus` | Returns `UNPOLAR_STATUS_BUSY` if a session is still leased; safe on `NULL` (`OK`) |
| `unpolar_engine_runtime_info` | `(const UnpolarEngine* eng, UnpolarRuntimeInfo* out, char* err, size_t err_len) -> UnpolarStatus` | Populates `PERF-08` proof fields (below) |
| `unpolar_session_create` | `(UnpolarEngine* eng, UnpolarSession** out, char* err, size_t err_len) -> UnpolarStatus` | Acquires exclusive `AtomicBool` lease (`UNPOLAR_STATUS_BUSY` if taken) |
| `unpolar_session_destroy` | `(UnpolarSession* sess) -> void` | Resets arena if dirty, releases lease; safe on `NULL` |
| `unpolar_session_prefill` | `(UnpolarSession* sess, const uint32_t* token_ids, size_t token_len, uint32_t lang_id, const uint8_t* cancel_flag, UnpolarPhaseTimingsUs* timings_out, char* err, size_t err_len) -> UnpolarStatus` | Populates `seq0`; `timings_out` is `NULL` in prod |
| `unpolar_session_eval_question` | `(UnpolarSession* sess, const uint32_t* q_ids, size_t q_len, const uint32_t* option_ids, size_t option_len, float* out_logits, const uint8_t* cancel_flag, UnpolarPhaseTimingsUs* timings_out, char* err, size_t err_len) -> UnpolarStatus` | Copies `seq0 -> seq1`, evaluates sliced `QuestionGraph`, writes `2..5` `F32` logits |
| `unpolar_session_reset_or_cancel` | `(UnpolarSession* sess, char* err, size_t err_len) -> UnpolarStatus` | Clears `seq0`+`seq1`, increments `generation_id`, transitions `Idle`/`Prefilled`/`Dirty` -> `Idle` |

### `UnpolarRuntimeInfo` (`PERF-08` audit output)

`unpolar_engine_runtime_info` writes a `struct_size`-versioned struct carrying:
`actual_backend_id` (`uint32_t`), `n_ctx` (`uint32_t`), `n_ubatch` (`uint32_t`),
`n_threads` (`uint32_t`), `threadpool_poll` (`uint32_t`), `threadpool_qos`
(`uint32_t`), `mmap_enabled` (`uint8_t`), `repack_enabled` (`uint8_t`, always
`0` / `false`), `metal_gpu_execution_verified` (`uint8_t`), `steady_arena_bytes`
(`uint64_t`), and `compute_arena_bytes` (`uint64_t`).

### `UnpolarPhaseTimingsUs` (`TelemetrySink` output)

Optional out-pointer (`NULL` in production builds so `NoopTelemetry` compiles to
zero overhead; populated in `bench/` via `MachClockTelemetry`): `struct_size`,
`tokenize_us`, `graph_bind_us`, `prefill_compute_us`, `state_copy_us`,
`question_compute_us`, `readout_us`, `sync_us` (`uint64_t` microseconds each),
plus `peak_arena_bytes` and `peak_phys_footprint_bytes` (`uint64_t`).

## 4. Cooperative cancellation and prompt/language boundary

- **Lock-free `CancelFlag` outside actor isolation:** In Swift `DecisionKit`,
  `CancelFlag` is a `Sendable` atomic `UInt8` box allocated **outside**
  `actor RustDecisionExecutor`. Callers wire `withTaskCancellationHandler` to
  store `1` with `Release` ordering directly into the box, bypassing actor
  isolation so cancellation never deadlocks while the actor is blocked inside
  `unpolar_session_prefill` or `unpolar_session_eval_question`. Rust polls
  `cancel_flag` via `AtomicU8::load(Ordering::Acquire)` inside
  `ggml_abort_callback`, marks the session `Dirty`, and returns
  `UNPOLAR_STATUS_CANCELLED`.
- **macOS XPC bridge (`072m` / `ENG-05b`):** Across `NSXPCConnection`, the
  extension cancels its per-request `Progress` / XPC cancellation token; the
  XPC service's cancellation handler flips the XPC-local `CancelFlag` box
  without waiting on the inference actor.
- **Structured segment-level prompt tokenization:** `unpolar-core` keeps prompt
  templates and untrusted post text as distinct typed segments. Trusted
  template segments call `encode_template_with_specials`; untrusted post bytes
  call `encode_ordinary` (`SpecialTokenMode::Forbid`).
- **Tokenizer-free `EngineSession` & `LangSwitchReprefill`:** `UnpolarSession`
  receives only `uint32_t` token IDs and `lang_id` (`en`, `pl`, ...); it never
  calls the tokenizer. When a subsequent question switches prompt language
  (`active_lang != requested_lang`), the caller invokes
  `unpolar_session_reset_or_cancel` followed by
  `unpolar_session_prefill(new_lang_tokens, new_lang)` before evaluating the
  question.

## 5. `SteadyStateArena` sizing formula, alignment, and drop order

All arithmetic uses checked `u64` (`Bytes(u64)`) in `unpolar_core::plan_validator`:

```text
align_up(n, a) = checked_mul(checked_add(n, a - 1) / a, a) // a power of 2

conv_channels = d_inner + 2 * group_count * d_state  // convolved QKV width
gdn_slot_bytes = 18 * (
    align_up(conv_channels * (d_conv - 1) * 4, tensor_align) + // conv F32
    align_up(n_heads * d_state * d_head * 4, tensor_align)     // s_state F32
)
// Supports both unquantized (F32/F16) and block-quantized (Q8_0: 34 B / 32) KV
kv_elem = QuantFormat::checked_tensor_bytes([d_head, n_kv_heads, n_ctx, 1])
kv_slot_bytes = 6 * 2 * align_up(kv_elem, tensor_align)
logits_bytes  = align_up(max_options * 4, tensor_align)    // max_options = 5

steady_arena_bytes = align_up(
    2 * (gdn_slot_bytes + kv_slot_bytes) + logits_bytes,
    slab_align
)
```

- **GGUF/ggml verification (`[verified]` against `ggml-org/llama.cpp@b12110` commit
  `cd959bae99ff4bed22bef2604f45241c09bbb8c8`):** `conv_channels` (`d_inner + 2 *
  group_count * d_state`) matches the second factor of
  `llama_hparams::n_embd_r()` (`src/llama-hparams.cpp`:
  `(ssm_d_conv - 1) * (ssm_d_inner + 2 * ssm_n_group * ssm_d_state)`),
  recurrent state size matches `llama_hparams::n_embd_s()`
  (`src/llama-hparams.cpp`: `ssm_d_state * ssm_d_inner`), and all scheduler /
  external-buffer symbols (`ggml_backend_sched_reserve_size`,
  `ggml_backend_sched_reserve`, `ggml_backend_sched_get_buffer_size`,
  `ggml_backend_sched_alloc_graph`, `ggml_backend_sched_reset`,
  `ggml_backend_cpu_buffer_from_ptr`) are verified in
  `ggml/include/ggml-backend.h`. `ENG-04` still checks concrete tensor shapes
  against `basal-omni-pico-Q8_0.gguf` and `pico-t`.

- **`slab_align` vs `tensor_align`:** `slab_align` aligns the contiguous slab
  backing allocation (`16,384 B` / `16 KiB` on Apple Silicon `aarch64`;
  `4,096 B` / `4 KiB` on `x86_64`). `tensor_align` aligns individual tensor
  slices inside the slab (`64 B` on CPU backends;
  `ggml_backend_buft_get_alignment(buft)` on Metal).
- **Strict drop order:** `unpolar_engine_destroy` executes in exact sequence:
  1. `synchronize`: drain Metal command buffers (`ggml_backend_synchronize`) and
     quiesce the per-engine `ggml_threadpool_t`;
  2. `ggml_backend_buffer_free`: release backend buffer descriptors and
     backend-owned Metal/BLAS buffers;
  3. `zero & free slab`: scrub steady-state slab bytes and release the host
     allocation (`free` / `vm_deallocate`) and `mmap` handles.

## 6. XCFramework packaging and coexistence rules (`BUILD-01`)

- **Separate frameworks:**
  - `UnpolarEngine.xcframework`: ships `ios-arm64`, `ios-arm64-simulator`
    (zero Metal), and `macos-arm64` (`GGML_METAL_EMBED_LIBRARY=ON`,
    `GGML_METAL_SHADER_DEBUG=OFF`) as C module `UnpolarEngineFFI`.
  - `UnpolarReference.xcframework`: ships Metal-free `macos-cpu-ref`
    (`macos-arm64`, CPU + Accelerate BLAS only) as a **separate** C module
    (`UnpolarReferenceFFI`) consumed only by `decisions check` and `bench/`.
- **Archive assembly (`static:-bundle`, no `ld -r`):** Rust links `ggml-sys`
  with `static:-bundle`, and `cargo xtask assemble-xcframework` merges
  `libunpolar_ffi.a` + `libggml*.a` per slice via `libtool -static`. Partial
  linking with `ld -r` is **forbidden** because it breaks DWARF/LTO diagnostics
  and obscures pre-strip `nm` audits.
- **Disjoint Mach-O targets:** During `ENG-02..ENG-05` coexistence, no single
  Mach-O binary or test target may link both `LlamaRuntime` and `UnpolarEngine`
  (or both `UnpolarEngine` and `UnpolarReference`), preventing duplicate
  `ggml_*` symbols cleanly without `ld -r`.

## Acceptance criteria

- `cargo xtask check-ffi-header` diffs generated `unpolar_ffi.h` cleanly with
  zero `UNPOLAR_ERR_*` symbols and passing Rust `const` + C `_Static_assert`
  layout checks.
- `Kani` (`unpolar-ffi --no-default-features`), `ASan`/`UBSan`, and `TSan` pass
  null/length/error-buffer validation, concurrent `UNPOLAR_STATUS_BUSY` lease
  rejection, `MappedSlice` `release_cb` non-invocation on failed `create`, and
  concurrent `CancelFlag` cancellation.
- `BUILD-01` confirms `UnpolarEngine.xcframework` and
  `UnpolarReference.xcframework` pass `nm` and `otool -L` checks on every slice.
