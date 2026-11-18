---
name: perf-check
description: Use before finishing any change under features/content-filtering, features/model-management, features/local-training (model export), perf/ or platform/apple, or any change that adds a cache, buffer, model, runtime setting, native message, timer or listener to the Safari extension. Runs the static and deterministic performance gates, keeps the memory ledger and runtime envelope honest, and reports the numbers. Never edits caps, budgets or the envelope.
---

# perf-check (draft)

Draft for the unpolar monorepo. Rules come from `docs/architecture/29-device-performance.md`
and `30-inference-placement.md`. The `make` targets are proposed in bootstrap
PRs [2/8] and [4/8]; until they exist, report each step as "not available".

This is the full-V1 draft, not the qualified R1 skill. For R1, follow section
29.8.1 and PERF-09 before trail creation/publication/update, including all required
physical evidence. The not-applicable and CI-deferral steps below cannot waive
that rule. Task 026b adapts and exercises the product-local version; until then,
use the authoritative native procedure, not a claim that this draft was qualified.

## Hardware constraints this skill protects

| Profile | Peak handler footprint cap | Model artifact cap | Measured basis |
|---|---:|---:|---|
| `ios-encoder` (iPhone, iPad) | 130 MB | 32 MB, all shapes together | Limit 188.7 MB, enforced by kernel kills |
| `macos-decision` (Mac) | 730 MB | 900 MB | Kernel-reported limit 1,048.6 MB |

## Steps

1. Run `make impact`. If it reports no module in the perf closure (every
   module with `device_perf: true` in `modules.yaml` and every module those
   depend on), stop and report "perf-check not applicable".
2. Run `make check-fast`. MODEL-01, PERF-03, PERF-04, PERF-05, BUDGET-03 and
   LIC-01 must pass.
3. Run `make check`. PERF-06 (work counts), PERF-08 (runtime envelope) and
   BUDGET-01 (no request over its model's request token limit) must pass.
4. Update the ledger. For each new allocation that can live in the handler,
   add an entry to `perf/memory-ledger.yaml`: `kind`, `charge` (`steady` or
   `transient`), `load` (the model load that allocates it, if any; the load
   guard reserves these entries), `max_bytes`, `source`. Without a
   measurement, write `source: estimate` and say so in the report. For a
   mapped file, set `mapped_file_bytes` and set `max_bytes` to the load
   increment only.
5. Build runtime settings only through `RuntimeSettings.fromEnvelope(profile)`.
   If the change needs anything outside the envelope (another shape, compute
   unit, context size, thread count or sequence count), stop. It needs a
   `device-perf` run and a protected change to `perf/budgets.yaml`.
6. Review the hot path with this checklist:

   ```text
   for each changed function on the classify path:
     no sendNativeMessage outside the batching module          (PERF-05)
     no model file read into memory; weights stay mapped       (PERF-08)
     shapes only from the envelope                             (PERF-08)
       ios-encoder: batch 1 or 8, 128 tokens
       macos-decision: the model's request budget (sequences times request
       token limit at most n_ctx; request token limit at most n_ubatch)
     off-screen and stale items cancelled before the native call
     every cache is a BoundedCache with a ledger entry         (PERF-03)
     one serial model executor; no parallel loads or batches
     in-flight marker written before and removed after a batch
   ```

7. If a model artifact or its export code changed, run the
   `model-artifact-check` skill.
8. If the change can alter on-device memory or latency (runtime, model,
   batching, governor, handler code), state whether `device-perf` ran. If it
   did not, write "device benchmark not run; Buildkite runs PERF-01 on the floor
   devices".

## Report

Paste this table into the final message:

| Check | Result |
|---|---|
| MODEL-01, PERF-03, PERF-04, PERF-05, BUDGET-03, LIC-01 | pass or fail, with the failing line |
| PERF-06, PERF-08, BUDGET-01 | pass or fail |
| Ledger per profile | steady sum + largest transient, against the cap |
| Estimates added | entry IDs, or "none" |
| Device benchmark | ran (link) or not run |

## Never

- Change a cap, budget, envelope value, ledger cap or test to make a check
  pass. Report the conflict instead.
- Use Core ML `cpuAndGPU` or `all` on iOS, llama.cpp weight repacking or
  `mlock`, or read a model file into memory.
- Report a sampled footprint maximum as a peak.

## Acceptance

All listed gates pass locally, the ledger covers every new allocation, the
report table is complete, and every unmeasured value is labeled as an
estimate.
