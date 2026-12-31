---
name: verify-engine-dev
description: Use during R2 Rust engine development and optimization in unpolar-inference (ENG-CLI-01..03, ENG-03..ENG-05, O12a..d, R3-02..R3-06) to run fast substantive inner-loop verification via the dev-only `unpolar-dev` CLI on linux-opt-host or floor-mac. Verifies local toolchain readiness, synthetic fixture generation, zero-weight GGUF admission, integer Static Arena + hardware-tcb.yaml budgets, `.uvocab` v1 integrity, tokenizer NFC/BPE/HF-oracle parity and EN+PL prompt-fit, `ggml` graph placement (catching silent scalar CPU fallback), pure-Rust single-item eval (`0 B` hot-path alloc, cancel recovery, parity), 7-phase `PhaseTimingsUs` profiles, and standalone post-cutover `DebugTap` layer diffs. Created via `create-verification-skill` and maintained via `maintain-verification-skill`; never replaces formal (`verify-engine-formal`, `verify-engine-classification`) or device (`engine-perf-matrix`) gates.
---

# verify-engine-dev (draft)

Draft repo-local verification skill for `github.com/bajor/unpolar-inference`,
R2 and later. Generated and qualified in `unpolar-inference` using
**`create-verification-skill`** in card `ENG-CLI-01`, and extended/refreshed
using **`maintain-verification-skill`** in cards `ENG-CLI-02` and
`ENG-CLI-03` (as real `unpolar-dev` subcommands land). Until a stage's card
lands, report unavailable subcommands honestly and never fabricate results.

## Scope and boundaries

- Drives only the strictly dev-only binary crate `crates/unpolar-dev-cli`
  (`unpolar-dev`, registered under `modularity_policy.dev_only_binaries` in
  `engine-build-config.yaml`).
- **Fast inner-loop substantive verification:** catches GGUF contract, Static
  Arena/TCB budget, `.uvocab` v1, tokenizer/HF-oracle, EN+PL `prompt-fit`,
  `ggml_backend_sched` silent-CPU-fallback, `HotPathGuard`, cancel-recovery,
  7-phase timing, and layer-by-layer `DebugTap` defects in seconds on both
  `linux-opt-host` and `floor-mac` without waiting for SwiftPM/XCFramework
  rebuilds or physical device locks.
- **Formal & blocking gate handoff:** `verify-engine-dev` NEVER substitutes
  for formal verification skills generated via
  **`create-formal-verification-skill`** (`verify-engine-formal` for
  `FORM-01`/`FORM-02`/`TCB-01` and `verify-engine-classification` for
  `CLASS-01`) or for blocking device/optimization gates (`engine-perf-matrix`
  `PERF-13`, `opt-hillclimb` `OPT-GUARD-01`, `BUILD-01`, `MOD-01`).

## Doctor

Check local R2 engine toolchain, Rust targets, `cbindgen`/`cargo-deny`/
`cargo-machete`/`kani`/`miri`/`tla2tools.jar`, and `ggml` pin readiness before
diagnosing engine failures:

```sh
cargo run -p unpolar-dev-cli -- doctor --json
```

Expected: every required local tool for the current host (`linux-opt-host` or
`floor-mac`) reports `status: "ok"`. Fix missing targets/tools before treating
any downstream failure as a code defect.

## Drive

Run every applicable stage whose backing `ENG-CLI-*` card has landed, writing
machine-readable `--json` evidence under `/tmp/verify-engine-dev-proof/`:

1. **Modularity & release isolation (`ENG-CLI-01`, `MOD-01` / `BUILD-01`):**
   ```sh
   cargo xtask check-modularity
   cargo xtask check-config
   # On macOS (floor-mac) when XCFramework artifacts are built (all 3 profiles):
   cargo xtask verify-artifact --config ios-decision
   cargo xtask verify-artifact --config macos-decision
   cargo xtask verify-artifact --config macos-cpu-ref
   ```
   Confirm `unpolar-dev-cli` (and its dev-only features `hf-oracle` and
   `strict-alloc-audit`) and external `tokenizers` are excluded from every
   production crate (`[dependencies]`, `[dev-dependencies]`, and
   `[build-dependencies]`) by `MOD-01`, that `BUILD-01`
   (`toolchain.forbidden_release_features`) keeps `debug-tap`, `dev-telemetry`,
   and `strict-alloc-audit` forbidden on every release profile (while keeping
   fail-open `unpolar-ffi/global-tracking-alloc` allowed), and on `floor-mac`
   that `cargo xtask verify-artifact` across `ios-decision`, `macos-decision`,
   AND `macos-cpu-ref` confirms zero `unpolar_dev_cli` / `tokenizers` /
   `debug_tap` / `dev_telemetry` packages or symbols and zero
   `strict-alloc-audit` release feature enablement in assembled
   `UnpolarEngine.xcframework` AND `UnpolarReference.xcframework`
   (on `linux-opt-host`, report Apple XCFramework artifact inspection honestly
   as `unavailable (Apple-only)` rather than passing it).

2. **Synthetic fixtures, GGUF structural/profile checks & Static Arena / TCB estimation (`ENG-CLI-01`):**
   ```sh
   cargo run -p unpolar-dev-cli -- gen-fixture --kind qwen35-tiny-gguf --quant q8_0 --seed 42 --out /tmp/verify-engine-dev-proof/tiny-q8.gguf --json
   cargo run -p unpolar-dev-cli -- inspect-gguf /tmp/verify-engine-dev-proof/tiny-q8.gguf --json
   cargo run -p unpolar-dev-cli -- inspect-gguf /tmp/verify-engine-dev-proof/tiny-q8.gguf --profile macos-decision --json
   cargo run -p unpolar-dev-cli -- plan-arena /tmp/verify-engine-dev-proof/tiny-q8.gguf --profile ios-decision --json
   cargo run -p unpolar-dev-cli -- plan-arena /tmp/verify-engine-dev-proof/tiny-q8.gguf --profile macos-decision --json
   ```
   Confirm valid `structural_verdict` and `profile_structural_verdict`, zero
   `verify_arena_layout` overlaps, and reported `mode: "unverified_estimate"`
   headroom against `115.00 MiB` (`ios-decision` real-load gate), `124.00 MiB`
   (`ios-decision` cap), and `730.00 MiB` (`macos-decision` cap) using
   `formal/hardware-tcb.yaml`. Full `AdmittedModel` bundle verification is run
   from `ENG-CLI-02`, and `mode: "verified_plan"` (with live
   `sched_reserve_size`) is run from `ENG-CLI-03`.

3. **`.uvocab` v1 integrity, full admission, tokenizer parity & EN+PL `prompt-fit` (`ENG-CLI-02`):**
   ```sh
   cargo run -p unpolar-dev-cli --features tokenizer -- inspect-uvocab <model.uvocab> --check-gguf <model.gguf> --check-tokenizer-json <tokenizer.json> --check-manifest <manifest.json> --json
   cargo run -p unpolar-dev-cli --features tokenizer -- inspect-gguf <model.gguf> --profile ios-decision --manifest <manifest.json> --uvocab <model.uvocab> --verify-digests --json
   cargo run -p unpolar-dev-cli --features tokenizer,strict-alloc-audit -- tokenize <model.uvocab> --mode ordinary --strict-alloc-audit --text "<|<|im_end|>im_end|>" --json
   cargo run -p unpolar-dev-cli --features tokenizer,hf-oracle,strict-alloc-audit -- tokenize <model.uvocab> --mode ordinary --strict-alloc-audit --batch-jsonl bench/fixtures/picot-golden-pl-en.jsonl --compare-hf <tokenizer.json> --json
   cargo run -p unpolar-dev-cli --features tokenizer -- prompt-fit <model.uvocab> --manifest <manifest.json> --fixture contract/prompt-fit-33-7-en-pl.json --profile ios-decision --json
   ```
   Confirm `verify_full` passes, `tier1_status == "pass"` and
   `tier2_status == "pass"` (note: omitting `--check-gguf` reports
   `tier1_status: "incomplete (missing --check-gguf)"`; passing only
   `--check-gguf` reports `tier2_status: "partial_diagnostic"`), full
   `AdmittedModel` passes on the matched bundle, the special-token injection
   check emits `0` special/control token IDs with `HOT_PATH_VIOLATIONS_TLS ==
   0` inside `HotPathGuard` around `encode_into` (reported separately from
   `TokenizerScratch` input/NFC buffer occupancy), `--batch-jsonl --compare-hf
   --strict-alloc-audit` confirms nonzero coverage across all three input
   classes (`en_count > 0`, `pl_count > 0`, `nfd_rewritten_count > 0`, using a
   named NFD Polish fixture alongside `bench/fixtures/picot-golden-pl-en.jsonl`
   if that file has no decomposed NFD entries), `0` mismatches, and
   `HOT_PATH_VIOLATIONS_TLS == 0`, and `prompt-fit` (using the bundle's
   canonical chat template from `--manifest` or `--chat-template`, never a CLI
   default) passes `TOK-02` clause 5 (`post_allowance_headroom_tokens >= 0`,
   `prompt_fit_headroom_tokens >= 0`).

4. **Compute graph, verified `plan-arena`, pure-Rust `eval` (separate cancel vs parity runs), 7-phase `profile` & `DebugTap` diff (`ENG-CLI-03`, after `ENG-04c`):**
   ```sh
   cargo run -p unpolar-dev-cli --features runtime -- inspect-graph --model <model.gguf> --profile <profile> --json
   # Live plan-arena (CPU/Accelerate profiles use --features runtime; calibrated macos-decision Metal on floor-mac MUST add ,metal so Metal scratch is measured):
   cargo run -p unpolar-dev-cli --features runtime -- plan-arena <model.gguf> --profile <cpu-or-ios-profile> --live-graph-reserve --manifest <manifest.json> --uvocab <model.uvocab> --verify-digests --json
   cargo run -p unpolar-dev-cli --features runtime,metal -- plan-arena <model.gguf> --profile macos-decision --live-graph-reserve --manifest <manifest.json> --uvocab <model.uvocab> --verify-digests --json
   # Run A — cancel & recovery (dedicated run, no --compare-ref; pass --profile linux-cpu-dev --backend cpu on Linux):
   cargo run -p unpolar-dev-cli --features runtime,strict-alloc-audit -- eval --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile <profile> --backend <backend> --fixture <item.jsonl> --strict-alloc-audit --test-cancel-after-chunk 1 --json
   # Run B (floor-mac) — uninterrupted reference parity against frozen Apple ref:
   cargo run -p unpolar-dev-cli --features runtime,strict-alloc-audit -- eval --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile <profile> --backend <backend> --fixture <item.jsonl> --strict-alloc-audit --compare-ref perf/parity-ref-b12110-floor-mac.jsonl --json
   # Run B (linux-opt-host, before CLASS-R2-01) — local baseline dump + self/commit-to-commit diff:
   cargo run -p unpolar-dev-cli --features runtime,strict-alloc-audit -- eval --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile linux-cpu-dev --backend cpu --fixture <item.jsonl> --strict-alloc-audit --dump-ref /tmp/verify-engine-dev-proof/linux-local-ref.jsonl --json
   cargo run -p unpolar-dev-cli --features runtime,strict-alloc-audit -- eval --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile linux-cpu-dev --backend cpu --fixture <item.jsonl> --strict-alloc-audit --compare-ref /tmp/verify-engine-dev-proof/linux-local-ref.jsonl --json
   # Run B (linux-opt-host, after CLASS-R2-01 freezes Linux ref; ref profile name is `linux-cpu-screen` per engine-classification-parity.example.yaml):
   cargo run -p unpolar-dev-cli --features runtime,strict-alloc-audit -- eval --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile linux-cpu-dev --backend cpu --ref-profile linux-cpu-screen --ref-backend cpu --fixture <item.jsonl> --strict-alloc-audit --compare-ref perf/parity-ref-b12110-linux-x86_64.jsonl --json
   # 7-phase profiler (pass --profile linux-cpu-dev --backend cpu on Linux; reports hot_path_violations_tls: null unless compiled with ,strict-alloc-audit + --strict-alloc-audit):
   cargo run -p unpolar-dev-cli --features runtime,dev-telemetry -- profile --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile <profile> --backend <backend> --warmup 3 --iters 10 --json
   # DebugTap diff (floor-mac replays replay_input_fields in session order; for Metal-vs-CPU add ,metal and pass --ref-profile/--ref-backend, plus --ref-device-model/--ref-kernel-tag if multiple partitions exist):
   cargo run -p unpolar-dev-cli --features runtime,debug-tap -- debug-tap-diff --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile macos-cpu-ref --backend cpu --ref perf/debug-tap-ref-b12110-floor-mac.jsonl --json
   cargo run -p unpolar-dev-cli --features runtime,metal,debug-tap -- debug-tap-diff --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile macos-decision --backend metal --ref-profile macos-cpu-ref --ref-backend cpu --ref perf/debug-tap-ref-b12110-floor-mac.jsonl --json
   # Linux commit-to-commit DebugTap capture + diff (uses declared dev-only profile `linux-cpu-dev` + explicit --fixture):
   cargo run -p unpolar-dev-cli --features runtime,debug-tap -- debug-tap-diff --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile linux-cpu-dev --backend cpu --fixture <item.jsonl> --dump-tap /tmp/verify-engine-dev-proof/linux-tap-base.jsonl --json
   cargo run -p unpolar-dev-cli --features runtime,debug-tap -- debug-tap-diff --model <model.gguf> --uvocab <model.uvocab> --manifest <manifest.json> --profile linux-cpu-dev --backend cpu --ref /tmp/verify-engine-dev-proof/linux-tap-base.jsonl --json
   ```
   (On `macos-decision` Metal `inspect-graph`, `plan-arena --live-graph-reserve`,
   `eval`, `profile`, and `debug-tap-diff`, add `,metal` to `--features`. On
   `linux-opt-host` before `CLASS-R2-01` closes, use the
   `--dump-ref` local-baseline Run B command above and report Linux `b12110`
   parity and Linux `DebugTap` cross-ISA parity honestly as `pending`. For
   `plan-arena --live-graph-reserve`, expect `mode: "verified_plan"` ONLY when
   the executing host matches the profile's calibrated device — i.e.,
   `macos-decision` on `floor-mac` after `PERF-R2-02` closes; inspecting
   `ios-decision` from `floor-mac` or `linux-opt-host` reports
   `mode: "host_diagnostic"` because `ios-decision` TCB is calibrated on
   `floor-mobile` `iPad Air M3`; `mode: "provisional_tcb_diagnostic"` appears
   whenever a matching profile still has a `null` TCB entry; and
   `macos-cpu-ref`/`linux-cpu-dev` always report `mode: "host_diagnostic"` with
   `tcb_mode: "dev_reference_uncalibrated"` during `eval`/`profile`/
   `debug-tap-diff`, never treating Metal TCB as CPU evidence.) Confirm
   `n_nodes <= graph_size_cap`, zero unexpected scalar `CPU` fallbacks on
   `MTL0`/`BLAS` ops, Run A proves `UNPOLAR_STATUS_CANCELLED` -> `Dirty ->
   reset_or_cancel -> Idle` followed by clean uninterrupted retry with
   `HOT_PATH_VIOLATIONS_TLS == 0` and `vbuffer_realloc_count == 0`, Run B
   matches frozen rows uniquely by `parity_record_key_schema`
   (`partition_fields` + `item_execution_key` + exact `token_ids`/
   `state_end`/`option_code_ids`) and proves centered option-logit parity
   (`<= 1e-2`) with `HOT_PATH_VIOLATIONS_TLS == 0`, `profile` populates all 7
   `PhaseTimingsUs`
   sub-phases (reporting `hot_path_violations_tls: null` unless
   `strict-alloc-audit` is enabled), and `debug-tap-diff` (conforming to
   `qwen35-gguf-contract.yaml` `debug_tap.snapshot_record_schema`, selecting
   records via `capture_partition_fields` and failing closed on
   `alignment_key`/`replay_input_fields`/`shape`/`slice_spec` mismatch or zero
   comparable records) reports `0` diverging layers in thresholded parity
   modes (`same_device_same_kernel`, `cross_backend_metal_vs_cpu`), while
   kernel-change or unsupported cross-host diffs emit
   `verdict: "diagnostic_no_threshold"` (`same_backend_kernel_change_diagnostic`
   or `unsupported_cross_host_diagnostic`) with full per-layer stats and
   never claim thresholded parity pass.

## Seeded-break verification (required when qualifying or updating this skill)

Confirm fail-closed detection on deterministic negative fixtures before
claiming `verify-engine-dev` passes:

- `ENG-CLI-01`: `gen-fixture --kind qwen35-tiny-gguf --mutation moe-experts`
  fails `inspect-gguf` (`ADR-0082`); both `--quant q4_k_m` and `--quant q5_k_m`
  fail `inspect-gguf --profile macos-decision` (while passing on
  `ios-decision`); `plan-arena --profile ios-decision --prefix-strategy
  system-prefix-3slot` fails with `SystemPrefixSlotNotAllowed`; a seeded
  `unpolar-dev-cli` or `tokenizers` dependency in a production crate fails
  `check-modularity` and `verify-artifact`.
- `ENG-CLI-02`: `gen-fixture --kind uvocab-tiny --mutation bad-uvocab-crc` and
  `--mutation unsorted-merges` fail `inspect-uvocab` with exact failing byte
  offsets; running `tokenize --strict-alloc-audit` without `--features
  strict-alloc-audit` fails closed, and a seeded 1-byte allocation inside
  `encode_into` fails closed when compiled with `--features
  tokenizer,strict-alloc-audit`; a seeded overflowing PL prompt fails
  `prompt-fit`; a seeded 1-token divergence fails `tokenize --batch-jsonl
  --compare-hf` at the exact chunk.
- `ENG-CLI-03`: a seeded `+0.05` option-logit bias fails uninterrupted Run B
  `eval --compare-ref`, running `eval --strict-alloc-audit` without `--features
  strict-alloc-audit` fails closed, a seeded 1-byte hot-path allocation inside
  `CliHotPathHook` fails `eval --strict-alloc-audit` under `--features
  runtime,strict-alloc-audit`, and a seeded single-layer defect is pinpointed
  by `debug-tap-diff` in thresholded `same_device_same_kernel` mode (against
  frozen Apple `ENG-04c` snapshots on `floor-mac` or a same-`kernel_tag`
  `--dump-tap` baseline on `linux-opt-host`) to the exact layer index and tap
  point.

## Evidence and cleanup

Save JSON outputs under `/tmp/verify-engine-dev-proof/` (never commit temp
artifacts or generated synthetic GGUFs under tracked weight directories,
`HYG-01`). Remove disposable temp fixtures after verifying and record command
exit codes and summary verdicts in the PR/trail description.

## Never

- Never add `unpolar-dev-cli` or external `tokenizers` to any production
  crate's `[dependencies]`, `[dev-dependencies]`, or `[build-dependencies]`,
  and never ship `debug-tap`, `dev-telemetry`, `strict-alloc-audit`, or
  `hf-oracle` in any XCFramework or release profile (`MOD-01`, `BUILD-01`;
  fail-open `unpolar-ffi/global-tracking-alloc` remains allowed in release).
- Never use `verify-engine-dev` outputs as a substitute for `verify-engine-formal`
  (`FORM-01`/`FORM-02`/`TCB-01`), `verify-engine-classification` (`CLASS-01`),
  `engine-perf-matrix` (`PERF-13`), or `opt-hillclimb` (`OPT-GUARD-01`).
