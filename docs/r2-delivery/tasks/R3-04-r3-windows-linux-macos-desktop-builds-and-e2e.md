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
# R3-04. Windows, Linux, and macOS Chrome desktop builds, installers, and E2E qualification

**[user requirement, 2026-12-26 UTC; Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Packages, qualifies, and verifies the desktop Google Chrome R3 builds strictly
for:
- `Windows 11 x64 × Chrome` (EOL Windows 10 excluded)
- `Linux (x86_64) × Chrome` (native `.deb`/`.rpm` packages only)
- `macOS (Apple Silicon) × Chrome`

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md),
  [Task R3-02](R3-02-r3-windows-linux-native-engine-builds.md), and
  [Task R3-03](R3-03-r3-chrome-mv3-extension-and-native-messaging-host.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Gate catalog (`PLAT-01`, `PERF-09`, `PERF-13`, `SEC-01`, `LEGAL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Windows 11 x64 Chrome companion, registry installer & Authenticode signing (`PLAT-01` packaging checks) [user requirement, 2026-12-26 UTC]:**
   - Package `unpolar-host.exe` with the R3 `windows-decision` engine artifact
     (`backend-ggml-cpu` / `backend-ggml-vulkan`), default model
     (`basal-omni-pico` or `R3-01`-locked profile), per-user filter/settings
     UI, and an installer/uninstaller that writes and cleanly removes the
     per-user Chrome Native Messaging registry entry
     (`HKCU\Software\Google\Chrome\NativeMessagingHosts`).
   - **Digitally sign (Authenticode)** both the Windows installer and
     `unpolar-host.exe` using the `R3-01`-approved signing pipeline and add
     automated `signtool verify /pa` verification to `PLAT-01` (`make
     check-platform` release check); empirically test SmartScreen behavior on
     `floor-windows` (`[assumption]` signing is necessary to eliminate unsigned
     warnings, while SmartScreen reputation is also observed on real installs).
   - Enforce the `R3-01`-locked Windows hardware floor refusal check
     (`REQ-PLATFORM-FLOOR`) and verify clean cold-start/runtime behavior under
     Windows Defender.
2. **Linux x86_64 Chrome companion & native `.deb` / `.rpm` packages (`PLAT-01` packaging checks) [user requirement, 2026-12-26 UTC]:**
   - Package `unpolar-host` with the R3 `linux-decision` engine artifact
     (`backend-ggml-cpu` / `backend-ggml-vulkan`) strictly as native system
     **`.deb` and `.rpm`** packages at launch installing Chrome's system-wide
     Native Messaging manifest at `/etc/opt/chrome/native-messaging-hosts/`
     (never writing into user home directories from root packages), adding
     package manifest & `allowed_origins` verification to `PLAT-01`, and
     enforcing the `R3-01`-locked Linux hardware floor refusal check.
   - **Support standard native Google Chrome packages only at launch:**
     explicitly exclude Flatpak (and Snap) Chrome (whose sandbox can block
     Native Messaging connections to `unpolar-host`) and surface clear EN/PL
     setup guidance & diagnostics when a user attempts to connect from a
     sandboxed Chrome build.
3. **macOS Apple Silicon Chrome companion (`PLAT-01` packaging check):**
   - Package the `R3-01`-approved non-sandboxed Developer ID signed
     **`arm64`-only** `unpolar-host` helper / DMG installer reusing R2's macOS
     Metal Rust engine (enforcing the Apple silicon floor directly via the
     single-slice `arm64` build, verified by `lipo -archs` in `PLAT-01`),
     registering the Chrome Native Messaging manifest
     (`~/Library/Application Support/Google/Chrome/NativeMessagingHosts`)
     while keeping the App Store Safari app's sandbox untouched.
4. **Desktop Chrome E2E & worst-case no-dGPU laptop performance qualification (`REQ-CROSS-PLATFORM-LIMITS`, `REQ-MULTI-BROWSER-EXTENSION`):**
   - Run automated Chrome fixture scroll/dim/reveal/consent/timeout E2E suites
     and full end-to-end latency profiling (breaking down extension + Native
     Messaging IPC + engine inference) on owned floor hardware for every OS
     admitted by `R3-01` — specifically **no-dGPU floor laptops** for
     `floor-windows` and `floor-linux` (native `.deb`/`.rpm` Chrome) plus
     `floor-mac` — confirming `<= 5 s` p95 per-post latency on EN and PL
     `1,200`-char workloads (iterating with `R3-02`/`R3-03` optimization if
     any stage exceeds budget), zero stale re-dimming after manual reveal,
     Windows/Linux hardware-floor refusal checks, valid Windows Authenticode
     signatures, and zero unauthorized network calls. Any OS given an
     owner-approved exclusion or deferral in `R3-01` stays `build-only` and is
     recorded explicitly rather than blocking closure.

## Verification and acceptance

- Every `R3-01`-admitted desktop OS (`Windows`, `Linux`, `macOS`) with Google
  Chrome passes `PLAT-01`, `SEC-01`, E2E fixture journeys, and `<= 5 s` p95
  latency/memory checks on its owned floor machine (with any
  `R3-01`-excluded/deferred OS recorded as `build-only` / out of R3 closure).
- Inline behavioral tests (`@task-R3-04`, `@REQ-CROSS-PLATFORM-LIMITS`,
  `@REQ-MULTI-BROWSER-EXTENSION`, `@REQ-PLATFORM-FLOOR`) verify install, Chrome
  Native Messaging registration, uninstall cleanup, and end-to-end filtering.

## Stop conditions

Do not start before `R3-02` and `R3-03` are `Done`. Never add Android, Edge, or
Firefox packaging. Never silently claim an OS passed without running on its
owned floor hardware (`ADR-0076`).
