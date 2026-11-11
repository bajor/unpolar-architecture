---
type: Architecture View
status: Proposed
---
# 29. Performance engineering: budgets, caps, gates and devices

**[design choice, user requirement]** Performance is a correctness property
([ADR-0024](adr/0024-performance-as-correctness.md)). unpolar must not
noticeably drain the battery or slow browsing (REQ-EFFICIENCY) and must run on
every supported device (REQ-DEVICE-COVERAGE, [ADR-0023](adr/0023-device-coverage-and-model-caps.md)).
A change that exceeds a budget is wrong in the same way as a change that fails
a test. This section owns the budgets, caps and mechanisms; gate IDs are
defined once in [section 20](20-enforcement.md). Where models run is in
[section 30](30-inference-placement.md).

## 29.1 Principles

1. **Hard caps, not targets.** Each platform profile has one maximum model
   artifact size and one maximum peak handler footprint. Exceeding either fails
   the build, and the app refuses to load such a model.
2. **Every resident byte is declared.** The memory ledger (29.4) lists each
   allocation that lives in the extension handler; its sum must fit the cap.
3. **Cheapest check first.** Static checks run in pre-commit in seconds,
   deterministic work counts in pre-push, timing on Buildkite hosts, and
   physical-device measurements last. A regression should fail at the earliest
   layer that can see it.
4. **Count work, not only time.** Native messages, classified items, tokens and
   model invocations per fixture are deterministic and catch most algorithmic
   regressions without timing noise.
5. **Degrade, never block.** A slow or memory-constrained device classifies
   less and fails open; it is not excluded.
6. **Budgets are protected.** Raising a cap or budget needs a new measurement
   and a maintainer unblock (POL-01).

## 29.2 Measured facts

From [measurement M-2026-11-10](measurements/2026-11-10-extension-memory-probe/index.md),
audited against its raw evidence. No ML runtime was loaded in the probe.

| Device | OS | Handler idle | Last footprint before replacement | Status |
|---|---|---:|---:|---|
| iPhone Air | iOS 27.2 | 2.46 MB | 187.19 MB (4 ramps, all after 176 MiB allocated) | **[measured]** kill reason unconfirmed |
| iPad Air 11-inch M3 | iPadOS 26.6.2 | 2.29 MB | 187.11 MB (3 ramps, same step) | **[measured]** kill reason unconfirmed |
| MacBook Air M4, 16 GiB | macOS 26.5.2 | 2.85 MB | at least 2,152 MB (probe cap reached) | **[measured]** real ceiling unknown |

**[verified]** iOS 27 attributes Neural Engine memory to the calling process
and restricts background Neural Engine access "similar to GPU usage
restrictions"; MetricKit `MemoryExceptionDiagnostic` reports app extensions
terminated for exceeding their memory limit (iOS and iPadOS 27).
[iOS 27 release notes](https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27-release-notes),
[MemoryExceptionDiagnostic](https://developer.apple.com/documentation/metrickit/memoryexceptiondiagnostic).
**[verified]** Clean file-backed pages are not part of `phys_footprint`;
IOKit mappings (GPU and Neural Engine buffers) are, regardless of clean or
dirty state ([xnu task.c](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/task.c)).

## 29.3 Budgets and hard caps

These are the only definitions; `perf/budgets.yaml` holds the same values and
every gate reads it ([example](specs/budgets.example.yaml)).

| Profile | Observed basis | Peak handler footprint cap | Model artifact cap | Resident model bytes cap | Design target |
|---|---|---:|---:|---:|---:|
| iOS and iPadOS | 187.1 MB (lowest observed) | **130 MB** | **32 MB** | 35 MB | 100 MB peak |
| macOS | at least 2,152 MB | **1,200 MB** | **900 MB** | 1,000 MB | 1,000 MB peak |

**[computed]** iOS: 187.1 × 0.70 = 131 MB, rounded down to 130 MB. The margin
is 30%, not 20%, because low-RAM devices (for example iPhone SE 2nd generation,
3 GB) and model memory types are unmeasured. Fixed costs are budgeted at 60 MB
**[estimate]** (handler and buffers 10, runtime 20, tokenizer 5, activations
20, headroom 5), leaving 70 MB. Weights may be counted twice (a decompressed
copy plus a Neural Engine copy), so resident model bytes are capped at 35 MB
and the compiled artifact at 32 MB.

**[computed, provisional]** macOS: the probe reached 2,152 MB on a 16 GiB Mac
without a limit, so memory pressure on the smallest Macs decides instead. On an
8 GB Mac, about 3,000 MiB for macOS and daemons, 2,500 MiB for Safari with
about ten tabs and 1,000 MiB for other apps leave about 1,700 MiB; keeping
500 MiB spare gives a 1,200 MB peak cap **[estimate]**. Non-weight costs of the
decision model are 200 to 570 MB (context, recurrent state, compute buffers,
runtime, tokenizer), which leaves at most about 1,000 MB for weights; the
artifact cap is 900 MB. The selected Mac model is 811.8 MB (section 30.4).
Both caps are revisited after the 8 GB Mac measurement.

Each cap is checked by: MODEL-01 (declared artifact size, pre-commit), MODEL-02
(actual bytes in the built product, Buildkite), MODEL-03 (the app's
`ArtifactValidation` rejects an oversized tuple before activation), PERF-01
(measured peak footprint on device) and the runtime governor (29.9).

## 29.4 Memory ledger

`perf/memory-ledger.yaml` declares every allocation that can be resident in the
extension handler at the same time, per profile ([example](specs/memory-ledger.example.yaml)):

| Field | Meaning |
|---|---|
| `id`, `owner_module` | Ledger entry and the module that owns the allocation |
| `kind` | `model`, `runtime`, `tokenizer`, `cache`, `buffer`, `code` |
| `max_bytes` | Upper bound; for caches, entries times maximum entry size |
| `source` | `measured` (with measurement ID) or `estimate` |

PERF-03 fails when the sum exceeds the profile's peak cap, when a Swift type in
an extension target holds a cache that is not the shared bounded cache type, or
when a bounded cache has no ledger entry. Estimates must be replaced by
measurements before release (PERF-01 compares ledger to measured peak).

## 29.5 Device coverage

- **No device is excluded** (REQ-DEVICE-COVERAGE). The app ships no
  `UIRequiredDeviceCapabilities` performance keys; release verification fails if
  one appears (section 22.5).
- **Deployment target 26.0** on iOS, iPadOS and macOS, the oldest OS versions
  measured. Lowering it requires re-running the probe on that OS.
  **[verified, secondary]** iOS 26 and 27 support iPhone 11 and later
  ([AppleInsider](https://appleinsider.com/articles/26/06/08/ios-27-keeps-iphone-11-and-newer-compatibility));
  macOS 26 is the last release for Intel Macs, so Intel Macs are supported.
- **Device matrix** for PERF-01 and PERF-02, chosen to bound the range:

| Class | Example | Why |
|---|---|---|
| Lowest-RAM supported iPhone | iPhone SE 2nd gen or iPhone 11 | Weakest iOS device; unmeasured |
| Measured iPhone | iPhone Air | Current measurement |
| Measured iPad | iPad Air M3 | Current measurement |
| Lowest supported iPad | 9th generation iPad (A13) | Weakest iPadOS device |
| 8 GB Apple silicon Mac | MacBook Air M1 8 GB | Memory pressure case |
| Measured Mac | MacBook Air M4 16 GB | Current measurement |
| Intel Mac | Any macOS 26 Intel Mac | No Neural Engine, no MLX |

## 29.6 Enforcement by layer

| Layer | Runs | Performance checks | Time |
|---|---|---|---|
| Harness `Stop` hook and pre-commit | `make check-fast` | MODEL-01 artifact caps; PERF-03 ledger sum; PERF-04 script bundle size; PERF-05 hot-path lint | Seconds |
| Pre-push | `make check` | PERF-06 deterministic work counts on fixtures | Under a minute |
| Buildkite PR, `linux` and `macos` | Affected modules | MODEL-02 built-product size; PERF-07 host benchmarks against the `main` baseline | Minutes |
| Buildkite PR, `device-lab` | `if_changed` on the perf closure | PERF-01 engine benchmark with peak footprint, on the lowest-RAM iPhone and the 8 GB Mac | About 15 minutes |
| Nightly and release | Full matrix | PERF-01, PERF-02 scroll session, energy | Hours |

- **PERF-04:** content and background script bundles have byte caps; the
  content script is injected into every page.
- **PERF-05:** lint rules reject `sendNativeMessage` outside the batching
  module, `scroll` event listeners where `IntersectionObserver` applies,
  synchronous model or file reads in the handler (`Data(contentsOf:)` on model
  paths), unbounded collections named as caches, and `Timer` use in the
  extension.
- **PERF-06:** with a fake native bridge and a synthetic 200-item feed, assert
  maximum native messages, items classified before scrolling (visible plus
  prefetch window), zero re-classification of unchanged items after DOM
  mutations, 100% cache hits on revisit, and tokens per item at most the cap.
  Fully deterministic, so a failure is never noise.
- **PERF-07:** XCTest `measure` on the Buildkite Mac for tokenizer and model
  forward pass on the host, compared with the latest `main` baseline on the
  same host; catches large regressions before device time is spent.
- Every Buildkite perf step posts a table of candidate against baseline with
  `buildkite-agent annotate`, so the reviewer sees the numbers.

## 29.7 Metrics and benchmarks

| Metric | Tool | Where |
|---|---|---|
| Per-item latency p50 and p95 | XCTest `XCTClockMetric`, `XCTOSSignpostMetric` | Engine benchmark on device |
| Model cold-load time and load increment | `XCTClockMetric`; footprint before and after load | Engine benchmark on device |
| Peak handler footprint | `ledger_phys_footprint_peak` and `limit_bytes_remaining` from `task_vm_info` ([xnu task_info.h](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/mach/task_info.h)), plus the neural ledger fields | Scroll session on device |
| Compute unit actually used | Instruments Core ML / Core AI tracks | Engine benchmark on device |
| CPU time per 100 items | `XCTCPUMetric` | Engine benchmark on device |
| Energy | Instruments Power Profiler A/B (reads 0 while charging; use wireless debugging) ([Apple](https://developer.apple.com/documentation/xcode/measuring-your-app-s-power-use-with-power-profiler)) | Scroll session on device |
| Thermal state | `ProcessInfo.thermalState` in perf builds | Scroll session on device |
| Safari responsiveness | Fixture page records `requestAnimationFrame` gaps | Scroll session on device |
| Handler relaunches per minute | Perf-build signpost on process start and model load | Scroll session on device |
| Memory terminations | MetricKit `MemoryExceptionDiagnostic` (iOS 27), jetsam reports | Device lab and field (local only) |

1. **Engine benchmark (PERF-01):** an XCTest bundle on a physical device runs
   the selected model over a fixed synthetic corpus in `perf/fixtures/`,
   discarding warm-up iterations.
2. **Scroll session (PERF-02):** XCUITest drives Safari through a fixture page
   served on an isolated network, A/B with the extension's own pause setting.
   **[assumption]** Enabling the extension in Safari is a one-time manual
   device-lab step, documented in the `device-perf` skill.

Noise control: same OS build, Low Power Mode off, fixed brightness, other apps
closed, thermal state nominal before start, fixed network, nightly reboot.

## 29.8 Pass and fail

A step fails when the candidate exceeds a hard cap, exceeds a budget's absolute
`max`, or exceeds the `main` baseline by more than `max_regression_pct` and the
excess reproduces on one automatic rerun. A `null` budget blocks release. An
unexecuted required device row blocks the tier it belongs to.

| Tier | Trigger | Devices | Checks |
|---|---|---|---|
| PR | `if_changed` on `perf/` and its dependency closure | Lowest-RAM iPhone, 8 GB Mac | PERF-01 |
| Nightly | Schedule | Full matrix (29.5) | PERF-01, PERF-02 |
| Release | Release pipeline | Full matrix | PERF-01, PERF-02, human Power Profiler review |

## 29.9 Runtime governor

Specified for the `content-filtering` and `model-management` effect shells. All
actions fail open: content stays visible and the extension shows why.

| Signal | Action |
|---|---|
| Before model load: `limit_bytes_remaining` (iOS) or memory pressure (macOS) below 1.3 times the measured load increment | Skip ML for this request; report "paused: memory" |
| Footprint above 80% of the profile cap | Drop the result cache |
| Footprint above 90% of the profile cap, or a memory warning | Unload the model |
| Per-item latency above budget for N consecutive batches | Step down: 128 tokens, then 64; batch 1; CPU only; then pause |
| Neural Engine or GPU unavailable (iOS background restriction) | Run the same artifact on CPU |
| Thermal state serious or critical; Low Power Mode on | Pause inference (user can opt back in for Low Power Mode) |
| Model larger than the profile cap | `ArtifactValidation` rejects it; never loaded (MODEL-03) |

Visible-first classification, batching of at most 8 items per native message,
cancellation of off-screen and stale requests, and a per-minute classification
cap come from `perf/budgets.yaml`.

## 29.10 Field data without telemetry

No performance data leaves the device through unpolar. Xcode Organizer shows
energy, hang and launch reports from users who opted in to share analytics with
developers through Apple. MetricKit payloads, including memory exceptions, may
be shown on a local diagnostics screen; they are not uploaded.

**Acceptance:** caps and ledger exist in `perf/budgets.yaml` and
`perf/memory-ledger.yaml`; a model one byte over a cap fails MODEL-01 locally,
MODEL-02 in Buildkite and MODEL-03 in a unit test; a ledger over the cap fails
PERF-03; a per-item native message fails PERF-05 and PERF-06; a seeded slowdown
fails PERF-01 on the lowest-RAM iPhone; no device row is skipped silently.
