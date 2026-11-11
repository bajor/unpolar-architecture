---
name: handler-limit-probe
description: Use when a required test device gets a new OS build, when a device class is added to the matrix, or when a device measurement disagrees with the caps. Re-measures the Safari extension handler's per-process memory limit and how mapped, copied and accelerator memory is charged, writes a measurement record and checks the caps against it. Never changes caps itself.
---

# handler-limit-probe (draft)

Draft for the unpolar monorepo. Method from measurements M-2026-11-10 and
M-2026-11-11 (`docs/architecture/measurements/`). The probe app lives in
`perf/probe/`; the `make` targets are proposed in bootstrap PR [4/8].

## Why

The caps are 70% of the limit the kernel reports for the handler (iOS 130 MB of
188.7 MB; macOS 730 MB of 1,048.6 MB). An OS update can change that limit. The
probe detects it before a release depends on old numbers.

## Steps

1. Build and install `perf/probe` for the device with `make handler-probe-build
   DEVICE_CLASS=<class>`. Release configuration, development signing.
2. Idle reading in a fresh handler process: `phys_footprint`,
   `limit_bytes_remaining`, `os_proc_available_memory()` (iOS), the
   `task_info` revision count, the model identifier and
   `ProcessInfo.physicalMemory` (the floor value for `device_floor`).
3. Kill confirmation (iOS): ramp dirty memory in 1 MiB steps from 8 MiB below
   the computed limit until the process ends; collect the kernel `memorystatus`
   record with `sudo log collect --device-udid <udid>` and match it by PID and
   time.
4. Charging rules: 32 MiB and 128 MiB files, each as read-only mapping, heap
   copy and private written mapping; the shipped pico file as read-only
   mapping only (its heap copy did not complete on iPhone or iPad in
   M-2026-11-11). Record the footprint increment in the same process.
5. Compare against the caps:

   ```text
   limit = idle.phys_footprint + idle.limit_bytes_remaining
   candidate_cap = floor_to_10mb(0.70 * limit / 1e6)
   heap = heap_increment(file_128mib)   # M-2026-11-11: 134.3 MB, the file size
   if candidate_cap < caps[profile].peak_handler_footprint_mb:
       FAIL("cap unsafe on this OS build: open a protected change lowering it")
   elif mapped_increment(pico) > 5 MB or heap < 0.95 * size(file_128mib):
       FAIL("memory accounting changed: weight-mapping rule needs review")
   else:
       PASS; a higher candidate is informational only
   ```

6. Write `docs/architecture/measurements/M-<date>-handler-limit-<os>/index.md`
   with device, OS build, values, evidence paths and what was not measured.
7. Open a protected change that updates `devices.<class>.os_build` in
   `perf/budgets.yaml`, `device_floor.<category>.min_physical_memory_bytes` if
   it was missing, and the cap only if step 5 failed.

## Never

- Treat the last sample before a kill as the limit; use the kernel values.
- Raise a cap from a single probe run; raising needs a maintainer decision.
- Substitute an old or unmatched termination record.

## Acceptance

The measurement record exists, the comparison in step 5 is reported, and any
unsafe cap has a protected change open before the next release.
