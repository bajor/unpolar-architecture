---
type: Specification
status: Proposed
---
# 37. Cross-Platform & Multi-Browser Limits and Native Builds (R3)

**[user requirement, 2026-12-26 UTC; [ADR-0089](adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
This chapter is the single home for **Release R3**, which focuses exclusively on
**(1) researching and empirically measuring the limits of non-(Apple+Safari)
platforms and browsers** and **(2) building, qualifying, and shipping native
unpolar versions for the most popular viable OS × browser combinations** over
the R2 modular Rust engine (`github.com/bajor/unpolar-inference`,
[ADR-0074](adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[ADR-0076](adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)).

R3 ships **after `REL-R2-01`** (scheduled after the June 2027 Data Science
Summit AI Edition talk, or earlier if R2 finishes ahead of schedule). It is
100% Free & Open Source (Apache-2.0) and introduces zero BYOM, zero imported
site documents, zero training, zero data collection, zero iCloud/cloud sync,
and zero paid features (`REL-01`). Every R3 implementation card (`R3-02`..`R3-06`)
is blocked behind the hard owner design & limits gate
[`R3-01`](r2-delivery/tasks/R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md).

## 37.1 Most popular OS × browser combinations (late-2026 evidence)

**[assumption — indicative late-2026 ranges to be pinned with exact monthly
snapshot exports in `R3-01` under `docs/measurements/`]** Market share
directions from [StatCounter Global Stats](https://gs.statcounter.com/)
(worldwide, Europe, and Poland — matching unpolar's EN+PL baseline; accessed
2026-12-26) and the [Steam Hardware & Software Survey](https://store.steampowered.com/hwsurvey/)
(accessed 2026-12-26) establish the initial priority order for R3:

- **Desktop OS share ([StatCounter Desktop OS WW](https://gs.statcounter.com/os-market-share/desktop/worldwide), late-2026 indicative ranges `[assumption]`):**
  Windows **~76%**, macOS **~15–16%**, Linux **~4–6%**, ChromeOS ~1.5–2%.
  Within Windows desktop ([Steam Hardware Survey](https://store.steampowered.com/hwsurvey/),
  late-2026 indicative ranges `[assumption]`), Windows 11 64-bit leads (~73% of
  Steam OS share), 16 GB RAM (~41%) and 32 GB RAM (~37%) dominate, and GPU
  vendors split roughly NVIDIA ~72–73%, AMD ~19%, Intel ~8%.
- **Desktop browser share ([StatCounter Desktop Browser](https://gs.statcounter.com/browser-market-share/desktop/worldwide), late-2026 indicative ranges `[assumption]`):**
  - Worldwide ([WW](https://gs.statcounter.com/browser-market-share/desktop/worldwide)):
    Chrome **~65–70%**, Safari **~8–16%**, Edge **~5–14%**, Firefox **~2.5–6%**.
  - Europe ([EU](https://gs.statcounter.com/browser-market-share/desktop/europe)):
    Chrome **~58.0%**, Edge **~15.4%**, Firefox **~8.8%**, Safari **~8.2%**.
  - Poland ([PL](https://gs.statcounter.com/browser-market-share/desktop/poland)):
    Chrome **~58.2%**, Opera ~16.5% (Chromium-based), Edge **~10.0%**, Firefox
    **~9.8%**, Safari ~2.6%.
- **Mobile OS & browser share ([StatCounter Mobile OS](https://gs.statcounter.com/os-market-share/mobile/worldwide) & [Mobile Browser](https://gs.statcounter.com/browser-market-share/mobile/worldwide), late-2026 indicative ranges `[assumption]`):**
  - Mobile OS WW: Android **~72%** (~45% of all devices), iOS **~28%**.
  - Mobile browser WW: Chrome **~71%** (Poland ~67–68%), Safari ~21–25%,
    Samsung Internet ~3.0–3.8%, Firefox ~0.6–0.8%, Edge < 1%.
  - **Hard technical exclusion:** stock **Google Chrome for Android smartphones
    does not support browser extensions** (**[verified]** via
    [Chrome Web Store Help](https://support.google.com/chrome_webstore/answer/2664769),
    accessed 2026-12-26; Chrome Web Store offers "Add to Desktop" only on
    smartphones). Extension-capable mainstream Android browsers are **Firefox
    for Android** (Gecko / [Mozilla AMO](https://addons.mozilla.org/android/))
    and **Microsoft Edge for Android** (Chromium curated mobile extensions).

| Priority | OS × Browser combination | Status / Release | Extension family | Local-inference bridge | Notes |
|---|---|---|---|---|---|
| Baseline | `iOS / iPadOS × Safari` | Shipped R1 / R2 | Safari Web Extension | Appex / `UnpolarEngine.xcframework` | Already covered (`floor-mobile`) |
| Baseline | `macOS × Safari` | Shipped R1 / R2 | Safari Web Extension | XPC helper + Metal Rust engine | Already covered (`floor-mac`) |
| Tier 1 (#1) | `Windows (11/10 x64) × Chrome` | **R3 target** | Chromium MV3 | Native Messaging (`connectNative`) -> `unpolar-host` | Largest desktop pair WW/EU/PL |
| Tier 1 (#2) | `Windows (11/10 x64) × Edge` | **R3 target** | Chromium MV3 (shared) | Native Messaging (`connectNative`) -> `unpolar-host` | Shares exact Chromium MV3 extension with Chrome |
| Tier 1 (#3) | `macOS (Apple Silicon) × Chrome / Edge / Firefox` | **R3 target** | Chromium MV3 + Firefox MV3 | Native Messaging -> `unpolar-host` (Metal) | Reuses R2 macOS Rust engine; `R3-01` checks App Sandbox limit |
| Tier 1 (#4) | `Windows (11/10 x64) × Firefox` | **R3 target** | Firefox MV3 | Native Messaging (`connectNative`) -> `unpolar-host` | Strong EU/PL privacy audience |
| Tier 2 (#5) | `Linux (x86_64) × Firefox` | **R3 target** | Firefox MV3 (shared) | Native Messaging (`connectNative`) -> `unpolar-host` | Default browser on major Linux distros |
| Tier 2 (#6) | `Linux (x86_64) × Chrome` | **R3 target** | Chromium MV3 (shared) | Native Messaging (`connectNative`) -> `unpolar-host` | Native packages; Flatpak/Snap sandbox walls documented in `R3-01` |
| Mobile (#7) | `Android (arm64-v8a, HW-gated) × Firefox for Android` | **R3 target** | Firefox Android WebExtension | Locked in `R3-01` (auth loopback `127.0.0.1` vs WASM/WebGPU) | Primary Android extension browser; strict HW floor |
| Mobile (#8) | `Android (arm64-v8a, HW-gated) × Edge for Android` | **R3 conditional** | Chromium MV3 mobile | Same as Android Firefox; gated by Edge Add-ons curation in `R3-01` | Ships in R3 only if `R3-01` confirms curation & IPC |
| Excluded | `Android × Google Chrome` | **Excluded (infeasible)** | None on smartphones | N/A | Stock Chrome for Android supports zero extensions |

Architectural leverage: **two shared WebExtension builds** (one Chromium MV3
bundle covering Chrome + Edge, and one Firefox MV3 bundle covering desktop
Firefox + Firefox for Android) plus **one shared Rust inference core**
(`unpolar-inference`) cover all eight R3 targets without duplicating domain
filtering logic or site plugins (`github.com/bajor/unpolar-sites`).

```text
Legend: --> IPC / runtime boundary; [ ] shared artifact across platforms.

  [Chromium MV3 ext] (Chrome, Edge)      [Firefox MV3 ext] (Desktop + Android)
          |                                       |
          +------- Desktop: connectNative --------+-----> [unpolar-host] (Rust)
          |        (stdin/stdout, <= 1 MiB)                  |
          |                                                  v
          |                                       [unpolar-inference]
          |                                       Windows / Linux / macOS
          |                                       (ggml-cpu / vulkan / metal)
          |
          +------- Android (no connectNative): locked in R3-01 --------+
                                                                       v
                                                     [Android Companion APK]
                                                     HW floor: arm64-v8a +
                                                     ARMv8.2 + RAM -> pico-t
```

## 37.2 Platform and browser limits researched in `R3-01`

Every R3 platform and browser target must pass an explicit, evidence-backed
limits investigation in `R3-01` before implementation (`R3-02`..`R3-05`) begins:

1. **Browser extension & Native Messaging limits (`Chrome`, `Edge`, `Firefox`):**
   - **Message size caps ([verified]** via
     [Chrome Native Messaging docs](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
     and [MDN Native Messaging docs](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging),
     accessed 2026-12-26**):** Chrome, Edge, and Firefox enforce a strict
     **1 MiB** maximum message size from native host to extension (Chrome caps
     extension-to-host messages at **64 MiB**; Firefox allows larger
     extension-to-host payloads bounded by memory). Single post decision
     payloads are a few KiB, but batch/diagnostics framing must enforce
     `<= 1 MiB` host-to-extension chunking (`PLAT-01`).
   - **MV3 Service Worker lifecycle ([verified]** via
     [Chrome Service Worker Lifecycle docs](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle),
     accessed 2026-12-26**):** Since Chrome 105, an open
     `runtime.connectNative()` port keeps a Chromium MV3 service worker alive;
     idle termination (~30 s) occurs after the port closes, and individual
     events/requests remain subject to timeout ceilings. `R3-01` verifies
     host-crash/disconnect recovery, port-close -> 30 s idle worker teardown ->
     clean reconnection, in-flight request cancellation, and
     `REQ-REVEAL-PRECEDENCE` across host/worker restarts.
   - **Host permissions & store policies:** Chrome Web Store, Microsoft Edge
     Add-ons (desktop + curated mobile), and Mozilla AMO (including AMO's
     source-code review requirement for bundled TypeScript) review requirements
     for `nativeMessaging` and site host permissions (`x.com`, `instagram.com`;
     no `<all_urls>` or `optional_host_permissions` in R3, keeping imported
     sites in R4).
2. **Desktop OS limits (`Windows`, `Linux`, `macOS non-Safari`):**
   - **Windows 11/10 x64:** Native Messaging registration via per-user registry
     keys (`HKCU\Software\Google\Chrome\NativeMessagingHosts`,
     `Microsoft\Edge`, `Mozilla`), Authenticode signing / SmartScreen
     friction, `ggml-cpu` (AVX2/AVX-512) vs cross-vendor `ggml-vulkan`
     (NVIDIA/AMD/Intel) latency & VRAM/RAM footprints, idle daemon memory,
     Windows Defender cold-load scan latency, and an explicit user hardware
     floor (minimum RAM, CPU ISA e.g. AVX2 vs baseline x86_64, GPU/CPU fallback,
     and installer/startup refusal behavior locked in `R3-01`). If `R3-01`
     elects to ship CUDA on R3 desktop, that CUDA backend scope is added
     directly to `R3-02` while `ENG-R5-01` retains RunPod CUDA benchmarking or
     is withdrawn by ADR (never shifting `ENG-R5-01` across release order).
   - **Linux x86_64:** Per-user Native Messaging manifest directories
     (`~/.config/google-chrome/NativeMessagingHosts/`,
     `~/.config/microsoft-edge/`, `~/.mozilla/native-messaging-hosts/`),
     **Flatpak and Snap sandbox limits** (sandboxed browsers block arbitrary
     host binaries by default — `R3-01` documents native distro `.deb`/`.rpm`
     /AppImage support vs Flatpak/Snap status), `ggml-cpu` (AVX2) vs
     `ggml-vulkan` latency/memory across Mesa/NVIDIA drivers, and an explicit
     Linux user hardware floor & refusal mechanism locked in `R3-01`.
   - **macOS Apple Silicon (Chrome, Edge, Firefox):** macOS App Sandbox wall —
     an App Store sandboxed macOS app cannot register or be spawned as an
     arbitrary Chrome/Edge/Firefox Native Messaging host. `R3-01` locks the
     non-sandboxed Developer ID signed `unpolar-host` helper / DMG installer
     path reusing the R2 Metal Rust engine without compromising App Store
     compliance for the Safari app. Because DMG distribution has no App Store
     device-restriction manifest (`REQ-DEVICE-FLOOR`), `unpolar-host` is built
     strictly as a single-slice `arm64` (Apple silicon, macOS 26.0+) binary so
     the build itself enforces the Apple silicon floor.
3. **Android browser, IPC, and hardware-floor limits:**
   - **No `runtime.connectNative` on Android ([verified]** via
     [MDN Native Messaging compatibility](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging#browser_compatibility),
     accessed 2026-12-26**):** `R3-01` benchmarks and compares:
     - *Option A (Companion APK + authenticated `127.0.0.1` loopback):* native
       Rust `unpolar-inference` library inside an Android companion APK running
       a local loopback endpoint bound strictly to `127.0.0.1` with a
       per-install high-entropy bearer token (defending against unauthorized
       **local Android apps**, since any local app can spoof an `Origin`
       header), strict `Origin`/CORS refusal of arbitrary web pages, Foreground
       Service lifecycle, Doze/mixed-content verification, and an explicit
       `R3-01`-locked **token pairing flow** (evaluating one-time user-entered
       pairing code / QR / custom scheme vs clipboard leakage risks); vs
     - *Option B (In-extension WASM/WebGPU):* zero companion APK, bounded by
       mobile browser tab/worker memory and kernel speed.
   - **Mandatory Android hardware floor (`REQ-PLATFORM-FLOOR`) [user requirement]:**
     Android models must be hardware-restricted so local inference stays within
     the 5 s p95 / 1,200-char EN+PL budget without OOM kills or thermal
     runaway:
     - **Architecture & ISA:** 64-bit **`arm64-v8a` only** (zero 32-bit
       `armeabi-v7a`) with CPU ISA flags locked empirically in `R3-01`
       (evaluating ARMv8.2-A `dotprod`/`fp16` and optional ARMv8.6 `i8mm`).
     - **RAM floor:** empirical cutoff (`>= 8 GB` vs `>= 12 GB` RAM
       **[assumption]** to be locked from physical `floor-android` measurements
       in `R3-01`), enforced via **three layers**: (1) `AndroidManifest.xml`
       `arm64-v8a` + `<uses-feature>` declarations, (2) Google Play Console
       Device Catalog exclusions, and (3) a **hard startup runtime gate**
       querying `ActivityManager.MemoryInfo` + `/proc/cpuinfo` ISA flags that
       cleanly refuses unsupported devices with a clear EN/PL notice instead of
       crashing. (Unlike Apple's store-only `REQ-DEVICE-FLOOR` in `ADR-0026`,
       Play Console lacks a universal global RAM dropdown **[verified]** via
       [Google Play Device Catalog docs](https://support.google.com/googleplay/android-developer/answer/7353455),
       accessed 2026-12-26.)
     - **Mobile model & question cap:** runs `pico-t` (up to 3 questions per
       domain, matching iOS) unless `R3-01` measures headroom for more; `R3-01`
       benchmarks `ggml-cpu` (NEON + candidate ISA flags) vs `ggml-vulkan` vs
       `ggml-opencl` (Adreno, where Vulkan compute driver quirks have been
       reported in upstream `llama.cpp` **[assumption]** to be measured
       directly on `floor-android`).
4. **Owned floor device pool rule ([ADR-0050](adr/0050-runpod-training-and-device-tests.md), [ADR-0076](adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)):**
   `R3-01` names and registers owned floor hardware in `device_pool`
   (`floor-windows`, `floor-linux`, `floor-android`) for every platform
   admitted into R3 closure before any R3 platform enters blocking `PERF-13`
   release qualification. Any target without owned floor hardware (or failing
   feasibility in `R3-01`) receives an explicit owner-approved exclusion or
   deferral in `R3-01` and remains `build-only` ("not measured"), so missing
   hardware for one target never deadlocks `R3-06` or R4.

## 37.3 Invariants preserved across every R3 platform and browser

Every R3 build must preserve all core R1/R2 product and privacy invariants:

- **Local inference only (`REQ-LOCAL-INFERENCE`):** zero remote inference or
  cloud API calls; fail-open when the local host is absent or slow.
- **5 s p95 per-post deadline (`REQ-EFFICIENCY`, [ADR-0057](adr/0057-five-seconds-per-post.md)):**
  measured on EN and PL worst-case `1,200`-char posts on each platform's owned
  floor device with the same visible-first + 3-below priority window and cache.
- **Reveal precedence & per-site switches (`REQ-REVEAL-PRECEDENCE`, `REQ-SITE-CHOICE`):**
  stale replies never re-dim revealed posts; bundled `x` and `instagram`
  plugins from `github.com/bajor/unpolar-sites` behave identically across
  Safari, Chrome, Edge, and Firefox.
- **Zero collection, zero sync, zero paid code (`REQ-NO-COLLECTION`, `REQ-CONFIG-SYNC`, `REQ-FREE`, `REQ-OPEN-SOURCE`):**
  no telemetry, no accounts, no cloud sync of filters, no BYOM/imported sites
  (R4), no training (R5+), and 100% Apache-2.0 source code.
