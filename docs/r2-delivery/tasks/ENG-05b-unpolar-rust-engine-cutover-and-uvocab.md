---
type: Issue
id: "ENG-05b"
trail: ENG
repository: github.com/bajor/unpolar
depends_on: ["ENG-05", "ENG-06"]
owner_gate: true
status: Deferred
release: R2
---
# ENG-05b. Product cutover in `unpolar`: MAJOR `DecisionKit` bump, `BasalRuntime` removal, macOS XPC & `.uvocab` v1 provisioning

**[user requirement, 2026-12-24 UTC, [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)]**
Completes the R2 Rust engine cutover in `github.com/bajor/unpolar` after
[ENG-05](ENG-05-replace-llama-cpp-with-the-rust-engine.md) removes
`BasalRuntime`/`LlamaRuntime` and publishes a MAJOR `DecisionKit` release
(`MODEL-08`, `REL-02`). Without this card, `unpolar`'s `pin-bump.yml` refuses
the MAJOR pin bump (`PIN-01`), `model-management` fails to compile on removed
`import BasalRuntime`, and `.appex` lacks pre-compiled `.uvocab` v1 files.

## Read first

- [ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md) and
  [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)
- [ENG-05](ENG-05-replace-llama-cpp-with-the-rust-engine.md),
  [ENG-06](ENG-06-r2-release-holds-no-llama-cpp.md), and
  [REL-R2-01](REL-R2-01-r2-release-signoff-and-cutover-closure.md)
- [`.uvocab` v1 format](../../specs/uvocab-v1-format.md),
  [Unpolar FFI ABI contract](../../specs/unpolar-ffi-abi.md),
  [R2 delivery contract](../../specs/r2-delivery-contract.yaml), and
  [R2 session handoff](../HANDOFF.md)
- [071a Bundled defaults](../../r1-delivery/tasks/071a-fetch-and-bundle-default-models.md),
  [072m macOS XPC service](../../r1-delivery/tasks/072m-macos-persistent-xpc-inference-service.md), and
  [078p Real-load Safari tab pressure](../../r1-delivery/tasks/078p-ios-real-load-jetsam-mmap-qualification.md)
- `REL-01`, `PIN-01`, `DEP-01`, `CFG-01`, `MODEL-02`, `PERF-01`, and `PERF-09`
  in [section 20.3](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **MAJOR `DecisionKit` pin bump (`POL-01`):** update `Package.swift` and
   `Package.resolved` in `github.com/bajor/unpolar` to the `ENG-05` MAJOR
   `DecisionKit` release tag (`PIN-01`). Record the pre-cutover R1 pin SHA in
   [R2 `HANDOFF.md`](../HANDOFF.md) so the pin bump can be rolled back cleanly
   if `078p` or `PERF-09` fails on physical hardware.
2. **Remove `BasalRuntime` references and update `DEP-01` / `CFG-01`:** replace
   all `import BasalRuntime` in `features/model-management/{Adapters,Composition}`
   with the R2 `DecisionKit` Rust runtime facade (`UnpolarEngine` /
   `RustDecisionExecutor`), keeping `InferencePort` and `DecisionEngine`
   contracts unchanged (`DEP-01`, `PURE-01`), update `tools/repo check-graph` /
   `modules.yaml` (`target_release: R2`, omitting R3 `REQ-USER-MODELS` and
   `REQ-IMPORTED-SITES` per `REL-01`), and verify `CFG-01` (Xcode project,
   `Info.plist`, entitlements, and App Group / privacy manifests stay
   synchronized).
3. **Provision `.uvocab` v1 for bundled defaults (`TOK-02`, `MODEL-02`):**
   - Update `tools/repo fetch-artifact` to invoke `decisions compile-uvocab`
     (per [`uvocab-v1-format.md`](../../specs/uvocab-v1-format.md)), pin
     `uvocab_sha256` alongside weights in `perf/bundled-models.lock.json`, and
     include `.uvocab` artifacts in `MODEL-02` integrity verification.
   - Update `UnpolarBundledModel.framework` (`071a`) and `ModelPreparation` /
     `PreparationStamp` so `pico-t` (iOS/iPadOS) and `basal-omni-pico` (macOS)
     ship pre-compiled read-only `.uvocab` v1 files mapped via `mmap` in
     `SafariWebExtensionHandler` and the macOS XPC service (`.appex` never
     compiles `.uvocab` at runtime), and bind `PreparationStamp.tokenizerDigest`
     to `canonical_vocab_sha256` (so any tokenizer or normalizer change
     invalidates stale prepared artifacts).
4. **Cut over macOS XPC service (`072m`), cancellation bridging, & zero
   `llama.cpp` (`ENG-06`):**
   - Link the macOS persistent `.xpc` service against the new `DecisionKit`
     Rust engine (`Metal` embedded via `GGML_METAL_EMBED_LIBRARY=ON`),
     verifying `@rpath` includes `@executable_path/../../../../Frameworks`,
     `UnpolarBundledModel.framework` / shared frameworks use `Do Not Embed` on
     the `.xpc` target (no duplicate model/framework copies inside `.xpc`), and
     `MODEL-02` passes across `.app`, `.appex`, and `.xpc`.
   - Bridge `NSXPCConnection` invalidation/cancellation directly to the
     non-actor `CancelFlag` (`const uint8_t*` atomic byte per
     [`unpolar-ffi-abi.md`](../../specs/unpolar-ffi-abi.md)) so cancelled
     Safari requests abort in-flight inference immediately without waiting on
     actor isolation.
   - Confirm `otool -L` / `nm` (with Mach-O leading-`_` normalization) finds
     zero `LlamaRuntime` / `libllama` links and zero `llama_model_` /
     `llama_init_` / `llama_decode` / `llama_vocab_` symbols in built `.app`,
     `.appex`, and `.xpc` binaries, and pass live `REL-01` (`ENG-06`).
5. **Re-qualify product app & extension on physical floor devices with explicit
   `engine-cutover` `PERF-09` protocol:**
   - Run `PERF-09` (blocking, `floor-mobile` + `floor-mac`), `SMK-01`, local
     `SMK-02` (`npx e2e`), and the `078p` real-load Safari tab-pressure check
     (`12–15` active tabs, `20` sequential posts × `3–5` filters, `< 115 MiB`
     peak, `0` Jetsam kills, bounded `ru_majflt`) on the tightest admitted
     `>= 8 GB` mobile floor (`iPad Air M3`).
   - **Blocking `PERF-09` `engine-cutover` protocol:** hard safety and UX
     ceilings (`<= 124 MiB` iOS cap, `< 115 MiB` `078p` real-load gate,
     `<= 730 MiB` macOS XPC cap, `p95 <= 5,000 ms`) block unconditionally with
     zero exception. Latency and memory deltas vs the R1 `065a` `llama.cpp`
     baseline use an owner-approved `engine-cutover` envelope (`POL-01`: e.g.
     `<= +15%` before `O12`/`O14` or a controlled cutover re-baseline that
     preserves the `065a` reference comparison in the report).
   - Report `product_overhead_mib` (product app/extension/XPC delta over
     standalone `unpolar-inference` CLI/harness) and `xpc_ipc_overhead_ms`
     (round-trip macOS XPC IPC overhead) in the cutover report.
   - **Explicit pin rollback condition:** if `078p` or blocking `PERF-09`
     fails, immediately revert the `DecisionKit` pin in `Package.swift` /
     `Package.resolved` to the pre-cutover R1 pin recorded in
     [R2 `HANDOFF.md`](../HANDOFF.md) and block `ENG-05b` (never leaving
     `unpolar` `main` pinned to a failing cutover).

## Verification and acceptance

- `make check`, `REL-01` (live R2 closure with zero `LlamaRuntime`/
  `LlamaReference`/`BasalRuntime`), `DEP-01`, `CFG-01`, `MODEL-02` (including
  `.uvocab` `uvocab_sha256` and `PreparationStamp.tokenizerDigest ==
  canonical_vocab_sha256`), `SMK-01`, local `SMK-02`, `PERF-09` (under the
  `engine-cutover` protocol on `floor-mobile` + `floor-mac`, reporting
  `product_overhead_mib` and `xpc_ipc_overhead_ms`), and `078p` real-load
  Safari pressure all pass with zero errors.
- macOS `.xpc` passes `@rpath` (`@executable_path/../../../../Frameworks`),
  `Do Not Embed`, and `NSXPCConnection` -> `CancelFlag` cancellation tests.
- No source file, `Package.swift`, or built archive in `github.com/bajor/unpolar`
  references `BasalRuntime`, `LlamaRuntime`, or `LlamaReference`, and zero
  `llama_model_`/`llama_init_`/`llama_decode`/`llama_vocab_` symbols exist in
  built binaries.
- Owner approves the R2 product cutover (recorded in
  [R2 `HANDOFF.md`](../HANDOFF.md)) before `O14` and
  [REL-R2-01](REL-R2-01-r2-release-signoff-and-cutover-closure.md).
