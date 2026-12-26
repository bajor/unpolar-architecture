---
name: engine-perf-matrix
description: Use on R2 main, perf/*, bump/*, nightly, release, and pre-ENG-05 engine changes in unpolar-inference touching a path listed by gate PERF-13 (architecture section 20.3). Builds every active profile (activation_release <= current_release), runs every active engine configuration per declared language (en, pl, ...) with its tokenizer under the thermal-canary N>=20 benchmark protocol, compares each row with its own baseline plus milestone cumulative_anchor, and blocks on regression, cumulative drift, budget breach, or TCB-01 failure. Never edits budgets, tolerances, TCB axioms, or baselines.
---

# engine-perf-matrix (draft)

Draft for `github.com/bajor/unpolar-inference`, R2+. Rules come from ADR-0076,
ADR-0084, ADR-0085, gate PERF-13, `perf-matrix-record.schema.json`, and
section 29.5.1 of the architecture. Card PERF-R2-02 adds
`cargo xtask perf-matrix` and qualifies this skill; until they exist, report
each step as "not available". Local routine feature `pre-push` stays fast and runs `check-config` +
`check-modularity` (`MOD-01`) + `BUILD-01` (never full `FORM-02`, which runs in
PR Stage `B` and via `verify-engine-formal` on covered files; `FV-A09`), while
the full physical matrix runs on `main`, `perf/*`, `bump/*`, nightly, release,
and pre-`ENG-05`.

## Terms

- **Active configuration:** one profile, backend (matching canonical IDs in
  `engine-build-config.yaml`, e.g., `backend-ggml-cpu` with optional
  `backend_options: { blas: apple-accelerate }`, `backend-ggml-metal`, or R4
  `backend-ggml-cuda`), tokenizer engine, model, declared languages (`en`,
  `pl`, ...), and device from `engine-perf-matrix.yaml` whose
  `activation_release <= current_release` (skipping R4 CUDA profiles in R2).
- **Baseline:** the last passing `main` record of the same `(configuration ×
  language)` row (and same GPU type on a GPU).
- **Milestone `cumulative_anchor`:** explicit owner-approved tag/SHA in
  `POL-01`-protected `engine-perf-matrix.yaml` (initialized at `ENG-05`, never
  auto-advancing on `REL-02` MINOR tags).

## Steps

1. **Scope.** List changed paths against the merge base and match them against
   gate PERF-13 paths in architecture section 20.3. If none matches, report
   "engine-perf-matrix not applicable" and exit 0.
2. **Matrix & modularity check.** Run `cargo xtask check-config` and
   `cargo xtask check-modularity` (`MOD-01`). Both must pass, including
   PERF-R2-02 item 1 and `activation_release` filtering.
3. **Device pool.** For each active configuration that is not `build-only`,
   verify its device is connected and take the device lab's per-device lock
   (one device per lock call: `--device floor-mobile` or `--device floor-mac`).
   A missing `required` device blocks; a missing `optional` device is reported
   "not run". Never start a RunPod pod without an owner-approved GPU-hour budget.
4. **Build.** Run `cargo xtask build --config <profile>` and
   `cargo xtask verify-artifact` for every **active** profile (`BUILD-01`).
5. **Measure.** Run `cargo xtask perf-matrix run`. It runs every active
   configuration per declared language under `benchmark_protocol` (`warmup >= 3`,
   `measured >= 20`, 3 fresh processes, inter-row cooldown + `±5%` canary
   thermal gate, wireless `devicectl` `systemCrashLogs` + on-device timestamp
   verification) and writes one `record_stage: "raw"` entry conforming to
   `perf-matrix-record.schema.json` per `(configuration × language)` with
   `phase_timings_us`, `item_latency_p95_ms`/`p99_ms`,
   `worst_case_3x313_pl_p95_ms`/`p99_ms`, `model_load_cold_ms`/`warm_ms`,
   post-warmup `ru_majflt`, `cold_to_warm_ratio`, `mtl_current_allocated_mib` +
   `wired_memory_delta_mib` + `MTL0` GPU proof (macOS), Arena/TCB split
   (non-null on `ios-decision`/`macos-decision`), split
   `native_alloc_stability` (`malloc_zones_delta_{10,100}_to_200_kib` and
   `phys_footprint_delta_{10,100}_to_200_kib` `<= max_jitter_kib`), and
   `model05_max_abs_centered_option_logit_diff` + `model05_max_abs_prob_diff`.
6. **Compare.** Run `cargo xtask perf-matrix compare --enforce-tcb01`. Emits
   `record_stage: "scored"` records, checks per-row delta vs last passing
   `main` under `perf/perf-matrix-baselines/`, per-metric cumulative drift vs
   milestone `cumulative_anchor` (`+5%` latency, `+1.0 MiB` iOS / `+10.0 MiB`
   macOS RAM, `+25.0 ms` warm load), reference delta vs frozen R1 `B0`,
   profile/prompt-fit/tail caps, and blocking gate `TCB-01` against
   `formal/hardware-tcb.yaml` (`tcb_headroom_mib >= 0`, `0 B` Rust alloc,
   backend-aware `malloc_statistics_t.size_in_use` + `ledger_phys_footprint`
   bounded-delta check, `@autoreleasepool` on Metal).
7. **Decide.** The change passes only when every active `required`
   `(configuration × language)` row was measured and is `pass`. Any `regressed`,
   `cumulative-drift`, `over-budget`, `tcb-exceeded`, `tail-cap-exceeded`,
   `parity-failed`, `missing`, `missing-anchor`, `no-baseline`, or
   `no-tolerance` verdict on a `required` row fails the run.

## Report

Paste this table into the final message, one row per active `(configuration × language)`:

| Configuration | Lang | Run | Device | Prefill / Latency p95 (p99) | Phases (`_us`) | `ru_majflt` / Cold:Warm | Post tok / fit | Load (cold/warm) | Engine peak | Arena / TCB residual | MODEL-05 (prob / centered logit) | Baseline & Delta | Cumul. vs Milestone | Ref vs R1 `B0` | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `<id>` | `en` / `pl` | `required` / `optional` | measured device | ms | tok/bind/pre/cp/q/ro/sync | count / ratio | tokens / headroom | ms | MiB | arena / residual / TCB headroom MiB | diff / diff | sha / % | % or MiB | % or MiB | `pass` / `regressed` / `cumulative-drift` / `over-budget` / `tcb-exceeded` / `tail-cap-exceeded` / `parity-failed` / `missing` / `missing-anchor` / `no-baseline` / `no-tolerance` / `reported` / `not measured` |

Below it, list `build-only`, R4-deferred, and unrun `optional` configurations
as "not measured", with the reason.

## Never

- Average, sum, or pick the best of several configurations or languages.
- Compare a row with another configuration's or language's baseline.
- Change a budget, `max_regression_pct`, `cumulative_anchor`, or baseline to
  make a configuration pass.
- Report a `build-only` or unrun configuration as passing.
