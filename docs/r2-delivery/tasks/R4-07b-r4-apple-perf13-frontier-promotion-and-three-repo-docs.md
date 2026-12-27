---
type: Issue
id: "R4-07b"
trail: R4-CORE
release: R4
repository: github.com/bajor/unpolar-inference
depends_on: ["R4-02", "R4-03", "R4-04", "R4-05", "R4-06", "R4-07"]
owner_gate: true
status: Deferred
---
# R4-07b. Authoritative multi-OS physical `PERF-13` promotion (`Apple`, `Linux`, `Windows`, `Android`: `opt/linux-frontier -> main`), bisect guard, and 3-repo documentation closure

**[user requirement, 2026-12-27 UTC; Deferred to R4; [ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)]**
Authoritative multi-OS promotion gate moving Linux-server-screened optimization
wins from `opt/linux-frontier` (plus `R4-06` Metal branches) onto
`unpolar-inference` `main` strictly after full local physical verification
across **all four shipped R1–R3 OS families** admitted by `R3-05` — **Apple**
(`floor-mobile` = `iPad Air M3`, `floor-mac` = `Mac16,12`), **Linux**
(`floor-linux` no-dGPU laptop, distinct from the RTX 2060 screening server),
**Windows 11 x64** (`floor-windows` no-dGPU laptop), and **Android arm64**
(`floor-android` `arm64` CPU `16 KiB` pages, when admitted by `R3-05`,
[ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md))
([ADR-0092](../../adr/0092-local-only-device-testing-and-withdraw-self-hosted-runners.md)) —
with automated `git bisect` isolation for any platform-specific regression and
mandatory 3-repo documentation parity across `unpolar-inference`,
`unpolar-architecture`, and `unpolar-performance`.

## Read first

- [ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md),
  [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md),
  and [ADR-0092](../../adr/0092-local-only-device-testing-and-withdraw-self-hosted-runners.md)
- [Section 38: R4 Engine Optimization Program](../../38-r4-engine-optimization.md)
- [`opt-trial-guard.example.yaml`](../../specs/opt-trial-guard.example.yaml)
- [Task R4-02](R4-02-r4-cpu-quantized-gemm-panel-dequant-and-isa-dispatch.md)
  through [Task R4-07](R4-07-r4-windows-linux-vulkan-pipeline-cache-and-coopmat.md)
- Gate catalog (`OPT-01`, `OPT-GUARD-01`, `PERF-13`, `TCB-01`, `MODEL-05`,
  `MOD-01`, `BUILD-01`, `FORM-01`, `FORM-02`, `ARCH-SYNC-01`)

## Deliver

1. **Authoritative multi-OS physical `PERF-13` qualification of
   `opt/linux-frontier` (`Apple`, `Linux`, `Windows`, `Android`):**
   - Execute full `cargo xtask perf-matrix run` + `compare --enforce-tcb01`,
     `MODEL-05` against frozen references (`<= 0.01` calibrated prob / `<= 1e-2`
     centered option-logit diff), `TCB-01`, `MOD-01`, `BUILD-01`, `FORM-01`,
     and `FORM-02` locally across every `R3-05`-admitted floor OS family:
     - **Apple (`floor-mobile` + `floor-mac`, `tools/device-lock`):**
       `ios-decision` ARM64 CPU + `078p` real-load Safari tab-pressure check
       (`< 115 MiB` peak `phys_footprint`, `0` Jetsam kills), `macos-decision`
       Metal (`MTL0` proof + `wired_memory_delta_mib`), and `macos-cpu-ref`.
     - **Linux (`floor-linux` no-dGPU laptop):** `linux-decision` CPU and
       admitted iGPU Vulkan (`EN` + `PL`, verifying winners from the Ryzen
       2600X / RTX 2060 dev box also hold on real no-dGPU Linux floor hardware).
     - **Windows 11 x64 (`floor-windows` no-dGPU laptop):** `windows-decision`
       CPU and admitted iGPU Vulkan (`EN` + `PL`, latency `<= 5 s` p95, RSS,
       cold/warm load, `MODEL-05`).
     - **Android arm64 (`floor-android`, when admitted by `R3-05`):**
       `android-decision` `arm64` CPU (`16 KiB` page alignment, `EN` + `PL`,
       RSS/LMK headroom, thermal/latency `<= 5 s` p95, `MODEL-05`).
2. **Automated `git bisect` isolation of cross-platform regressions (on owner
   promotion branch `promote/r4-<YYYY-MM-DD>` outside `opt/*`):**
   - Create an owner promotion branch `promote/r4-<YYYY-MM-DD>` from
     `opt/linux-frontier` (integrating `R4-06` `opt/metal-*` commits). Using a
     branch outside `opt/*` ensures any owner-approved `engine-build-config.yaml`
     profile-scoping edit goes through standard `POL-01` maintainer approval
     rather than triggering `opt/*` anti-tamper.
   - If any accumulated commit on `opt/linux-frontier` won on the Ryzen 5
     2600X / RTX 2060 server but regressed **any** target OS row (`Apple`
     ARM64/Metal/`TCB-01`/iOS-only `078p`, `floor-linux` no-dGPU,
     `floor-windows` Windows 11, or `floor-android` `arm64` CPU) or either
     language (`pl` vs `en`), bisect `main..opt/linux-frontier` automatically to
     pinpoint the exact trial commit(s) and resolve each either by:
     (a) cleanly scoping the optimization behind a declarative profile flag in
     `engine-build-config.yaml` (`BUILD-01` + `POL-01` on
     `promote/r4-<YYYY-MM-DD>`, re-verified green on all active rows across all
     admitted OSes), or
     (b) dropping the commit from the promoted series while retaining its
     dated rejection record naming the regressed OS/configuration.
3. **Owner-approved merge to `unpolar-inference` `main` & `REL-02` tag:**
   - Merge only the fully verified optimization series onto `unpolar-inference`
     `main` (`gh pr merge --rebase`), confirming green GitHub-hosted CI
     (`ci-gate` including `verify-opt-trial-guard`) and clean `REL-02` release
     tagging.
4. **Mandatory 3-repo documentation completeness audit:**
   - Verify every merged optimization (and every rejected trial from
     `R4-02`..`R4-07`) is fully documented across all three repositories:
     1. **`github.com/bajor/unpolar-inference`:** dated measurement record
        under `docs/measurements/`, `HIST-01` history entries, regenerated
        `HIST-02` SVG charts, and `verify-engine-arch-sync` (`ARCH-SYNC-01`)
        for any topology/kernel change.
     2. **`github.com/bajor/unpolar-architecture`:** updated adopted/rejected
        catalog table in [section 38](../../38-r4-engine-optimization.md) with
        verified `open-source-inference-engines` SHAs, measured M1/M2/M3/M5
        deltas, and any updated limits/ADRs (`verify_architecture.py all`
        green).
     3. **`github.com/bajor/unpolar-performance`:** refreshed limits,
        `silnik-r2.html`, `raporty.html`, and `postep.html` trajectory via
        `refresh-limits` + `sync-engine-architecture` + `bro-visual-review`
        (`make build && make check`, pushed to `main`, strict
        `verify_performance_sync.py all` green).

## Verification and acceptance

- Every promoted commit on `unpolar-inference` `main` passes `OPT-01`,
  `OPT-GUARD-01`, `PERF-13` (all active `(configuration × language)` rows on
  owned Apple + R3 floor devices), `TCB-01`, `078p` (`< 115 MiB`), `MODEL-05`,
  `MOD-01`, `BUILD-01`, `FORM-01`, and `FORM-02`.
- 100% of merged and rejected R4 trials have complete cross-linked
  documentation in `unpolar-inference`, `unpolar-architecture`, and
  `unpolar-performance`.

## Stop conditions

Do not start before `R4-02` through `R4-07` are `Done` (or an owner-approved
periodic promotion checkpoint is explicitly authorized mid-R4). Never merge
`opt/linux-frontier` into `main` without physical `PERF-13` evidence across all
`R3-05`-admitted OS families (`Apple` + `078p`, `floor-linux`, `floor-windows`,
and `floor-android` when admitted).
