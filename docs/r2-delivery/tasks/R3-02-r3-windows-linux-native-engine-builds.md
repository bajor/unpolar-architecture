---
type: Issue
id: "R3-02"
trail: R3-PLAT
release: R3
repository: github.com/bajor/unpolar-inference
depends_on: ["R3-01"]
owner_gate: false
status: Deferred
---
# R3-02. Native Rust engine builds, backend adapters, and `PERF-13` baselines for Windows and Linux

**[user requirement, 2026-12-26 UTC; Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md), [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)]**
Builds, qualifies, and locks per-configuration `PERF-13` baselines in
`github.com/bajor/unpolar-inference` for the desktop R3 profiles approved in
[`R3-01`](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md):
Windows x64 and Linux x86_64 (macOS Chrome/Firefox reuse the R2
`macos-decision` Metal/CPU engine, and the Android `arm64` CPU engine profile
lives in separate card [`R3-06`](R3-06-r3-android-arm64-engine-profile.md)),
without modifying the `#![no_std]` `unpolar-core` or regressing any R2 Apple
profile.

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  (approved R3 profiles, backend choices, and owned floor devices)
- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
  [ADR-0076](../../adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md),
  [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md), and
  [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [engine-build-config.example.yaml](../../specs/engine-build-config.example.yaml) and
  [engine-perf-matrix.example.yaml](../../specs/engine-perf-matrix.example.yaml)

## Deliver

1. **Pluggable backend adapters over shared `crates/ggml-sys` (`MOD-01`, `BUILD-01`):**
   - Add the `R3-01`-approved desktop backend adapter crate(s)
     (`backend-ggml-cpu` and/or `backend-ggml-vulkan` for Windows and Linux —
     dedicated CUDA stays in R6 `ENG-R6-01`) over the single shared
     `crates/ggml-sys` without violating `MOD-01` crate DAG isolation or adding
     hand-written kernels (`ADR-0075`).
   - Add declarative profiles in `engine-build-config.yaml` for:
     - `windows-decision` (`x86_64-pc-windows-msvc`: `.dll`/`.lib`/CLI,
       `dumpbin /dependents` `BUILD-01` audit), and
     - `linux-decision` (`x86_64-unknown-linux-gnu`: `.so`/`.a`/CLI, `ldd`
       `BUILD-01` audit).
2. **CI cross-platform build matrix (`BUILD-01`, `MOD-01`, `TOK-02`):**
   - Enable `windows-latest` and `ubuntu-latest` build jobs in
     `unpolar-inference` CI driven by `cargo xtask build` and
     `cargo xtask verify-artifact`, checking `forbidden_links`/`forbidden_symbols`
     and `MODEL-05` parity (`<= 0.01` vs `macos-cpu-ref`) on every target.
3. **Owned floor-laptop `PERF-13` baselines & no-dGPU optimization (`REQ-CROSS-PLATFORM-LIMITS`, `REQ-PLATFORM-FLOOR`):**
   - Register owned `floor-windows` and `floor-linux` no-dGPU laptop rows (as
     admitted by `R3-01`, plus optional GPU comparison rows) in
     `engine-perf-matrix.yaml` for both `en` and `pl` (`storage_char_limit:
     1200`, `item_latency_p95_max_ms: 5000`), record owner-approved initial
     baselines, and verify zero regression on all existing R2 Apple rows.
   - Run a measurement-driven **Windows/Linux engine optimization pass**
     whenever no-dGPU floor laptops approach or exceed `5 s` p95 (CPU AVX2
     vs Vulkan iGPU selection, threadpool sizing, `n_ubatch`, prefill/state
     reuse tuning, and any `R3-01`-approved quantization/model profile
     adjustment while preserving `MODEL-05` numerical parity `<= 0.01`),
     logging every before/after delta in `docs/measurements/history/`.

## Verification and acceptance

- All `R3-01`-admitted desktop engine profiles build cleanly from one
  `crates/ggml-sys`, pass `MOD-01`, `BUILD-01`, `TOK-02`, and `MODEL-05`
  parity checks, and meet the `<= 5 s` p95 EN+PL latency budget and memory caps
  on owned `floor-windows` and `floor-linux` hardware (`PERF-13`).
- Inline behavioral tests (`@task-R3-02`, `@REQ-CROSS-PLATFORM-LIMITS`,
  `@REQ-PLATFORM-FLOOR`) verify ISA/memory admission and artifact contracts.

## Stop conditions

Do not start before `R3-01` is owner-approved. Keep Android `arm64` engine work
isolated in `R3-06`; do not add BYOM, MoE, or training features. Any unowned
target must stay `build-only` ("not measured").
