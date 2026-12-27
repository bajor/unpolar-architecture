---
type: Issue
id: "R3-05"
trail: R3-PLAT
release: R3
repository: github.com/bajor/unpolar
depends_on: ["R3-04"]
owner_gate: true
status: Deferred
---
# R3-05. R3 desktop Chrome release sign-off, Chrome Web Store & desktop distribution, limits publication, and R4 unlock

**[user requirement, 2026-12-26 UTC; amended 2026-12-27 UTC by [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md); Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Formal R3 release closure and owner sign-off gate verifying every shipped
desktop Google Chrome build (`Windows`, `Linux`, `macOS`), publishing the
measured cross-platform limits on `unpolar-performance`, completing authorized
Chrome Web Store and desktop companion distribution, and unlocking Release R4
(catalog-driven engine optimization, `R4-01`..`R4-08`).

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  through [Task R3-04](R3-04-r3-windows-linux-macos-desktop-builds-and-e2e.md)
- [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Gate catalog (`PLAT-01`, `PERF-09`, `PERF-13`, `SEC-01`, `LEGAL-01`, `REL-01`, `WEB-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Mandatory green R3 exit-gate audit across all desktop Chrome targets:**
   - Verify green `PLAT-01`, `BUILD-01`, `MOD-01`, `TOK-02`, `PERF-09`,
     `PERF-13`, `SITE-01`, `SEC-01`, `CFG-01`, `LEGAL-01`, `FREE-01`,
     `OSS-01`, and `REL-01` across all `R3-01`-admitted targets (`Windows x64 ×
     Chrome`, `Linux x86_64 × Chrome`, `macOS Apple Silicon × Chrome`, plus
     R1/R2 Apple+Safari regression guard), confirming zero R5 BYOM/imported-site
     code, zero training code, zero collection, and zero paid/billing code
     entered R3.
2. **Cross-platform limits & baseline publication (`unpolar-performance`):**
   - Publish frozen R3 baselines and measured desktop Chrome limits (Native
     Messaging `<= 1,000,000`-byte conservative cap against Chrome's `1 MB`
     limit / `64 MB`, MV3 worker lifecycle, Windows 11 / Linux
     `backend-ggml-cpu` vs `backend-ggml-vulkan` no-dGPU laptop measurements &
     optimization deltas, Windows Authenticode signing + observed SmartScreen
     behavior & registry installer, native Linux `.deb`/`.rpm` system manifest
     `/etc/opt/chrome/native-messaging-hosts/` with Flatpak/Snap Chrome
     excluded, macOS `arm64`-only Developer ID helper, and explicit
     Android/Windows 10/Edge/Firefox exclusion notes) on
     `github.com/bajor/unpolar-performance` via `refresh-limits` +
     `bro-visual-review`.
3. **Owner-authorized distribution & store submission:**
   - Publish authorized builds/extension for the verified R3 matrix: Chrome Web
     Store (MV3 extension), Authenticode-signed Windows installer +
     `unpolar-host.exe` (verified via `signtool verify /pa`), native Linux
     `.deb`/`.rpm` packages (standard Chrome packages only; Flatpak/Snap
     excluded), and Developer ID signed `arm64`-only macOS DMG, updating
     `github.com/bajor/unpolar-website` (`WEB-01`) with supported platforms
     (`iOS/iPadOS/macOS Safari` + `Windows/Linux/macOS Chrome`), hardware
     requirements, and plain-language limits.
4. **R4 unlock:**
   - Record owner sign-off closing R3 and unlocking R4 engine optimization
     ([R4-01](R4-01-r4-engine-optimization-catalog-and-profiling-gate.md)
     through
     [R4-08](R4-08-r4-engine-optimization-release-signoff-and-r5-unlock.md)).

## Verification and acceptance

- All owned floor devices for `R3-01`-admitted targets (plus Apple baseline
  `floor-mobile` and `floor-mac`, with any `R3-01`-excluded or owner-deferred
  OS explicitly recorded as `build-only` / out of R3 closure so missing
  unadmitted hardware never deadlocks R4) have green archived R3 evidence with
  zero regressions on Apple R1/R2 targets.
- `unpolar-performance` passes `make check` and `verify_performance_sync.py all`.
- Owner sign-off is recorded before any R4 implementation card starts.

## Stop conditions

Do not start before `R3-04` is `Done`. Never publish store builds without
explicit owner authorization. Never distribute unsigned Windows installers or
`unpolar-host.exe` binaries (`signtool verify /pa` mandatory; SmartScreen
reputation also verified on `floor-windows`).
