---
type: Issue
id: "R3-05"
trail: R3-PLAT
release: R3
repository: github.com/bajor/unpolar
depends_on: ["R3-04", "R3-07"]
owner_gate: true
status: Deferred
---
# R3-05. R3 Chrome & Firefox release sign-off, store & app distribution (CWS, AMO, desktop, Android), limits publication, and R4 unlock

**[user requirement, 2026-12-26 UTC; amended 2026-12-27 UTC by [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md) and [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md); Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Formal R3 release closure and owner sign-off gate verifying every admitted
desktop Chrome, desktop Firefox (`Windows 11 x64`, `Linux x86_64`, `macOS
Apple Silicon`), and Firefox for Android (`Android arm64` companion app +
extension, if admitted by `R3-01`) build, publishing the measured
cross-platform limits on `unpolar-performance`, completing authorized Chrome
Web Store, Mozilla AMO, desktop companion, and Android companion app
distribution, and unlocking Release R4 (catalog-driven engine optimization,
`R4-01`..`R4-08`).

**Non-blocking Android deferral rule [user requirement, 2026-12-27 UTC]:** if
the owner deferred Android in `R3-01`, `R3-01` removes `"R3-07"` from `R3-05`'s
`depends_on` and leaves `R3-06`/`R3-07` `Deferred` (with a dated deferral note
referencing `R3-01`, never falsely marked `Done`), so Android deferral **never
blocks `R3-05` or desktop Chrome + Firefox release closure**. `R3-05` ships the
admitted desktop matrix, records Android as explicitly owner-deferred on
`unpolar-performance` and `unpolar-website`, and unlocks R4 cleanly.

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  through [Task R3-04](R3-04-r3-windows-linux-macos-desktop-builds-and-e2e.md),
  [Task R3-06](R3-06-r3-android-arm64-engine-profile.md), and
  [Task R3-07](R3-07-r3-android-companion-app-and-firefox-extension.md)
- [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
  and [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Gate catalog (`PLAT-01`, `PERF-09`, `PERF-13`, `SEC-01`, `LEGAL-01`, `REL-01`, `WEB-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Mandatory green R3 exit-gate audit across all admitted R3 targets:**
   - Verify green `PLAT-01`, `BUILD-01`, `MOD-01`, `TOK-02`, `PERF-09`,
     `PERF-13`, `SITE-01`, `SEC-01` (including `0`-byte non-loopback proof on
     Android despite `INTERNET`, when Android is admitted), `CFG-01`,
     `LEGAL-01`, `FREE-01`, `OSS-01`, and `REL-01` across all `R3-01`-admitted
     targets (`Windows 11 x64 × Chrome/Firefox`, `Linux x86_64 × Chrome/Firefox`,
     `macOS Apple Silicon × Chrome/Firefox`, and `Android arm64 × Firefox` if
     admitted, plus R1/R2 Apple+Safari regression guard), confirming zero R5
     BYOM/imported-site code, zero training code, zero collection, and zero
     paid/billing code entered R3.
2. **Cross-platform limits & baseline publication (`unpolar-performance`):**
   - Publish frozen R3 baselines and measured limits (Chrome & Firefox Native
     Messaging `<= 1,000,000`-byte conservative cap, `allowed_origins` vs
     `allowed_extensions`, MV3 service-worker & `background.scripts` event-page
     lifecycles, Firefox ungranted `host_permissions`, Windows 11 / Linux
     `backend-ggml-cpu` vs `backend-ggml-vulkan` no-dGPU laptop measurements &
     optimization deltas, Windows Authenticode signing + observed SmartScreen
     behavior & Chrome/Mozilla registry installer, native Linux `.deb`/`.rpm`
     system manifests with Flatpak/Snap Chrome excluded and `R3-01`-measured
     Snap/Flatpak Firefox outcome, macOS `arm64`-only Developer ID helper,
     AMO `data_collection_permissions` disposition, Android `floor-android`
     `16 KiB` `arm64` CPU + authenticated `127.0.0.1` loopback + `specialUse`
     FGS + `docs/32` model delivery measurements or owner deferral record, and
     explicit `Android × Chrome` / `iOS/iPadOS × Firefox` / `Windows 10` /
     `Edge` exclusion notes) on `github.com/bajor/unpolar-performance` via
     `refresh-limits` + `bro-visual-review`.
3. **Owner-authorized distribution & store submissions:**
   - Publish authorized builds/extensions for the verified R3 matrix:
     - **Chrome Web Store:** Chrome MV3 extension;
     - **Mozilla Add-ons (AMO):** Firefox MV3 extension (desktop + Android
       `gecko_android` if admitted, with `R3-01`-verified
       `data_collection_permissions`, reviewer notes, and the required
       reproducible AMO source-code archive + build instructions for compiled
       TypeScript);
     - **Desktop companions:** Authenticode-signed Windows installer +
       `unpolar-host.exe` (`signtool verify /pa`), native Linux `.deb`/`.rpm`
       packages, and Developer ID signed `arm64`-only macOS DMG;
     - **Android companion app (if admitted by `R3-01`):** Google Play release
       (with `specialUse` FGS declaration, Data Safety `Data Not Collected` +
       `INTERNET`-for-loopback disclosure, `16 KiB` aligned `arm64-v8a`, and
       `R3-01`-approved `docs/32` model delivery) and/or signed direct APK
       channel approved in `R3-01`.
   - Update `github.com/bajor/unpolar-website` (`WEB-01`) with supported
     platforms (`iOS/iPadOS/macOS Safari`, `Windows/Linux/macOS Chrome &
     Firefox`, and `Android Firefox` if admitted), hardware requirements, and
     plain-language limits.
4. **R4 unlock:**
   - Record owner sign-off closing R3 and unlocking R4 engine optimization
     ([R4-01](R4-01-r4-engine-optimization-catalog-and-profiling-gate.md)
     through
     [R4-08](R4-08-r4-engine-optimization-release-signoff-and-r5-unlock.md)).

## Verification and acceptance

- All owned floor devices for `R3-01`-admitted targets (plus Apple baseline
  `floor-mobile` and `floor-mac`, with Android or any other `R3-01`-deferred
  OS explicitly recorded as owner-deferred / out of R3 closure so missing
  hardware or an Android deferral never deadlocks desktop R3 or R4) have green
  archived R3 evidence with zero regressions on Apple R1/R2 targets.
- `unpolar-performance` passes `make check` and `verify_performance_sync.py all`.
- Owner sign-off is recorded before any R4 implementation card starts.

## Stop conditions

Do not start before `R3-04` and (unless removed by an `R3-01` owner Android
deferral) `R3-07` are `Done`. Never publish store builds without
explicit owner authorization. Never distribute unsigned Windows installers or
`unpolar-host.exe` binaries (`signtool verify /pa` mandatory; SmartScreen
reputation also verified on `floor-windows`).
