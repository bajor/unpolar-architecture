---
name: perf-check
description: Use before finishing any change under features/content-filtering, features/model-management, perf/ or platform/apple, or any change that adds a cache, buffer, model, runtime setting, native message, timer or listener to the Safari extension. Runs the static and deterministic performance gates, keeps the memory ledger and runtime envelope honest, and reports the numbers. Never edits caps, budgets or the envelope.
---

# perf-check (draft)

Draft for the unpolar monorepo. Rules come from `docs/architecture/29-device-performance.md`
and `30-inference-placement.md`. The `make` targets are added in tasks `P09`, `026a`, and `079`; until they exist, report each step as "not available".

This is the full-V1 draft, not the qualified R1 skill. For R1, follow section
29.8.1 and PERF-09: run physical comparisons on the two required floor devices
(`floor-mobile` — `floor-ipad` or `floor-iphone`, ADR-0065 — plus `floor-mac`)
on `main`, nightly, release and `perf/*` branches (ADR-0064), excluding
`docs-only` changes. Feature PRs run host gates locally and on GitHub Actions;
physical device verification runs on the self-hosted GitHub Actions `device-lab`
runner (`ADR-0070`) on `main`/nightly/release/`perf/*` (never blocking local
`pre-push`). Task P09 creates and
qualifies the product-local R1 version; until then, use the authoritative
native procedure in section 29.8.1 rather than claiming this draft was
qualified.

## Hardware constraints this skill protects

| Profile | Peak handler footprint cap | Model artifact cap | Measured basis |
|---|---:|---:|---|
| `ios-decision` (iPhone, iPad) | 124 MiB | 572 MiB | Jetsam limit 180 MiB (`ADR-0072`), enforced by kernel kills |
| `macos-decision` (Mac) | 730 MiB | 858 MiB | Kernel-reported limit 1,000 MiB (`ADR-0072`) |

## Steps

1. Run `make impact`. If it reports no module in the perf closure (every
   module with `device_perf: true` in `modules.yaml` and every module those
   depend on), stop and report "perf-check not applicable".
2. Run `make check-fast`. MODEL-01, PERF-03, PERF-04, PERF-05, BUDGET-03 and
   LIC-01 must pass.
3. Run `make check`. PERF-06 (work counts), PERF-08 (runtime envelope) and
   DEC-02 (requests built from the filters, nothing cut below the storage
   window, no filter skipped) must pass.
4. Update the ledger. For each new allocation that can live in the handler,
   add an entry to `perf/memory-ledger.yaml`: `kind`, `charge` (`steady` or
   `transient`), `load` (the model load that allocates it, if any; the load
   guard reserves these entries), `max_bytes`, `source`. Without a
   measurement, write `source: estimate` and say so in the report. For a
   mapped file, set `mapped_file_bytes` and set `max_bytes` to the load
   increment only. An allocation inside the decision engine belongs to the
   engine ledger of the inference contract in `github.com/bajor/unpolar-inference`,
   not here (ADR-0037).
5. Build runtime settings only through `RuntimeSettings.fromEnvelope(profile)`.
   If the change needs anything outside the envelope (another shape, backend,
   context size, micro-batch, thread count or sequence count), stop. It needs a
   device run in the inference repository's harness and a protected change to
   its `contract/profiles.yaml`, which this repository takes by moving its pin.
6. Review the hot path with this checklist:

   ```text
   for each changed function on the classify path:
     no sendNativeMessage outside the batching module          (PERF-05)
     no model file read into memory; weights stay mapped       (PERF-08)
     shapes only from the envelope                             (PERF-08)
       one sequence per llama_decode; n_ctx, n_ubatch from the envelope
     the state read once per item, each domain filter question in order
       (<= 3 on iOS/iPadOS, <= 9 on macOS, ADR-0066), stop early on cover
     no filter skipped, no question shortened, no state cut     (DEC-02)
     items outside the lookahead window (above viewport or beyond window_items)
       and stale/expired items cancelled before the native call
     only the active tab submits; earlier-token replies dropped (PERF-06)
     every cache is a BoundedCache with a ledger entry         (PERF-03)
     the cache holds probabilities, never cover decisions      (FILTER-01)
     one serial model executor; no parallel loads or decodes
     in-flight marker written before and removed after an item
   ```

7. If a model artifact or its export code changed, run the
   `model-artifact-check` skill.
8. If the change can alter on-device memory or latency (runtime, model,
   batching, governor, handler code), state whether `device-perf` ran. If it
   did not, write "device benchmark not run; GitHub Actions `device-lab` runs PERF-01 on the floor
   devices".

## Report

Paste this table into the final message:

| Check | Result |
|---|---|
| MODEL-01, PERF-03, PERF-04, PERF-05, BUDGET-03, LIC-01 | pass or fail, with the failing line |
| PERF-06, PERF-08, DEC-02 | pass or fail |
| Ledger per profile | steady sum + largest transient, against the cap |
| Estimates added | entry IDs, or "none" |
| Device benchmark | ran (link) or not run |

## Never

- Change a cap, budget, envelope value, ledger cap or test to make a check
  pass. Report the conflict instead.
- Use Metal on iOS, more than one sequence in one `llama_decode`, llama.cpp
  weight repacking or `mlock`, or read a model file into memory.
- Report a sampled footprint maximum as a peak.

## Acceptance

All listed gates pass locally, the ledger covers every new allocation, the
report table is complete, and every unmeasured value is labeled as an
estimate.
