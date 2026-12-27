---
type: Issue
id: "R4-08"
trail: R4-CORE
release: R4
repository: github.com/bajor/unpolar
depends_on: ["R4-07b"]
owner_gate: true
status: Deferred
---
# R4-08. R4 engine optimization release sign-off, cross-platform `PERF-13` qualification, `unpolar-performance` publication, and R5 unlock

**[user requirement, 2026-12-27 UTC; Deferred to R4; [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)]**
Formal R4 release closure and owner sign-off gate integrating the optimized R4
`unpolar-inference` engine across all shipped R1–R3 targets (`iOS/iPadOS
Safari`, `macOS Safari`, `Windows 11 x64 Chrome & Firefox`, `Linux x86_64
Chrome & Firefox`, `macOS Chrome & Firefox`, and `Android arm64 Firefox` when
admitted by `R3-05`), verifying full cross-platform `PERF-13` and `OPT-01`
qualification, publishing the complete adopted/rejected optimization ledger on
`unpolar-performance`, and unlocking Release R5 (BYOM, Core ML ANE, imported
sites).

## Read first

- [Task R4-00a](R4-00a-r4-linux-multitrack-supervisor-and-host-provisioning.md),
  [Task R4-00b](R4-00b-r4-osie-pre-triage-and-parallel-analysis-completion.md),
  [Task R4-01](R4-01-r4-engine-optimization-catalog-and-profiling-gate.md)
  through [Task R4-07b](R4-07b-r4-apple-perf13-frontier-promotion-and-three-repo-docs.md)
- [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)
  and [ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)
- [Section 38](../../38-r4-engine-optimization.md)
- [Gate catalog (`OPT-01`, `PERF-09`, `PERF-13`, `MODEL-05`, `TCB-01`, `MOD-01`, `BUILD-01`, `PLAT-01`, `REL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Integrated R4 engine cutover & full gate audit in `unpolar`:**
   - Bump the pinned `DecisionKit` / `unpolar-inference` release across Apple
     apps (`iOS/iPadOS`, `macOS` XPC), desktop Chrome & Firefox `unpolar-host`
     builds (`Windows 11 x64`, `Linux x86_64`, `macOS arm64`), and the Android
     companion app (`arm64` CPU, when admitted by `R3-05`).
   - Verify green `OPT-01`, `PERF-09`, `PERF-13`, `MODEL-05`, `TCB-01`,
     `FORM-01`, `FORM-02`, `MOD-01`, `BUILD-01`, `TOK-02`, `PLAT-01`, `078p`
     mobile real-load `< 115 MiB` pressure, `FREE-01`, `OSS-01`, and `REL-01`
     across all admitted floor devices, confirming zero R5 BYOM/ANE/imported-
     site code, zero training code, zero collection, and zero paid code entered
     R4.
2. **Adopted & rejected catalog publication (`unpolar-performance`):**
   - Publish frozen R4 baselines, cumulative trajectory charts (`B0-R1-065a ->
     R2 -> R3 -> R4`), and the full table of adopted and rejected techniques
     from `github.com/bajor/open-source-inference-engines` (with measured M1,
     M2, M3, and M5 deltas and links to measurement records) on
     `github.com/bajor/unpolar-performance` via `refresh-limits` +
     `bro-visual-review`.
3. **Owner-authorized R4 release & R5 unlock:**
   - Publish owner-authorized R4 builds across all shipped R1–R3 channels
     (Apple + Chrome Web Store / Mozilla AMO / signed Windows / native Linux
     `.deb`/`.rpm` / macOS DMG / Android companion app if admitted) and record
     owner sign-off closing R4 and unlocking R5
     implementation cards (`BMB-R5-01`, `BYOM-02`..`BYOM-07`, `077`, `ANE-01`,
     `FV-04`, `080`..`082a`, `SITE-R5-01`).

## Verification and acceptance

- All owned floor devices admitted by `R3-05` (`floor-mobile`, `floor-mac`,
  and admitted `floor-windows` / `floor-linux` / `floor-android` targets) have
  green archived R4 evidence with zero regressions on any `(configuration × language)` row.
- `unpolar-performance` passes `make build && make check` and
  `verify_performance_sync.py all`.
- Owner sign-off is recorded before any R5 implementation card starts.

## Stop conditions

Do not start before `R4-07b` is `Done`. Never publish builds
without explicit owner authorization or bypass `OPT-01` / `OPT-GUARD-01` /
`PERF-13` / `MODEL-05`.
