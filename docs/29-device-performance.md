---
type: Architecture View
status: Proposed
---
# 29. Performance engineering: budgets, caps, gates and devices

**[design choice, user requirement]** Performance is a correctness property
([ADR-0024](adr/0024-performance-as-correctness.md)). unpolar must not
noticeably drain the battery or slow browsing (REQ-EFFICIENCY) and runs only on
devices at or above the tested floor (REQ-DEVICE-FLOOR, [ADR-0026](adr/0026-tested-device-floor.md)).
A change that exceeds a budget is wrong in the same way as a change that fails
a test. This section owns the budgets, caps, validation protocol and runtime
governor; gate IDs are defined once in [section 20](20-enforcement.md). Which
backend and settings each profile uses is in [section 30](30-inference-placement.md).

Tags: **[measured]** from a recorded measurement, **[computed]** from measured
values with the formula shown, **[design choice]** a recommendation, and
**[assumption]** anything unmeasured. MB = 1,000,000 bytes.

## 29.1 Principles

1. **Hard caps, not targets.** Each platform profile has one maximum model
   artifact size and one maximum peak handler footprint. Exceeding either fails
   the build, and the app refuses to load such a model.
2. **Every charged byte is declared.** The memory ledger (29.4) lists each
   allocation that counts against the handler's limit; its sum must fit the cap.
3. **Map weights, never copy them.** Model weights stay file-mapped read-only.
   A runtime setting that copies weights into process memory is forbidden
   (29.4, PERF-08).
4. **Cheapest check first.** Static checks run in pre-commit in seconds,
   deterministic work counts and runtime settings in pre-push, timing on
   Buildkite hosts, and physical-device measurements last.
5. **Count work, not only time.** Native messages, classified items, tokens and
   model invocations per fixture are deterministic and catch most algorithmic
   regressions without timing noise.
6. **Degrade, never block.** A slow or memory-constrained device classifies
   less and fails open; it is not excluded.
7. **Budgets are protected.** Raising a cap, a budget or the runtime envelope
   needs a new measurement and a maintainer unblock (POL-01).

## 29.2 Measured facts

Sources: [M-2026-11-10](measurements/2026-11-10-extension-memory-probe/index.md)
(no ML runtime) and [M-2026-11-11](measurements/2026-11-11-extension-model-load/index.md)
(model loads), both audited against their raw evidence. Devices: iPhone Air
(iOS 27.2), iPad Air 11-inch M3 (iPadOS 26.6.2), MacBook Air M4 16 GiB
(macOS 26.5.2).

| Fact | Value | Tag |
|---|---|---|
| Mobile per-process limit of the handler | 188,743,680 bytes (180 MiB) on iPhone Air and iPad Air M3, read as idle `phys_footprint` plus `limit_bytes_remaining`; kernel `memorystatus` records show `per-process-limit` kills at 184,322 to 187,938 KB | **[measured]** |
| Same limit on both mobile devices | Identical on a 12 GB iPhone and an 8 GB iPad, so it did not scale with device RAM on these two | **[measured]** |
| Mac limit | The kernel ledger reports 1,048,576,000 bytes (1,000 MiB), but a ramp to 2,152 MB was not killed; the terminating ceiling is unknown | **[measured]** reading; enforcement unknown |
| Available memory inside the extension | `os_proc_available_memory()` returned `limit_bytes_remaining` (186,104,232 bytes on iPhone), not 0; unavailable in the macOS SDK header | **[measured]** |
| Read-only mapped weights | Mapping the 812 MB pico file and touching every page charged 0.39 to 0.48 MB; with it mapped, anonymous memory still reached 184.5 MB (iPhone) and 185.6 MB (iPad) | **[measured]** |
| Copied weights | A heap copy or written private mapping charges the full file size (33.6 MB for 32 MiB, 134.3 MB for 128 MiB); the 812 MB copy could not complete on mobile | **[measured]** |
| Accelerator buffers | A Metal no-copy buffer over a mapping charged 14 to 40 MB during first use and 1.1 to 2.0 MB after 60 s | **[measured]** |
| Neural Engine memory | iPhone (iOS 27.2) recorded 43.0 MB as `neural_nofootprint` for the full-size encoder, not in `phys_footprint`; the first Neural Engine load of the target encoder still raised the process peak to 100.4 to 101.6 MB | **[measured]** |
| Sampling error | Last 5 ms sample before an iPhone kill: 158.0 MB; kernel footprint at the kill: 187,938 KB. Sampled maxima understate peaks by up to about 30 MB | **[measured]** |

**[verified]** iOS 27 restricts background Neural Engine access "similar to GPU
usage restrictions", and MetricKit `MemoryExceptionDiagnostic` reports app
extensions terminated for exceeding their memory limit (iOS and iPadOS 27)
([iOS 27 release notes](https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27-release-notes),
[MemoryExceptionDiagnostic](https://developer.apple.com/documentation/metrickit/memoryexceptiondiagnostic)).
Clean file-backed pages are not part of `phys_footprint`
([xnu task.c](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/task.c)),
which the mapping measurements confirm.

## 29.3 Budgets and hard caps

These are the only definitions; `perf/budgets.yaml` holds the same values and
every gate reads it ([example](specs/budgets.example.yaml)).

| Profile | Limit basis | Peak handler footprint cap | Model artifact cap | Measured candidate |
|---|---|---:|---:|---|
| iOS and iPadOS (`ios-encoder`) | 188.7 MB, enforced | **130 MB** | **32 MB**, all shapes together | Target encoder 29.5 MB (batch 1) and 30.2 MB (batch 8); peak 11.7 MB on CPU, 101.6 MB during the first Neural Engine load |
| macOS (`macos-decision`) | 1,048.6 MB, reported, enforcement unknown | **730 MB** | **900 MB** | pico 811.8 MB; peak 248 MB with 1 sequence, 414 MB with 8 |

**[computed]** Both peak caps use one rule: 70% of the per-process limit the
kernel reports, rounded down to 10 MB.

- iOS: 0.70 × 188.74 = 132.1, so 130 MB (value unchanged; the basis is now a
  measured limit instead of an observed ramp). The 30% margin stays because
  sampled peaks missed up to about 30 MB of transient growth, the first
  Neural Engine load peaked at 101.6 MB, and stronger devices of the same
  category are assumed, not measured, to have the same limit (29.5).
- macOS: 0.70 × 1,048.58 = 734.0, so 730 MB. The previous 1,200 MB cap was
  above the limit the kernel reports, so it is lowered. **[assumption]** macOS
  may enforce that limit under memory pressure; the 2 GiB ramp ran without
  pressure. The measured pico peak with 8 sequences (413.8 MB) plus the
  encoder screen fits with about 300 MB to spare.

**Artifact caps.** Mapped weights barely count against the limit: the 235 MB
float16 encoder control loaded at no more than 11.7 MB on CPU and Neural
Engine **[measured]**. The peak cap therefore protects memory; the artifact
caps bound download and storage size, page-cache pressure and per-user
Premium models. The iOS cap applies to every function and shape the profile
ships together, so batch 1 and batch 8 must share weights in one artifact
(29.5 + 30.2 MB as two files would fail). **[design choice; size unmeasured]**
Use one Core ML model with both shapes sharing weights (enumerated shapes or
multiple functions). The macOS cap holds pico at 811.8 MB.

The former "resident model bytes" cap is replaced by the weight-mapping rule
in 29.4.

Each cap is checked by: MODEL-01 (declared artifact size, pre-commit), MODEL-02
(actual bytes in the built product, Buildkite), MODEL-03 (the app's
`ArtifactValidation` rejects an oversized tuple before activation), PERF-01
(kernel peak footprint on device), PERF-03 (ledger) and the runtime governor
(29.9).

## 29.4 Memory ledger and weight mapping

`perf/memory-ledger.yaml` declares every allocation that counts against the
handler's limit, per profile ([example](specs/memory-ledger.example.yaml)):

| Field | Meaning |
|---|---|
| `id`, `owner_module` | Ledger entry and the module that owns the allocation |
| `kind` | `model`, `runtime`, `tokenizer`, `cache`, `buffer`, `code` |
| `charge` | `steady` (held while the model is loaded) or `transient` (only during one operation, such as the first Neural Engine load) |
| `max_bytes` | Upper bound on the footprint charge; for mapped weights, the measured load increment, not the file size |
| `mapped_file_bytes` | Size of a read-only mapped file; recorded, never summed |
| `source` | `measured` with the measurement ID, or `estimate` |

**Rule (PERF-03).** The sum of `steady` entries plus the largest `transient`
entry must not exceed the profile's peak cap. A Swift type in an extension
target that holds a cache must use the shared bounded cache type and have a
ledger entry. Estimates are replaced by measurements before release.

**Weight mapping (PERF-08).** Model weights are loaded only through a
read-only file mapping: a compiled `.mlmodelc` for Core ML, and llama.cpp with
memory mapping on, `mlock` off and weight repacking off. **[measured]** With
repacking on, llama.cpp moved 506 MiB of pico's weights into process memory
and the peak rose from 248 MB to 1,009 MB. A weight entry whose `max_bytes`
approaches its `mapped_file_bytes` indicates a copy and fails review.

Measured ledger totals (example file, M-2026-11-11 values):

| Profile | Steady entries | Largest transient | Total | Cap |
|---|---:|---:|---:|---:|
| `ios-encoder`, CPU path | 22 MB | 98 MB (first Neural Engine load, only if enabled) | 120 MB | 130 MB |
| `macos-decision`, pico with 8 sequences plus encoder screen | 428 MB | none measured | 428 MB | 730 MB |

## 29.5 Device floor

**[user requirement, 2026-11-11]** unpolar runs only on devices that match the
floor devices or are stronger (REQ-DEVICE-FLOOR,
[ADR-0026](adr/0026-tested-device-floor.md)). Untested weaker hardware is not
shipped; a device class is added only after it has been tested.

| Category | Floor device | Measured identity | Supported when |
|---|---|---|---|
| iPhone | iPhone Air | `iPhone18,4`, iOS 27.2 | A19 Pro or a later chip generation, and at least the iPhone Air's physical memory (12 GB **[verified, secondary]**, [MacRumors](https://macrumors.com/2025/09/09/iphone-17-a19-chip)) |
| iPad | iPad Air M3 | `iPad15,3`, iPadOS 26.6.2 | M3 or a later M-series chip, and at least 8 GB (**[verified]** [Apple](https://support.apple.com/en-us/122242)) |
| Mac | MacBook Air M4 | `Mac16,12`, 16 GiB | M4 or a later M-series chip of any variant, and at least 16 GiB |

**[design choice]** "Stronger" means a chip generation at least the floor's in
the same category and at least the floor's memory. Below the floor, for
example: iPhone 17 (A19, 8 GB), iPhone 16 Pro, iPad Air M2, iPad mini (A17
Pro), iPad Pro M1 and M2, MacBook Air M3, a MacBook Pro M3 Max (faster in some
respects, but an untested generation) and every Intel Mac.

**Decision, in one place.** `device_floor` in `perf/budgets.yaml`
([example](specs/budgets.example.yaml)) holds the rules; DEV-01 tests them.

1. The `DeviceFacts` adapter in `platform/apple` reads the model identifier
   (`utsname.machine`; Mac `hw.model`), the Mac chip name
   (`machdep.cpu.brand_string`) and `ProcessInfo.physicalMemory`.
2. The pure `DeviceFloor` decision in `model-management` returns `supported`
   or `belowFloor(reason)`:
   - a listed identifier: its listed chip generation decides;
   - a Mac: the generation in the chip name ("Apple M4 Pro" is 4);
   - an unlisted iPhone or iPad identifier with a higher major number than
     every listed one of its category: treated as a newer generation
     **[assumption]**;
   - anything else: `belowFloor`;
   - and in every case physical memory at least `min_physical_memory_bytes`,
     the value the floor device reports, recorded by `handler-limit-probe`
     (Mac 17,179,869,184 **[measured]**; iPhone and iPad not yet recorded, and
     a missing value blocks release).
3. The containing app checks at launch; the extension handler checks before
   any model load. Below the floor, no model loads, pages stay unfiltered
   (fail open), the app lists the supported devices, and no purchase is
   offered.

**Store settings** reduce below-floor installs but cannot replace step 2:

- macOS ships arm64-only, so Intel Macs cannot install it. **[verified,
  secondary]** The Mac App Store accepts arm64-only apps that require macOS 13
  or later since 2026-09-01
  ([9to5Mac](https://9to5mac.com/2026/09/01/apple-tells-mac-app-store-developers-they-can-now-drop-intel-support/)).
  M1 to M3 Macs can still install it.
- iOS and iPadOS add `iphone-performance-gaming-tier` ("equivalent to the
  iPhone 15 Pro", [Apple](https://developer.apple.com/documentation/bundleresources/information-property-list/uirequireddevicecapabilities))
  only if App Store Connect's device compatibility for an uploaded build still
  includes iPad Air M3 and later; how the key treats iPads is undocumented.
  Otherwise no performance key. Decide before the first submission: an update
  can relax capability keys but never add one.
- Deployment target 26.0 on iOS, iPadOS and macOS, the oldest OS versions
  measured. Lowering it requires re-running the probe on that OS.

**Adding a device class** later: put the device in the lab, run
`handler-limit-probe` and `device-perf` on it, then change `device_floor`, the
store settings and the matrix below in one protected change.

| Class | Device | Role |
|---|---|---|
| Floor iPhone | iPhone Air | Required; measured |
| Floor iPad | iPad Air M3 | Required; measured (iPadOS 26, so no iOS 27 Neural Engine rules) |
| Floor Mac | MacBook Air M4 16 GB | Required; measured |

**[assumption]** Stronger devices have at least the floor's handler limit and
speed. The mobile limit was the same 180 MiB on the 8 GB iPad and the 12 GB
iPhone; no stronger device was measured.

## 29.6 Enforcement by layer

| Layer | Runs | Performance checks | Time |
|---|---|---|---|
| Harness `Stop` hook and pre-commit | `make check-fast` | MODEL-01 artifact caps; PERF-03 ledger; PERF-04 script bundle size; PERF-05 hot-path lint | Seconds |
| Pre-push | `make check` | PERF-06 deterministic work counts; PERF-08 runtime settings inside the measured envelope | Under a minute |
| Buildkite PR, `linux` and `macos` | Affected modules | MODEL-02 built-product size; MODEL-05 numerical validity of converted models on the host; PERF-07 host benchmarks against the `main` baseline | Minutes |
| Buildkite PR, `device-lab` | `if_changed` on the perf closure | PERF-01 engine benchmark with kernel peak footprint, on the floor iPhone and floor Mac | About 15 minutes |
| Nightly and release | Full matrix | PERF-01, PERF-02 scroll session, MODEL-05 on device, energy and sustained runs | Hours |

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
- **PERF-07:** XCTest `measure` on the Buildkite Mac for tokenizer and model
  forward pass on the host, compared with the latest `main` baseline on the
  same host.
- **PERF-08:** the runtime envelope in `perf/budgets.yaml` lists the settings
  that were measured to work (section 30.3 and 30.4); typed settings and unit
  tests reject anything outside it.
- Every Buildkite perf step posts a table of candidate against baseline with
  `buildkite-agent annotate`, so the reviewer sees the numbers.
- Pipelines that run these layers: [section 24.1](24-buildkite-automation.md#241-pipelines).
  Skills that agents follow: `perf-check` before finishing a change,
  `model-artifact-check` for models, `device-perf` and `handler-limit-probe` on
  the device lab ([section 21.5](21-skills.md#215-application-specific-skills-monorepo-only)).

## 29.7 Metrics and benchmarks

| Metric | Tool | Where |
|---|---|---|
| Per-batch latency p50 and p95 | XCTest `XCTClockMetric`, `XCTOSSignpostMetric` | Engine benchmark on device |
| First load in a process and load in a new process | `XCTClockMetric`; footprint before and after load | Engine benchmark on device |
| Peak handler footprint | Kernel `ledger_phys_footprint_peak` read at the end of each case in the same process ([xnu task_info.h](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/mach/task_info.h)); sampled maxima are diagnostics only | Engine benchmark and scroll session |
| Terminations | Kernel `memorystatus` records matched by PID and time; collecting them from an attached device needs root on the device-lab Mac (non-root collection failed in M-2026-11-11); MetricKit `MemoryExceptionDiagnostic` on iOS 27 | Device lab |
| Compute unit | `MLComputePlan` planned counts plus neural and graphics ledger deltas; a plan is not proof of execution | Engine benchmark on device |
| Numerical validity | Every output finite; maximum absolute difference from CPU | Engine benchmark (MODEL-05) |
| CPU time per 100 items | `XCTCPUMetric` | Engine benchmark on device |
| Energy | Instruments Power Profiler A/B (reads 0 while charging; use wireless debugging) ([Apple](https://developer.apple.com/documentation/xcode/measuring-your-app-s-power-use-with-power-profiler)) | Scroll session and sustained run |
| Thermal state | `ProcessInfo.thermalState` in perf builds | Scroll session and sustained run |
| Safari responsiveness | Fixture page records `requestAnimationFrame` gaps | Scroll session on device |
| Handler relaunches per minute | Perf-build signpost on process start and model load | Scroll session on device |

1. **Engine benchmark (PERF-01):** an XCTest bundle on a physical device runs
   the selected model over a fixed corpus of tokenized text in
   `perf/fixtures/`, including the tokenizer, discarding warm-up iterations.
2. **Scroll session (PERF-02):** XCUITest drives Safari through a fixture page
   served on an isolated network, A/B with the extension's own pause setting.
   **[assumption]** Enabling the extension in Safari is a one-time manual
   device-lab step, documented in the `device-perf` skill.
3. **Sustained run:** 5 minutes of continuous batches on battery power, with
   throughput per 30 s window, thermal state and battery level.

Noise control: same OS build, Low Power Mode off, fixed brightness, other apps
closed, thermal state nominal before start, fixed network, nightly reboot;
charging state recorded with every result.

## 29.8 Validation protocol and pass or fail

Lessons from M-2026-11-11 are rules here **[design choice]**:

1. **Fresh process per case.** Each case starts a new handler process; PID and
   kernel start time are recorded so a result is never attributed to the
   wrong process.
2. **Kernel peak, not samples.** Peak footprint is `ledger_phys_footprint_peak`
   at the end of the case. A case that ends in a termination fails, with the
   matched kernel record attached.
3. **Repeatable or failing.** A configuration passes only after 3 consecutive
   fresh-process completions on each required device. One completed iPad pico
   run that did not repeat is not a pass.
4. **Every output checked.** Every output of every prediction is finite, and
   accelerator outputs match CPU within MODEL-05's tolerance.
5. **Like with like.** Latency is compared only between runs with the same
   artifact digest, runtime version, workload, compute settings and power
   state.
6. **Real inputs.** Release runs use tokenized fixture text and include the
   tokenizer; synthetic token IDs are allowed only in PR-tier runs.

A step fails when the candidate exceeds a hard cap, exceeds a budget's absolute
`max`, or exceeds the `main` baseline by more than `max_regression_pct` and the
excess reproduces on one automatic rerun. A `null` budget blocks release. An
unexecuted required device row blocks the tier it belongs to.

| Tier | Trigger | Devices | Checks |
|---|---|---|---|
| PR | `if_changed` on `perf/` and its dependency closure | Floor iPhone, floor Mac | PERF-01 |
| Nightly | Schedule | Required rows (29.5) | PERF-01, PERF-02, MODEL-05 |
| Release | Release pipeline | Required rows | PERF-01, PERF-02, MODEL-05, sustained run, human Power Profiler review |

## 29.9 Runtime governor

Specified for the `content-filtering` and `model-management` effect shells. All
actions fail open: content stays visible and the extension shows why. Load
increments and transients come from the ledger.

| Signal | Action |
|---|---|
| Before a model load: available memory (`os_proc_available_memory()` on iOS, `limit_bytes_remaining` on macOS) below 1.3 times the load's ledger transient | Skip ML for this request; report "paused: memory" |
| First Neural Engine load in a process (only where enabled, 30.3) | Only when no other model or batch is in memory; otherwise run on CPU |
| Footprint above 80% of the profile cap | Drop the result cache |
| Footprint above 90% of the profile cap, or a memory warning | Unload the model |
| A new process finds the in-flight marker of a process that died during inference (30.6) | Step down one level: Neural Engine to CPU, then batch 8 to 1; two such deaths within 60 s pause ML for the page |
| Per-batch latency above budget for N consecutive batches | Step down one level as above; then pause |
| Neural Engine unavailable (iOS background restriction) | Run the same artifact on CPU |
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

**Acceptance:** caps, envelope and ledger exist in `perf/budgets.yaml` and
`perf/memory-ledger.yaml`; a model one byte over a cap fails MODEL-01 locally,
MODEL-02 in Buildkite and MODEL-03 in a unit test; a ledger over the cap fails
PERF-03; repacking or a GPU compute unit on iOS fails PERF-08; a NaN output
fails MODEL-05; a per-item native message fails PERF-05 and PERF-06; a seeded
slowdown fails PERF-01 on the floor iPhone; no required device row is skipped
silently.
