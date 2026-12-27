---
type: Issue
id: "R3-06"
trail: R3-PLAT
release: R3
repository: github.com/bajor/unpolar-inference
depends_on: ["R3-01"]
owner_gate: false
status: Deferred
---
# R3-06. Android `arm64` Rust engine profile (`android-decision`), 16 KiB page alignment, and `floor-android` `PERF-13` baseline

**[user requirement, 2026-12-27 UTC; Deferred to R3; [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)]**
Builds, qualifies, and locks per-configuration `PERF-13` baselines in
`github.com/bajor/unpolar-inference` for the Android `arm64` engine profile
(`android-decision`, `aarch64-linux-android`, `backend-ggml-cpu` initially
`[design choice]`) approved in
[`R3-01`](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md),
enforcing Android 15+ / Google Play **16 KB (`16 KiB`) memory page alignment**
(resolving [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md))
without regressing any Apple, Windows, or Linux profile.

**Non-blocking Android deferral rule:** if the owner explicitly deferred
Android in `R3-01`, `R3-01` removes `"R3-07"` from `R3-05`'s `depends_on` and
records a dated deferral note on `R3-06` and `R3-07` (keeping them `Deferred`
outside R3 closure — never falsely marked `Done` — with `android-decision`
`build-only` or deferred) so `R3-05` and desktop Chrome + Firefox ship without
delay.

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  (approved `floor-android` device, model variant, ISA floor, and Android
  admittance or deferral record)
- [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)
  and [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)
- [Section 37.3: Firefox on Android](../../37-cross-platform-and-browser-limits.md#373-firefox-on-android-companion-app-loopback-security-and-store-limits)
- [engine-build-config.example.yaml](../../specs/engine-build-config.example.yaml) and
  [engine-perf-matrix.example.yaml](../../specs/engine-perf-matrix.example.yaml)
- [Gate catalog (`BUILD-01`, `MOD-01`, `TOK-02`, `MODEL-05`, `PERF-13`, `PLAT-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **`android-decision` profile (`aarch64-linux-android`, `backend-ggml-cpu` `[design choice]`):**
   - Add the declarative `android-decision` profile to
     `engine-build-config.yaml` targeting `aarch64-linux-android` (`arm64-v8a`
     only; 32-bit `armeabi-v7a` excluded) using `backend-ggml-cpu` over the
     single shared `crates/ggml-sys` (NEON / `armv8.2-a+dotprod` or
     `R3-01`-locked floor ISA; zero `Hexagon`, `OpenCL`, `Vulkan`, `WebGPU`,
     or `CUDA` linkage in R3).
   - Keep `unpolar-core` `#![no_std]` and `MOD-01` crate DAG isolation intact;
     expose the versioned `unpolar-ffi` C ABI (`libunpolar_ffi.so`) for JNI /
     Android companion loading with read-only `mmap` model weights and
     `.uvocab` v1 Single Vocab Ownership (`TOK-02`).
2. **16 KB (`16 KiB`) memory page alignment (resolving ADR-0085):**
   - Configure `android-decision` to use **`slab_align = Alignment::Page16K`
     (`16_384` bytes)** in `unpolar-core` / `unpolar-arena` (compatible with
     both `16 KB` Android 15+ kernels and legacy `4 KB` Android kernels,
     leaving `Alignment::Page4K` strictly to `x86_64`).
   - Link `libunpolar_ffi.so` (and any bundled `libc++_shared.so`) with
     `-Wl,-z,max-page-size=16384`, verify zero hardcoded `4096` page-size
     assumptions in Android code paths, and add an automated `readelf -l` /
     `llvm-readelf` check to `BUILD-01` (`cargo xtask verify-artifact`) and
     `PLAT-01` proving every `PT_LOAD` segment has `Align >= 0x4000` (`16 KiB`).
3. **CI cross-compilation & `MODEL-05` parity (`BUILD-01`, `MOD-01`, `TOK-02`):**
   - Add Android NDK (`aarch64-linux-android`, pinned NDK version) cross-build
     and `verify-artifact` checks in `unpolar-inference` CI (`ubuntu-latest`),
     checking `forbidden_links`/`forbidden_symbols`, `16 KiB` ELF `PT_LOAD`
     alignment, and `MODEL-05` parity (`<= 0.01` probability and `<= 1e-2`
     centered option-logit delta vs `macos-cpu-ref`) on `floor-android`.
4. **Owned `floor-android` `PERF-13` baseline & CPU optimization pass (`REQ-CROSS-PLATFORM-LIMITS`, `REQ-PLATFORM-FLOOR`):**
   - Register the owner's physical `floor-android` phone (`owned: true`) in
     `engine-perf-matrix.yaml` for `en` and `pl` (`storage_char_limit: 1200`,
     `item_latency_p95_max_ms: 5000`, 1–3 questions matching mobile caps),
     measuring p95 latency, peak RSS/PSS, cold-start load, `ru_majflt`, and
     thermal throttling across 3 fresh processes.
   - Run an R3 Android CPU optimization pass (threadpool big-core sizing,
     `n_ubatch`, `pico-t` quantization/profile alignment within `MODEL-05`)
     whenever `floor-android` p95 approaches or exceeds `5 s`, logging every
     before/after delta under `docs/measurements/history/`.

## Verification and acceptance

- When Android is admitted by `R3-01`: `android-decision` builds cleanly via
  `cargo xtask build`, passes `MOD-01`, `BUILD-01` (including `16 KiB`
  `PT_LOAD` alignment verification), `TOK-02`, `MODEL-05`, and meets `<= 5 s`
  p95 EN+PL latency and memory/thermal bounds on owned `floor-android`
  (`PERF-13`).
- Inline behavioral tests (`@task-R3-06`, `@REQ-CROSS-PLATFORM-LIMITS`,
  `@REQ-PLATFORM-FLOOR`) verify `Alignment::Page16K` slab layout, `16 KiB` ELF
  segment checks, and Android CPU/RAM floor refusal contracts.
- When Android is owner-deferred in `R3-01`: `R3-06` remains `Deferred` with a
  dated deferral note referencing `R3-01` (never falsely marked `Done`) while
  `R3-05` proceeds without `"R3-07"` in `depends_on`.

## Stop conditions

Do not start before `R3-01` is owner-approved. Never add `Hexagon`, `OpenCL`,
`WebGPU`, BYOM, MoE, or training features. Never treat an Android emulator or
unowned phone as blocking `PERF-13` evidence (`ADR-0076`).
