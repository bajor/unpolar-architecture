---
name: device-perf
description: Use to run on-device performance validation for unpolar on the device lab's required floor devices (one mobile iOS/iPadOS floor device — iPad Air M3 or iPhone Air, ADR-0065 — plus MacBook Air M4) - the PERF-01 engine benchmark, the PERF-02 Safari scroll session, MODEL-05 on device and the battery sustained run - following the validation protocol: fresh handler process per case, kernel peak footprint, 3 consecutive completions and kernel termination records.
---

# device-perf (draft)

Draft for the unpolar monorepo. Protocol: `docs/architecture/29-device-performance.md`
section 29.8. The `make` targets are added in tasks `022`, `026a`, and `079`.

## Prerequisites

1. The device-lab Mac has the floor devices connected (via USB cable or paired
   over the local network via `devicectl` — wireless required for battery runs),
   unlocked, in Developer Mode, with the unpolar Safari extension enabled
   (one-time manual step per device).
2. Each device runs the OS build listed under `devices` in `perf/budgets.yaml`.
   If not, record the OS build change in the telemetry and run optional
   `handler-limit-probe` diagnostics on major OS upgrades (not a blocking gate).
3. The agent user may run `sudo log collect --device-udid <udid>` and nothing
   else as root. Without root, kernel termination records cannot be collected
   (measured in M-2026-11-11).
4. Because `devicectl device copy from --domain-type appGroupDataContainer`
   fails with CoreDevice error `7000/11007` on iPadOS 26.6.2 (`M-2026-12-09`),
   export `.appex` telemetry via `XCUITest` attachments (`.xcresult`) or copy
   from the containing app harness to `Documents/export/` and pull via
   `devicectl device copy from --domain-type appDataContainer`.
5. Energy runs: devices on battery, connected by wireless debugging; Power
   Profiler reads 0 while charging.

## Engine benchmark (PERF-01, MODEL-05 on device)

```text
# devices: one required mobile device (floor-ipad or floor-iphone ->
# floor-mobile, ADR-0065) plus floor-mac (perf/budgets.yaml)
for device in required_devices():
  if os_build(device) != budgets.devices[device].os_build:
    NOTE("OS changed; optionally run handler-limit-probe on major upgrade")
  record thermal_state, charging_state, low_power_mode
  # case = artifact, compute unit, batch, tokens
  for case in load("perf/fixtures/engine-cases.yaml"):
    if not in_envelope(case, profile(device)):
      FAIL("outside the envelope (PERF-08)")
    for attempt in 1..3:                  # 3 consecutive completions
      pid, start = restart_handler(device)   # verify a new PID
      result = run_case(pid, case, corpus=ENGINE_CORPUS)
      if result.terminated:
        rec = sudo_log_collect(device, pid, result.interval)
        FAIL(case, attempt, rec.reason, rec.footprint_kb)
      require all_finite(result.outputs)                    # MODEL-05
      require max_abs_diff(result.outputs, cpu_ref) <= 0.01 # MODEL-05
      peak = result.ledger_phys_footprint_peak  # kernel value
      require peak <= caps[profile].peak_handler_footprint_mb
      write("build/perf/<device>/<case>/<attempt>.jsonl")
  compare p50, p95, load time and peak with main on this device
annotate: device, case, peak MB, cap, p50/p95 ms, load ms, delta
```

## Scroll session (PERF-02)

XCUITest drives Safari separately over `perf/fixtures/pages/x-feed-v1.html` and
`perf/fixtures/pages/instagram-feed-v1.html` (`ADR-0062`) on an isolated
network, A/B against the extension's own pause setting. Record frame gaps over
the threshold, handler relaunches per minute, items classified and peak
footprint. Energy only on battery over wireless debugging.

## Sustained runs (release tier)

On battery over wireless debugging:
1. `300 s` continuous scroll/latency run (`sustained_run`), asking up to **3**
   questions on `floor-mobile` and up to **9** on `floor-mac` (`ADR-0066`).
   Record items per second per `30 s` window and thermal state transitions.
2. Platform-specific energy run (`sustained_battery_run`, section 29.7 and
   `perf/budgets.yaml`):
   - On `floor-mobile` (`iPad Air M3`): `300 s` saturated-duty capture with
     Xcode Power Profiler / `powerlog` trace attached to the `approve` gate
     (never `2,100 s` waiting for two 5% battery steps).
   - On `floor-mac` (`Mac16,12`): `2,100 s` (35-minute) battery drain run at
     real scroll arrival rate recording `IOPSCopyPowerSourcesInfo` 1%-step
     drain, `caffeinate -dimsu` + Power Profiler trace (no `sudo` / `powermetrics`),
     start/end battery and thermal state (`docs/architecture/29-device-performance.md`
     section 29.7).

## Outputs

- `build/perf/**` JSONL per attempt: device, OS build, artifact digest,
  settings, PID and start time, kernel peak, latencies, outputs-finite flag.
- A GitHub Actions job summary table (`GITHUB_STEP_SUMMARY`, `ADR-0070`).
- When a value will be used in `perf/budgets.yaml` or the ledger: a measurement
  record under `performance/measurements/` (outside read-only `docs/architecture/`),
  then a protected change.

## Never

- Use a sampled maximum as the peak, or count one completion that did not
  repeat.
- Compare runs with different artifact digests, runtime versions, settings or
  power states.
- Reuse a termination record that does not match the PID and time window.
- Measure energy while charging.

## Acceptance

Every required device and case has 3 consecutive fresh-process completions or
a recorded blocker, no cap is exceeded, regressions are within
`max_regression_pct`, and the annotation is posted.
