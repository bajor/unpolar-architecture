---
type: Architecture View
status: Proposed
---
# 29. On-device performance, energy and the supported-device floor

**[design choice, user requirement]** unpolar must not noticeably drain battery
or slow down browsing (REQ-EFFICIENCY), and it must be installable only on
devices that meet that bar (REQ-DEVICE-FLOOR). Both requirements are defined in
[section 2](02-product-business-architecture.md#stable-requirement-references).
This section owns the mechanisms. Decision record:
[ADR-0021](adr/0021-device-floor-and-energy-budgets.md).

No budget number below is invented. Every budget starts as `null` in
`perf/budgets.yaml` and is set from Phase 0 measurements
([section 25](25-roadmap.md)). A `null` budget blocks release.

## 29.1 Why this comes first

The classifier runs inside the Safari native app extension process on iPhone,
iPad and Mac ([section 30](30-inference-placement.md)). App extensions run under
tighter memory limits than apps. **[verified, 2021]** An Apple engineer stated
the Safari extension limit rose to 80 MB in iOS 15.1
([Apple Developer Forums](https://developer.apple.com/forums/thread/687642));
no current official figure was found. The previously selected basal-2.0-mini
needs at least 1.1 GB, so the device runs a distilled student instead. Phase 0
measures the real ceiling and the student before feature work.

## 29.2 Metrics

| Metric | Tool | Where measured |
|---|---|---|
| Per-item inference latency, p50 and p95 | XCTest `measure` with `XCTClockMetric` and `XCTOSSignpostMetric` around inference | Engine benchmark on device |
| Model cold-load time | `XCTClockMetric` | Engine benchmark on device |
| Peak memory of the extension process | `phys_footprint` sampled by a perf-build-only signpost in the extension; Instruments Allocations for diagnosis | Scroll session on device |
| CPU time per 100 classified items | `XCTCPUMetric` | Engine benchmark on device |
| Energy | Instruments Power Profiler (iOS 26 and later), A/B session | Scroll session on device |
| Thermal state | `ProcessInfo.thermalState` sampled in perf builds | Scroll session on device |
| Safari responsiveness | Fixture page records `requestAnimationFrame` gaps; count gaps above a threshold | Scroll session on device |
| Extension handler memory ceiling | Step allocation until termination; `phys_footprint` and jetsam report | Phase 0, then each new OS major version |
| Handler cold loads per minute of browsing | Perf-build signpost on model load | Scroll session on device |
| Container app launch | `XCTApplicationLaunchMetric` | Device |
| Capture store growth | Bytes per 100 minus marks | Simulator and device |

**[verified]** Power Profiler reports overall system power as 0 while the device
charges; tethered energy runs need wireless debugging with the charger off.
[Apple: Power Profiler](https://developer.apple.com/documentation/xcode/measuring-your-app-s-power-use-with-power-profiler).
**[assumption]** Power Profiler can be recorded unattended with `xctrace`; qualify
in Phase 0. If it cannot, CI uses CPU time and thermal state as energy proxies
and a human reviews a Power Profiler A/B trace at each release.

## 29.3 Benchmarks

1. **Engine benchmark (PERF-01).** An XCTest bundle runs on a physical device
   against a fixed synthetic corpus in `perf/fixtures/`. Warm-up iterations are
   discarded; the iteration count comes from `perf/budgets.yaml`. Fast, about
   five minutes, deterministic input.
2. **Scroll session (PERF-02).** XCUITest drives Safari
   (`XCUIApplication(bundleIdentifier: "com.apple.mobilesafari")`) through a
   fixture page served by the device-lab Mac on an isolated network, scrolling
   at a fixed cadence for a fixed duration. Run A with classification on, run B
   with the extension's own pause setting on, same device, interleaved. The
   difference is the cost of unpolar's inference. **[assumption]** Enabling the
   extension in Safari settings is a one-time manual device-lab setup step,
   documented in the `device-perf` skill.

Noise control for every run: device on the same OS build, Low Power Mode off,
fixed brightness, other apps closed, thermal state nominal before start
(wait until it is), fixed network. Reboot lab devices nightly.

## 29.4 Pass and fail

`perf/budgets.yaml` ([example](specs/budgets.example.yaml)) holds, per device
class and metric: an absolute `max` and a `max_regression_pct` against the
latest `main` baseline on the same device. A step fails when the candidate
median exceeds `max`, or exceeds the baseline by more than
`max_regression_pct` and the excess reproduces on one automatic rerun. The
budgets file is a protected path: raising a budget needs a human unblock.

| Tier | Trigger | Devices | Benchmarks |
|---|---|---|---|
| PR | `if_changed` on `perf/` and its dependency closure (content-filtering, model-management, filter-settings, contracts) | Floor iPhone | PERF-01 |
| Nightly | Schedule | Full matrix (29.6) | PERF-01, PERF-02 |
| Release | Release pipeline | Full matrix | PERF-01, PERF-02, human Power Profiler review |

## 29.5 Supported-device floor and App Store gating

The floor is the oldest device class that meets every budget in Phase 0.

1. **iPhone and iPad:** set `UIRequiredDeviceCapabilities` to the narrowest
   Apple performance key that excludes devices below the floor, plus a matching
   deployment target. Available performance keys:
   `iphone-ipad-minimum-performance-a12`, `iphone-performance-gaming-tier`,
   `ipad-minimum-performance-m1`. There is no RAM key. Read the exact device
   list for each key from [Apple's capability table](https://developer.apple.com/support/required-device-capabilities/)
   when deciding; this review could not extract the per-key lists.
   **[verified, secondary]** iOS 27 supports iPhone 11 (A13) and later
   ([AppleInsider](https://appleinsider.com/articles/26/06/08/ios-27-keeps-iphone-11-and-newer-compatibility)),
   so an iOS 27 deployment target alone excludes older iPhones; older iPads
   may still need the key. **[assumption]** Core ML reaches the Neural Engine
   on A12 and later only; confirm on the floor device in Phase 0.
2. **Irreversible:** App Store Connect rejects an update that adds stricter
   required capabilities (ITMS-90109), because existing customers could no
   longer run it. Raising the deployment target in an update is accepted.
   **Decide the floor before the first TestFlight external or App Store build.**
   When measurements are borderline, choose the stricter key; it can be relaxed
   later, never tightened.
   Sources: [Apple Developer Forums](https://developer.apple.com/forums/thread/69648),
   [discussion of the rule](https://oleb.net/blog/2011/12/uirequireddevicecapabilities-cannot-be-changed-in-app-updates/).
3. **Mac:** deploy for macOS 27 or later, which runs only on Apple silicon (M1
   and later). Build arm64 only.
4. **Gaps the keys cannot express:** a capable model with a degraded battery or
   sustained heat. Covered by runtime guards (29.7).

## 29.6 Device matrix

| Class | Purpose |
|---|---|
| Floor iPhone | PR gate and floor evidence |
| Current iPhone | Upper bound and regression context |
| Floor iPad | iPadOS floor evidence |
| Apple silicon Mac (M1) | macOS floor, also the device-lab host |

Exact models are chosen in Phase 0 and recorded in `perf/budgets.yaml`.

## 29.7 Runtime guards

These live in the `content-filtering` and `model-management` effect shells and
fail open: content stays visible and the extension shows why it is paused
(REQ-LOCAL-INFERENCE).

1. First-run self-check: classify a small fixed set; if latency exceeds the
   device budget, mark inference unsupported on this device.
2. Thermal state `.serious` or `.critical`: pause inference until `.nominal`
   or `.fair`.
3. Low Power Mode on: pause inference (user can opt back in).
4. Memory warning: unload the model; reload on next visible item.
5. Visible-first classification, batching, cancellation of off-screen and stale
   requests, and a per-minute classification cap from the budgets file.

## 29.8 Field data without telemetry

No performance data leaves the device through unpolar. Xcode Organizer shows
energy, hang and launch reports from users who opted in to share analytics with
developers through Apple. MetricKit payloads may be shown on a local diagnostics
screen; they are not uploaded in R1.

**Acceptance:** Phase 0 records measured values for every metric on every
matrix device; the budgets file has no `null` before the first external build;
a seeded slowdown (an added delay in the inference loop) fails PERF-01 on the
floor iPhone; the archived app's `Info.plist` contains the chosen capability key.
