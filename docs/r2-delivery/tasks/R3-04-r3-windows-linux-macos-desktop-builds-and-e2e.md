---
type: Issue
id: "R3-04"
trail: R3-EXT
release: R3
repository: github.com/bajor/unpolar
depends_on: ["R3-02", "R3-03"]
owner_gate: false
status: Deferred
---
# R3-04. Windows, Linux, and macOS non-Safari desktop builds, installers, and browser E2E qualification

**[user requirement, 2026-12-26 UTC; Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Packages, qualifies, and verifies the desktop R3 builds across the verified
Tier-1 and Tier-2 desktop combinations:
- `Windows (11/10 x64) × Chrome`, `Edge`, `Firefox`
- `Linux (x86_64) × Firefox`, `Chrome`
- `macOS (Apple Silicon) × Chrome`, `Edge`, `Firefox`

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md),
  [Task R3-02](R3-02-r3-windows-linux-android-native-engine-builds.md), and
  [Task R3-03](R3-03-r3-shared-mv3-extensions-and-native-messaging-host.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Gate catalog (`PLAT-01`, `PERF-09`, `PERF-13`, `SEC-01`, `LEGAL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Windows 11/10 x64 desktop companion & installer:**
   - Package `unpolar-host` with the R3 `windows-decision` engine artifact,
     default model (`basal-omni-pico`), per-user filter/settings UI, and
     installer/uninstaller registering and cleanly removing per-user Native
     Messaging host manifests for Chrome, Edge, and Firefox (`HKCU`).
   - Enforce documented Windows hardware floor checks (`REQ-PLATFORM-FLOOR`)
     and verify clean operation under Windows Defender.
2. **Linux x86_64 desktop companion & native packages:**
   - Package `unpolar-host` with the R3 `linux-decision` engine artifact and
     native distro packages (`.deb` / `.rpm` / AppImage as locked in `R3-01`)
     installing per-user Native Messaging manifests for Firefox and Chrome,
     plus plain-language documentation of Flatpak/Snap sandbox limitations.
3. **macOS Apple Silicon non-Safari companion (`Chrome`, `Edge`, `Firefox`):**
   - Package the `R3-01`-approved non-sandboxed Developer ID signed
     **`arm64`-only** `unpolar-host` helper / DMG installer reusing R2's macOS
     Metal Rust engine (enforcing the Apple silicon floor directly via the
     single-slice `arm64` build), registering Native Messaging manifests for
     Chrome, Edge, and Firefox while keeping the App Store Safari app's sandbox
     untouched.
4. **Desktop browser E2E & performance qualification (`REQ-CROSS-PLATFORM-LIMITS`, `REQ-MULTI-BROWSER-EXTENSION`):**
   - Run automated fixture scroll/dim/reveal/consent/timeout E2E suites on
     owned floor hardware for every desktop OS × browser combination admitted
     by `R3-01` (`floor-windows`, `floor-linux`, `floor-mac`), confirming
     `<= 5 s` p95 per-post latency on EN and PL `1,200`-char workloads, zero
     stale re-dimming after manual reveal, Windows/Linux hardware-floor refusal
     checks, and zero unauthorized network calls. Any desktop platform given an
     owner-approved exclusion or deferral in `R3-01` stays `build-only` and is
     recorded explicitly rather than blocking closure.

## Verification and acceptance

- Every `R3-01`-admitted desktop OS × browser combination passes `PLAT-01`,
  `SEC-01`, E2E fixture journeys, and `<= 5 s` p95 latency/memory checks on its
  owned floor machine (with any `R3-01`-excluded/deferred target recorded as
  `build-only` / out of R3 closure).
- Inline behavioral tests (`@task-R3-04`, `@REQ-CROSS-PLATFORM-LIMITS`,
  `@REQ-MULTI-BROWSER-EXTENSION`, `@REQ-PLATFORM-FLOOR`) verify install,
  Native Messaging registration, uninstall cleanup, and end-to-end filtering.

## Stop conditions

Do not start before `R3-02` and `R3-03` are `Done`. Never silently claim a
platform passed without running on its owned floor hardware (`ADR-0076`).
