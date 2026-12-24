---
name: engine-perf-matrix
description: Use before pushing any R2 change in unpolar-inference that touches an engine path listed by gate PERF-13 (architecture section 20.3). Builds every profile, runs every engine configuration per declared language (en, pl, ...) with its tokenizer against its profile/workload limits and hardware TCB residuals (TCB-01) on its device from the pool, compares each (configuration x language) row with its own baseline and blocks the push when any required row regresses, breaches a config limit (PERF-13), or exceeds contract/hardware-tcb.yaml (TCB-01). Never edits budgets, tolerances, TCB axioms, or baselines.
---

# engine-perf-matrix (draft)

Draft for `github.com/bajor/unpolar-inference`, R2 only. Rules come from
ADR-0076, gate PERF-13 and section 29.5.1 of the architecture. Card
PERF-R2-02 adds the `cargo xtask perf-matrix` commands and qualifies this
skill; until they exist, report each step as "not available".

## Terms

- **Configuration:** one profile, backend, tokenizer engine, model, declared
  languages (`en`, `pl`, ...) and device from `engine-perf-matrix.yaml`, for
  example `ios-decision/ggml-cpu-accelerate/bpe/pico-t/floor-mobile`, tested
  against that profile's limits (`n_ctx`, `storage_char_limit`,
  `min_post_token_allowance`, `item_latency_p95_max_ms`, `engine_peak_mib`).
- **Baseline:** the last passing `main` record of the same
  `(configuration × language)` row (and the same GPU type on a GPU). Never
  another configuration's or language's record.
- **`run`:** `required` (owned device; a run must exist per declared language
  and a regression or config-limit breach fails), `optional` (recorded and
  reported per language, never blocking), `build-only` (no device in the pool).

## Steps

1. **Scope.** List the changed paths against the merge base and match them
   against the engine paths that gate PERF-13 lists in architecture section
   20.3. If none matches, stop and report "engine-perf-matrix not
   applicable" with the path list.
2. **Matrix check.** Run `cargo xtask check-config`. It must pass, including
   the matrix rules of PERF-R2-02 item 1.
3. **Device pool.** For each configuration that is not `build-only`, check
   that its device is connected and take the device lab's per-device lock.
   `floor-mobile` is satisfied by the floor iPad or the floor iPhone. A
   missing `required` device stops the skill as blocked; a missing
   `optional` device is reported "not run". Start no RunPod pod without the
   owner-approved GPU-hour budget named in the run manifest.
4. **Build.** Run `cargo xtask build --config <profile>` and
   `cargo xtask verify-artifact` for every profile (BUILD-01). A failed
   build fails the skill.
5. **Measure.** Run `cargo xtask perf-matrix run`. It measures every
   active configuration with a device **per declared language (`en`, `pl`, ...)**
   with that configuration's tokenizer and profile limits under the section
   29.8 protocol and writes one HIST-01 entry per `(configuration × language)`
   including 4-phase breakdown (`tokenize_ms`, `rust_graph_and_bind_ms`,
   `ggml_compute_ms`, `state_copy_and_readout_ms`), `ru_majflt`,
   `cold_to_warm_ratio`, and C/C++ `hot_path_iter_10_to_100_footprint_delta_kib`
   (ADR-0084).
6. **Compare.** Run `cargo xtask perf-matrix compare`. Every
   `(configuration × language)` row is compared with its own baseline only,
   checked against the **dual-baseline slow-creep guard** (cumulative delta vs
   last release / `ENG-05` anchor `<= 5.0%`), reports the reference delta vs
   frozen R1 `B0`, checks its profile's caps and prompt-fit limits, and
   verifies blocking gate `TCB-01` (`measured_residual_mib = engine_peak_mib -
   certified_arena_mib <= total_tcb_mib` in `contract/hardware-tcb.yaml`,
   `tcb_headroom_mib >= 0`, default `libmalloc` `malloc_zone_statistics`, and
   `hot_path_iter_10_to_100_footprint_delta_kib <= 16`, ADR-0080, ADR-0084).
7. **Decide.** The change passes only when every `required`
   `(configuration × language)` row was measured and is `pass`. A `regressed`,
   `over-budget`, `tcb-exceeded`, `missing`, `no-baseline` or `no-tolerance`
   row of a `required` entry fails it: fix the change and measure again. An
   `optional` row's regression is reported with its delta and does not block.
   The failing records stay in the history.

## Report

Paste this table into the final message, one row per `(configuration × language)`:

| Configuration | Lang | Run | Device | Prefill p95 | Latency p95 | Post tok / fit | Load | Engine peak | Arena / TCB residual | MODEL-05 | Baseline | Delta | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `<id>` | `en` / `pl` | `required` / `optional` | measured device | ms | ms | tokens / headroom | ms | MiB | arena / residual / TCB headroom MiB | max prob diff | commit | % per metric | `pass` / `regressed` / `over-budget` / `tcb-exceeded` / `missing` / `no-baseline` / `no-tolerance` / `reported` / `not measured` |

Below it, list the `build-only` and unrun `optional` configurations as
"not measured", with the reason.

## Never

- Average, sum or pick the best of several configurations or languages (for
  example, averaging English and Polish). Each `(configuration × language)`
  row passes or fails on its own.
- Compare a row with another configuration's or language's baseline, or a GPU
  run with a baseline from another GPU type.
- Change a budget, `max_regression_pct`, the MODEL-05 tolerance or a baseline
  to make a configuration pass. Report the conflict instead.
- Report a `build-only` or unrun configuration as passing.

## Acceptance

Every `(configuration × language)` has a row; every `required` row was
measured and passed; every `optional` regression is reported with its delta;
the HIST-01 entries exist for the measured commit.
