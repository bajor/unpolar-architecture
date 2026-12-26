---
type: ADR
status: Accepted
amends: "0076 (opens dedicated R3 cross-platform and multi-browser limits study and native builds beyond Apple+Safari, while shifting full dedicated CUDA CI/RunPod runs from R4 to R5 ENG-R5-01; if R3-01 selects CUDA for R3 desktop, that scope is added to R3-02 while ENG-R5-01 keeps RunPod CUDA or is withdrawn by ADR), 0081, 0084, 0086, 0087, 0088 (shifts every release after R2 by +1: former R3->R4 BYOM/ANE/imported sites, former R4->R5 open model tuning & CUDA, former R5->R6 opt-in local pair collection/attribution/generalization guard, former R6->R7 sketch optional one-time paid automation; opens new Release R3 for cross-platform & multi-browser limits research and native builds so release identifiers become {R1, R2, R3, R4, R5, R6, R7})"
---
# ADR-0089: Shift all releases after R2 by +1 (`R3..R6 -> R4..R7`) and open new Release R3 for cross-platform & multi-browser limits research and native builds

## Context

**[user requirement, 2026-12-26 UTC]** After reviewing the post-R2 roadmap, the
product owner decided to:

1. **Shift every release after R2 to `R(n+1)`:**
   - Former **R3** (BYOM, Core ML ANE, imported sites, `BYOM-01`..`BYOM-07`,
     `077`, `FV-04`, `ANE-01`, `080`..`082a`, `SITE-R4-01`, `BMB-R4-01`) moves
     to **R4**.
   - Former **R4** (full CUDA builds `ENG-R5-01`, open model tuning on public
     datasets in `unpolar-post-training` `066b`..`078d`, `L0`/`L1`/`L2`/`L5`,
     and public release publication `D-01`..`D-03`) moves to **R5**.
   - Former **R5** (opt-in local-only pair collection, user self-export,
     strictly local off-app AI pair-to-question labeling `ATTR-01`, and
     strictly local off-app personal fine-tuning with generalization & local
     teacher verification guard `MEAS-04`) moves to **R6** (`R6-01`..`R6-07`).
   - Former **R6 (sketch)** (optional one-time paid automation of the exact
     same public local personalized fine-tuning pipeline using self-hosted
     local teacher models, `PAID-01`, `EPH-01`) moves to **R7 (sketch)**
     (`R7-01`..`R7-05`).
2. **Create a new Release R3 strictly focused on researching platform/browser
   limits and building native versions for the most popular non-(Apple+Safari)
   OS × browser combinations:**
   - Target browsers: **Chrome**, **Edge**, **Firefox**, and **Safari** (Safari
     on iOS/iPadOS/macOS is already shipped in R1/R2).
   - Additional target operating systems: **Windows**, **Linux**, **Android**
     (strictly hardware-restricted so local inference runs reliably within the
     latency and memory budgets), plus non-Safari browsers (**Chrome**,
     **Edge**, **Firefox**) on **macOS**.
   - Scope discipline: **R3 focuses solely on limit discovery, measurement,
     hardware-floor locking, and building/shipping versions for the verified
     top combinations over the R2 modular Rust engine (`unpolar-inference`)** —
     zero BYOM, zero imported site documents, zero training, zero collection,
     zero paid features (`REL-01`).

Platform documentation facts and initial market-share prioritization driving
the R3 target matrix (full breakdown and source links live in
[section 37](../37-cross-platform-and-browser-limits.md)):

1. **Desktop OS × Browser combinations:**
   - **[assumption — indicative late-2026 StatCounter ranges to be pinned with
     exact snapshot dates in `R3-01` under `docs/measurements/`]:** desktop OS
     share worldwide is led by Windows (~76%), macOS (~15–16%), and Linux
     (~4–6%); desktop browsers are led by Chrome (~65–70% WW, ~58% EU/PL), Edge
     (~5–14% WW, ~15.4% EU, ~10.0% PL), Safari (~8–16% WW, ~8.2% EU), and
     Firefox (~2.5–6% WW, ~8.8% EU, ~9.8% PL)
     ([StatCounter Global Stats](https://gs.statcounter.com/), accessed
     2026-12-26).
   - Therefore, the highest-volume new desktop combinations are:
     1. **`Windows (11/10 x64) × Chrome`** (single largest desktop pair),
     2. **`Windows (11/10 x64) × Edge`** (shares the identical Chromium MV3
        extension codebase with Chrome),
     3. **`macOS (Apple Silicon) × Chrome` / `Edge` / `Firefox`** (reuses the
        R2 macOS Metal/CPU Rust engine + shared MV3/WebExtensions code,
        investigating macOS App Sandbox Native Messaging boundaries),
     4. **`Windows (11/10 x64) × Firefox`** (strong EU/PL privacy audience),
     5. **`Linux (x86_64) × Firefox`** and **`Linux (x86_64) × Chrome`**
        (investigating native distro packages vs Flatpak/Snap Native Messaging
        sandbox walls).
   - All three desktop browser families (**Chrome**, **Edge**, **Firefox**)
     support Manifest V3 WebExtensions + **Native Messaging**
     (`runtime.connectNative` over `stdin`/`stdout` to a local `unpolar-host`
     Rust companion binary), with a standardized **1 MiB host-to-extension
     message cap** (**[verified]** via
     [Chrome Native Messaging docs](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
     and [MDN Native Messaging docs](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging),
     accessed 2026-12-26; Chrome caps extension-to-host messages at 64 MiB).
     Since Chrome 105, an open `runtime.connectNative()` port keeps a Chromium
     MV3 service worker alive (**[verified]** via
     [Chrome Service Worker Lifecycle docs](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle),
     accessed 2026-12-26), so the real lifecycle failure modes are host
     crash/disconnect, 30 s idle worker teardown after port closure, and
     long-running request timeouts.
2. **Mobile Android OS × Browser and hardware floor:**
   - **[assumption — indicative late-2026 StatCounter mobile share to be pinned
     in `R3-01`]:** Android holds ~72% of mobile OS share (~45% of all
     devices), and Chrome for Android holds ~67–71% of mobile browsing — **but
     stock Google Chrome for Android smartphones does not support browser
     extensions** (**[verified]** via
     [Chrome Web Store / Android extension behavior](https://support.google.com/chrome_webstore/answer/2664769),
     accessed 2026-12-26). `Android × Chrome` is therefore **infeasible as a
     browser extension** and explicitly excluded from R3 builds.
   - The most popular extension-capable Android browsers are **`Firefox for
     Android`** (Gecko, full Mozilla Add-ons catalog — primary Android target)
     and **`Microsoft Edge for Android`** (Chromium curated mobile extensions —
     secondary Android target gated by curation and IPC verification in
     `R3-01`).
   - **Android IPC constraint:** Neither Firefox for Android nor Edge for
     Android supports desktop `runtime.connectNative` (**[verified]** via
     [MDN Native Messaging compatibility](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging#browser_compatibility),
     accessed 2026-12-26). `R3-01` must therefore empirically test and lock the
     Android local-inference transport (including pairing flow and local-app
     threat model): authenticated `127.0.0.1` loopback HTTP/WebSocket to an
     Android companion app running `unpolar-inference` (per-install secret
     bearer token defending against other local apps, plus Origin/CORS checks
     against web pages and Foreground Service lifecycle) vs in-extension
     WASM/WebGPU.
   - **Android hardware-floor constraint:** Google Play Console does not expose
     a single global "8 GB+ RAM" store dropdown (**[verified]** via
     [Google Play Device Catalog docs](https://support.google.com/googleplay/android-developer/answer/7353455),
     accessed 2026-12-26), and low-RAM / 32-bit Android devices cannot sustain
     local `pico-t` inference within the 5 s p95 budget without OOM kills
     **[assumption]**. Android therefore requires layered hardware gating:
     64-bit **`arm64-v8a` only** with **CPU ISA flags locked empirically by
     `R3-01`** (evaluating ARMv8.2-A `dotprod`/`fp16` and optional ARMv8.6
     `i8mm`), manifest `<uses-feature>` + Play Console Device Catalog
     exclusions, a **hard startup runtime gate** checking total RAM (`>= 8 GB`
     vs `>= 12 GB` locked empirically in `R3-01`) and CPU ISA (refusing
     unsupported devices cleanly with a plain-language notice), and mobile
     model tiering (`pico-t`, max 3 questions/domain like iOS).
3. **Owned floor hardware invariant ([ADR-0050](0050-runpod-training-and-device-tests.md), [ADR-0076](0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)):**
   A platform cannot ship as a blocking product target without an owned floor
   device in `device_pool`; `R3-01` selects and registers owned Windows, Linux,
   and Android floor hardware before R3 release sign-off.

## Decision

1. **Extend release identifiers to `{R1, R2, R3, R4, R5, R6, R7}` (`REL-01`)
   and shift all post-R2 releases by +1 [user requirement].**
   - **R1** (before DSS June 2027): inference only on Apple + Safari
     (unchanged).
   - **R2** (before DSS June 2027, unblocked from `BYOM-01` and `R3-01`): own
     modular Rust engine on Apple + Safari (unchanged; `REL-R2-01` now unlocks
     R3).
   - **R3 (NEW — after `REL-R2-01`, scheduled after DSS June 2027 or earlier if
     R2 finishes ahead of schedule):** **100% Free & Open Source (Apache-2.0)**
     — cross-platform & multi-browser limits research and native builds for the
     most popular viable non-(Apple+Safari) OS × browser combinations
     (`R3-01`..`R3-06`, [section 37](../37-cross-platform-and-browser-limits.md)).
     Zero BYOM, zero Core ML ANE, zero imported site documents, zero training,
     zero collection, zero paid/billing code, zero iCloud sync (`REL-01`).
   - **R4 (former R3, gated by `BYOM-01` + `R3-06`):** BYOM custom dense model
     import (`BYOM-01`..`BYOM-07`, `077`, `FV-04`), Core ML ANE (`ANE-01`),
     imported site documents (`080`–`082a`, `SITE-R4-01`), and Bombadil Safari
     recheck (`BMB-R4-01`).
   - **R5 (former R4, after R4 ships):** full dedicated `windows-cuda` /
     `linux-cuda` engine builds and RunPod CUDA matrix runs (`ENG-R5-01`; if
     `R3-01` elects to ship CUDA on R3 desktop, that CUDA backend work is added
     to `R3-02` while `ENG-R5-01` retains RunPod CUDA benchmarking or is
     withdrawn by ADR — `ENG-R5-01` itself never shifts across release order),
     plus the project's open model tuning on public datasets in
     `github.com/bajor/unpolar-post-training`
     (`066b`..`078d`, `L0`/`L1`/`L2`/`L5`) and public Hugging Face publication
     (`D-01`..`D-03`).
   - **R6 (former R5, after R5 ships, gated by `R6-01`):** opt-in (`OFF` by
     default) local-only user pair collection, user self-export, strictly local
     off-app AI pair-to-question labeling on pinned local `labeling_teacher`
     (`ATTR-01`), and strictly local off-app personal fine-tuning with
     generalization & local `verification_teacher` guard (`MEAS-04`, zero
     external LLM APIs and zero pipeline uploads; `R6-01`..`R6-07`).
   - **R7 (former R6, sketch, after R6 ships, gated by `R7-01`):** optional
     one-time paid (never subscription) automation of the exact same public R6
     export + personalized fine-tuning pipeline using self-hosted local teacher
     models inside a default-deny egress-restricted ephemeral worker (`PAID-01`,
     `EPH-01`, `R7-01`..`R7-05`).
   - **Permanent invariants unchanged:** all core and **R1–R6** capabilities
     stay permanently 100% free and open source (Apache-2.0) with zero
     billing/upload code and Apple App Privacy `Data Not Collected`; zero
     subscriptions, zero background developer telemetry/collection, zero
     CloudKit/iCloud sync, and zero in-app training in any release (`R1–R7`).
2. **Lock the R3 target combination matrix and strict scope [user requirement, design choice].**
   - R3 covers **limits research + native builds** for:
     - **Desktop (Native Messaging `connectNative` -> local Rust
       `unpolar-host`):** `Windows x64 × Chrome`, `Windows x64 × Edge`,
       `Windows x64 × Firefox`, `Linux x86_64 × Firefox`, `Linux x86_64 ×
       Chrome`, and `macOS Apple Silicon × Chrome / Edge / Firefox` (reusing
       one Chromium MV3 extension build for Chrome+Edge and one Firefox MV3
       WebExtension build for Firefox).
     - **Mobile Android (strictly hardware-restricted):** `Android arm64-v8a ×
       Firefox for Android` (primary) and `Android arm64-v8a × Microsoft Edge
       for Android` (secondary, gated by Edge Add-ons mobile curation & IPC
       viability in `R3-01`). `Android × Chrome` is explicitly documented as
       infeasible due to Chrome for Android lacking extension support.
   - **Desktop GPU strategy in R3:** `R3-01` empirically evaluates `ggml-cpu`
     (AVX2/AVX-512) and cross-vendor `ggml-vulkan` (covering NVIDIA, AMD, and
     Intel GPUs via one adapter crate without CUDA Toolkit redistribution) on
     Windows and Linux, locks the Windows/Linux user hardware floor and refusal
     mechanism, and decides whether dedicated CUDA stays in R5 (`ENG-R5-01`) or
     adds new CUDA build scope directly to `R3-02` (with `ENG-R5-01` keeping
     RunPod CUDA or being withdrawn by ADR).
   - **Android hardware-floor & backend strategy in R3:** `R3-01` measures
     `pico-t` (up to 3 questions/domain) across `ggml-cpu` (`arm64-v8a` NEON +
     candidate ISA flags `dotprod`/`fp16`/`i8mm`), `ggml-vulkan`, and
     `ggml-opencl` (Adreno) on an owned Android floor device, locks the minimum
     RAM floor (`>= 8 GB` or `>= 12 GB`), CPU ISA flags, transport & token
     pairing flow, and enforces layered gating (manifest + Play Console catalog
     + startup runtime check cleanly refusing unsupported hardware).
3. **Define R3 requirements, gate `PLAT-01`, and backlog cards `R3-01`..`R3-06`.**
   - Define `REQ-CROSS-PLATFORM-LIMITS`, `REQ-PLATFORM-FLOOR`, and
     `REQ-MULTI-BROWSER-EXTENSION` in
     [section 2](../02-product-business-architecture.md#stable-requirement-references).
   - Define blocking gate **`PLAT-01`** in
     [section 20](../20-enforcement.md#203-gate-catalog) covering MV3 manifest
     hygiene across Chrome/Edge/Firefox, Native Messaging framing (`<= 1 MiB`
     host->extension) & MV3 service-worker reconnection tests, Android
     loopback authentication & hardware-floor refusal tests, and R3
     `engine-build-config` / `engine-perf-matrix` validation.
   - Schedule six Deferred R3 cards in
     [docs/r2-delivery/README.md](../r2-delivery/README.md):
     - **`R3-01` (HARD R3 DESIGN & LIMITS GATE, `owner_gate: true`):**
       cross-platform & multi-browser limits study, owned floor hardware
       selection, Android IPC & RAM/ISA floor lock, and build matrix approval.
     - **`R3-02` (`unpolar-inference`):** Windows x64, Linux x64, and
       hardware-restricted Android `arm64-v8a` engine profiles, backend
       adapters, and `PERF-13` baselines.
     - **`R3-03` (`unpolar`):** shared Chromium (Chrome + Edge) & Firefox MV3
       WebExtension core + cross-platform Rust Native Messaging host
       (`unpolar-host`) + `PLAT-01` checks.
     - **`R3-04` (`unpolar`):** Windows, Linux, and macOS non-Safari desktop
       packaging, Native Messaging registration, and E2E verification.
     - **`R3-05` (`unpolar`):** hardware-restricted Android companion app
       (`arm64-v8a`, RAM/ISA gate, `pico-t`) + Firefox/Edge for Android
       extension integration and on-device qualification.
     - **`R3-06` (`unpolar`, `owner_gate: true`):** R3 multi-platform release
       sign-off, store submissions, `unpolar-performance` cross-platform limits
       publication, and R4 unlock.

## Consequences

- `R1` and `R2` scopes, tasks, gates, and June 2027 DSS talk milestone remain
  completely unchanged (`REL-R2-01` now unlocks R3 instead of BYOM).
- Every former R3–R6 release shifts cleanly by +1 (`R4`, `R5`, `R6`, `R7`),
  with release-suffixed card IDs renamed consistently (`BMB-R3-01 -> BMB-R4-01`,
  `SITE-R3-01 -> SITE-R4-01`, `ENG-R4-01 -> ENG-R5-01`, `R5-01..R5-07 ->
  R6-01..R6-07`, `R6-01..R6-05 -> R7-01..R7-05`) and `RELEASE_ORDER`,
  `linear_plan.py`, `verify_architecture.py`, `r2-delivery-contract.yaml`, and
  `unpolar-performance` updated to `{R1, R2, R3, R4, R5, R6, R7}`.
- Historical ADRs (`0001`–`0088`) keep their original historical text and
  filenames; `0076`, `0081`, `0084`, `0086`, `0087`, and `0088` receive
  `amended_by: "0089 ..."` annotations, and
  [section 25.4](../25-roadmap.md#254-releases-after-bootstrap) records how to
  read historical release numbers.
- No R3 implementation card (`R3-02`..`R3-06`) may start before `R3-01` is
  owner-approved with real limit measurements and owned floor hardware (or an
  owner-approved exclusion/deferral of unowned targets); design-only `BYOM-01`
  (`unpolar-architecture`, `depends_on: ["065a"]`) may be drafted/approved early,
  while **no R4 implementation card** (`BYOM-02`..`BYOM-07`, `077`, `ANE-01`,
  `FV-04`, `080`..`082a`, `BMB-R4-01`) starts before both `R3-06` and `BYOM-01`
  close.

Acceptance: R1 and R2 remain untouched; `{R1, R2, R3, R4, R5, R6, R7}` is
consistent across all living docs, specs, cards, validators, and Linear plans;
`verify_architecture.py all`, `next_ticket.py --check`, unit tests, and
`verify_performance_sync.py all` pass with zero errors.
