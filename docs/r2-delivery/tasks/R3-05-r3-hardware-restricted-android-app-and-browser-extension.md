---
type: Issue
id: "R3-05"
trail: R3-EXT
release: R3
repository: github.com/bajor/unpolar
depends_on: ["R3-02", "R3-03"]
owner_gate: false
status: Deferred
---
# R3-05. Hardware-restricted Android companion app, Firefox/Edge Android extension integration, and device qualification

**[user requirement, 2026-12-26 UTC; Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Builds and qualifies the hardware-restricted Android version of unpolar over
the R3 `android-decision` Rust engine (`pico-t`, up to 3 questions/domain),
pairing it with **Firefox for Android** (primary) and, if approved in `R3-01`,
**Microsoft Edge for Android** (secondary).

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  (approved Android IPC transport, RAM/ISA hardware floor, and Edge Android
  go/no-go decision)
- [Task R3-02](R3-02-r3-windows-linux-android-native-engine-builds.md) and
  [Task R3-03](R3-03-r3-shared-mv3-extensions-and-native-messaging-host.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Gate catalog (`PLAT-01`, `PERF-09`, `PERF-13`, `PRIV-03`, `SEC-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Layered Android hardware floor enforcement (`REQ-PLATFORM-FLOOR`):**
   - Package strictly 64-bit **`arm64-v8a`** (zero 32-bit `armeabi-v7a`) with
     the `R3-01`-locked `<uses-feature>` declarations and Google Play Console
     Device Catalog exclusion rules.
   - Implement a hard startup runtime check querying `ActivityManager.MemoryInfo`
     (enforcing the `R3-01`-locked `>= 8 GB` / `>= 12 GB` RAM floor) and CPU
     ISA flags locked in `R3-01`; devices below the floor
     are refused cleanly with an EN/PL explanation and never attempt model load
     or OOM-crash.
2. **Android companion app & authenticated local-inference bridge (`REQ-LOCAL-INFERENCE`, `PLAT-01`):**
   - Build the Android companion app hosting `unpolar-inference` (`pico-t`,
     bundled defaults, filter/site settings, mandatory consent agreement,
     encrypted backup-excluded local storage matching `PRIV-03`, zero cloud
     sync `CFG-01`, zero telemetry `REQ-NO-COLLECTION`).
   - Implement the `R3-01`-locked Android IPC transport and token pairing flow
     (e.g., authenticated `127.0.0.1` loopback endpoint with per-install secret
     bearer token defending against other local Android apps that can spoof
     `Origin`, strict `Origin`/CORS refusal of arbitrary web pages, and
     Foreground Service lifecycle — rejecting both unauthenticated web-page
     probes and unauthorized local-app probes with spoofed `Origin` in
     `PLAT-01`).
3. **Firefox for Android (and conditional Edge for Android) qualification:**
   - Wire the Firefox for Android WebExtension (and Edge for Android if
     approved in `R3-01`) to the local Android inference bridge, preserving
     `REQ-REVEAL-PRECEDENCE`, `REQ-SITE-CHOICE`, fail-open behavior, and
     per-post 5 s p95 deadline on `floor-android` for EN and PL `1,200`-char
     workloads.
   - Verify sustained-scroll thermal stability, memory headroom, and Doze /
     background-lifecycle recovery on physical `floor-android`.

## Verification and acceptance

- `PLAT-01` security tests prove unauthenticated web-page probes and
  unauthorized local-app probes with a spoofed `Origin` header are rejected,
  and below-floor Android hardware triggers clean refusal without loading
  weights.
- Physical `floor-android` runs meet `<= 5 s` p95 latency, memory bounds, and
  sustained-scroll stability for `x` and `instagram` fixtures in Firefox for
  Android (and Edge for Android if enabled in `R3-01`).
- Inline behavioral tests (`@task-R3-05`, `@REQ-PLATFORM-FLOOR`,
  `@REQ-CROSS-PLATFORM-LIMITS`, `@REQ-MULTI-BROWSER-EXTENSION`) cover floor
  refusal, authenticated IPC, fail-open, and reveal precedence.

## Stop conditions

Do not start before `R3-02` and `R3-03` are `Done`. Never target `Android ×
Chrome` as a browser extension (infeasible — Chrome for Android has no
extension support). Never relax the Android hardware floor to admit devices
that OOM or breach the 5 s p95 budget.
