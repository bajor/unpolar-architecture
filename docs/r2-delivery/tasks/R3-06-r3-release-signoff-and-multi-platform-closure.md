---
type: Issue
id: "R3-06"
trail: R3-PLAT
release: R3
repository: github.com/bajor/unpolar
depends_on: ["R3-04", "R3-05"]
owner_gate: true
status: Deferred
---
# R3-06. R3 multi-platform & multi-browser release sign-off, store submissions, limits publication, and R4 unlock

**[user requirement, 2026-12-26 UTC; Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Formal R3 release closure and owner sign-off gate verifying every shipped
Windows, Linux, macOS (non-Safari), and hardware-restricted Android build,
publishing the measured cross-platform limits on `unpolar-performance`,
completing authorized store/distribution submissions, and unlocking Release R4
(BYOM, Core ML ANE, imported sites).

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  through [Task R3-05](R3-05-r3-hardware-restricted-android-app-and-browser-extension.md)
- [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Gate catalog (`PLAT-01`, `PERF-09`, `PERF-13`, `SEC-01`, `LEGAL-01`, `REL-01`, `WEB-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Mandatory green R3 exit-gate audit across all platforms:**
   - Verify green `PLAT-01`, `BUILD-01`, `MOD-01`, `TOK-02`, `PERF-09`,
     `PERF-13`, `SITE-01`, `SEC-01`, `CFG-01`, `LEGAL-01`, `FREE-01`,
     `OSS-01`, and `REL-01` across all `R3-01`-admitted targets (`Windows x64 ×
     Chrome/Edge/Firefox`, `Linux x86_64 × Firefox/Chrome`, `macOS ×
     Chrome/Edge/Firefox`, and hardware-restricted `Android arm64-v8a ×
     Firefox/Edge`, plus R1/R2 Apple+Safari regression guard), confirming
     zero R4 BYOM/imported-site code, zero training code, zero collection, and
     zero paid/billing code entered R3.
2. **Cross-platform limits & baseline publication (`unpolar-performance`):**
   - Publish frozen R3 baselines and measured platform/browser limits (desktop
     Native Messaging, MV3 worker lifecycle, Windows/Linux GPU backends,
     macOS non-Safari helper, Android hardware floor & IPC results, and
     `Android × Chrome` exclusion note) on `github.com/bajor/unpolar-performance`
     via `refresh-limits` + `bro-visual-review`.
3. **Owner-authorized distribution & store submissions:**
   - Publish authorized builds/extensions for the verified R3 matrix: Chrome
     Web Store, Microsoft Edge Add-ons, Mozilla Add-ons (AMO, with required
     source bundle), Windows/Linux/macOS companion installers, and
     hardware-restricted Android distribution (Play Store with Device Catalog
     exclusions and/or GitHub Releases APK, per owner decision in `R3-01`),
     updating `github.com/bajor/unpolar-website` (`WEB-01`) with supported
     platforms, hardware requirements, and plain-language limits.
4. **R4 unlock:**
   - Record owner sign-off closing R3 and unlocking R4 (`BYOM-01`,
     `BMB-R4-01`, `BYOM-02`..`BYOM-07`, `ANE-01`, `080`..`082a`, `SITE-R4-01`).

## Verification and acceptance

- All owned floor devices for `R3-01`-admitted targets (plus Apple baseline
  `floor-mobile` and `floor-mac`, with any `R3-01`-excluded or owner-deferred
  target explicitly recorded as `build-only` / out of R3 closure so missing
  unadmitted hardware never deadlocks R4) have green archived R3 evidence with
  zero regressions on Apple R1/R2 targets.
- `unpolar-performance` passes `make check` and `verify_performance_sync.py all`.
- Owner sign-off is recorded before any R4 implementation card starts.

## Stop conditions

Do not start before `R3-04` and `R3-05` are `Done`. Never publish store builds
without explicit owner authorization.
