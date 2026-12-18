---
name: engine-perf-matrix
description: Use before pushing any R2 change in unpolar-inference that touches the Rust engine workspace, a backend adapter, the ggml pin, the tokenizer, the build configurator, a build profile or engine-perf-matrix.yaml. Builds every profile, runs every engine configuration on its device from the pool, compares each with its own baseline and blocks the push when any configuration regresses (PERF-13). Never edits budgets, tolerances or baselines.
---

# engine-perf-matrix (draft)

Draft for `github.com/bajor/unpolar-inference`, R2 only. Rules come from
ADR-0076, gate PERF-13 and section 29.5.1 of the architecture. Card
PERF-R2-02 adds the `cargo xtask perf-matrix` commands and qualifies this
skill; until they exist, report each step as "not available".

## Terms

- **Configuration:** one profile, backend, tokenizer engine, model and
  device from `engine-perf-matrix.yaml`, for example
  `ios-decision/ggml-cpu-accelerate/bpe/pico-t/floor-ipad`.
- **Baseline:** the last passing `main` record of the same configuration
  (and the same GPU type on a GPU). Never another configuration's record.
- **`run`:** `required` (a run must exist), `optional` (a run counts when it
  exists), `build-only` (no device in the pool).

## Steps

1. **Scope.** List the changed paths against the merge base. If none is in
   the Rust workspace, an adapter, the ggml pin, the tokenizer,
   `engine-build-config.yaml`, `engine-perf-matrix.yaml` or `bench/`, stop
   and report "engine-perf-matrix not applicable" with the path list.
2. **Matrix check.** Run `cargo xtask check-config`. It must pass, including
   the matrix rules of PERF-R2-02 item 1.
3. **Device pool.** For each configuration that is not `build-only`, check
   that its device is connected and take the device lab's per-device lock.
   A missing `required` device stops the skill as blocked; a missing
   `optional` device is reported "not run". Start no RunPod pod without the
   owner-approved GPU-hour budget named in the handoff.
4. **Build.** Run `cargo xtask build --config <profile>` and
   `cargo xtask verify-artifact` for every profile (BUILD-01). A failed
   build fails the skill.
5. **Measure.** Run `cargo xtask perf-matrix run`. It measures every
   configuration with a device under the section 29.8 protocol and writes
   one HIST-01 entry per configuration.
6. **Compare.** Run `cargo xtask perf-matrix compare`. Every configuration
   is compared with its own baseline only.
7. **Decide.** The change passes only when every measured configuration is
   `pass` and every `required` configuration was measured. Any `regressed`,
   `over-budget` or `missing` row fails it: fix the change and measure again.
   The failing records stay in the history.

## Report

Paste this table into the final message, one row per configuration:

| Configuration | Device | Latency p95 | Load | Peak MiB | MODEL-05 | Baseline | Delta | Verdict |
|---|---|---|---|---|---|---|---|---|
| `<id>` | `<device>` | ms | ms | MiB | max diff | commit | % per metric | `pass` / `regressed` / `over-budget` / `missing` / `not measured` |

Below it, list the `build-only` and unrun `optional` configurations as
"not measured", with the reason.

## Never

- Average, sum or pick the best of several configurations. Each one passes
  or fails on its own.
- Compare a configuration with another configuration's baseline, or a GPU
  run with a baseline from another GPU type.
- Change a budget, `max_regression_pct`, the MODEL-05 tolerance or a
  baseline to make a configuration pass. Report the conflict instead.
- Report a `build-only` or unrun configuration as passing.

## Acceptance

Every configuration has a row; every `required` configuration was measured;
no measured configuration regressed or broke its budget; the HIST-01 entries
exist for the measured commit.
