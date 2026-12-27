---
type: Specification
status: Proposed
---
# 37. Cross-Platform Desktop Chrome Limits and Native Builds (R3)

**[user requirement, 2026-12-26 UTC; [ADR-0089](adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
This chapter is the single home for **Release R3**, which focuses exclusively on
**(1) researching and empirically measuring the limits of desktop Google Chrome
on `Windows`, `macOS`, and `Linux`** and **(2) building, qualifying, and
shipping native desktop Chrome versions** over the R2 modular Rust engine
(`github.com/bajor/unpolar-inference`,
[ADR-0074](adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
[ADR-0076](adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)).

**Locked platform scope [user requirement, 2026-12-26 UTC]:** besides R1/R2's
**`iOS / iPadOS × Safari`** and **`macOS × Safari`**, unpolar supports
**strictly `Google Chrome` on `macOS`, `Windows`, and `Linux` — and nothing
else**. **Android** (where Chrome accounts for nearly all users and does not
support extensions), **Edge**, **Firefox**, and all other browsers/OSes are
explicitly excluded.

R3 ships **after `REL-R2-01`** (scheduled after the June 2027 Data Science
Summit AI Edition talk, or earlier if R2 finishes ahead of schedule). It is
100% Free & Open Source (Apache-2.0) and introduces zero BYOM, zero imported
site documents, zero training, zero data collection, zero iCloud/cloud sync,
and zero paid features (`REL-01`). Every R3 implementation card (`R3-02`..`R3-05`)
is blocked behind the hard owner design & limits gate
[`R3-01`](r2-delivery/tasks/R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md).

## 37.1 Supported OS × browser matrix and explicit exclusions

**[assumption — indicative late-2026 ranges to be pinned with exact monthly
snapshot exports in `R3-01` under `docs/measurements/`]** Market share
directions from [StatCounter Global Stats](https://gs.statcounter.com/)
(worldwide, Europe, and Poland; accessed 2026-12-26) and the
[Steam Hardware & Software Survey](https://store.steampowered.com/hwsurvey/)
(accessed 2026-12-26) confirm why desktop Chrome on Windows, macOS, and Linux
captures the dominant cross-platform audience while keeping scope minimal:

- **Desktop OS share ([StatCounter Desktop OS WW](https://gs.statcounter.com/os-market-share/desktop/worldwide), late-2026 indicative ranges `[assumption]`):**
  Windows **~76%**, macOS **~15–16%**, Linux **~4–6%**. Within Windows desktop
  ([Steam Hardware Survey](https://store.steampowered.com/hwsurvey/),
  late-2026 indicative ranges `[assumption]`), Windows 11 64-bit leads (~73% of
  Steam OS share), 16 GB RAM (~41%) and 32 GB RAM (~37%) dominate, and GPU
  vendors split roughly NVIDIA ~72–73%, AMD ~19%, Intel ~8%.
- **Desktop browser share ([StatCounter Desktop Browser](https://gs.statcounter.com/browser-market-share/desktop/worldwide), late-2026 indicative ranges `[assumption]`):**
  Google Chrome leads globally (**~65–70% WW**, **~58.0% EU**, **~58.2% PL**).
- **Why Android is completely excluded [user requirement, 2026-12-26 UTC]:**
  on Android mobile (~72% mobile OS share `[assumption]`), Google Chrome holds
  the overwhelming majority of browsing (**~67–71%** overall mobile share
  `[assumption]`), and **stock Google Chrome for Android smartphones does not
  support browser extensions** (**[verified]** via
  [Chrome Web Store Help](https://support.google.com/chrome_webstore/answer/2664769),
  accessed 2026-12-26; Chrome Web Store offers "Add to Desktop" only on
  smartphones). Android is therefore crossed out completely rather than
  building a companion APK / loopback workaround for niche Android browsers.
- **Why Edge and Firefox are excluded [user requirement, 2026-12-26 UTC]:**
  limiting non-Safari support strictly to desktop Chrome avoids maintaining
  separate Gecko/Mozilla AMO and Edge Add-ons store submissions, manifest
  dialects, and E2E test matrices.

| Priority | OS × Browser combination | Status / Release | Extension | Local-inference bridge |
|---|---|---|---|---|
| Baseline | `iOS / iPadOS × Safari` | Shipped R1 / R2 | Safari Web Extension | Appex / `UnpolarEngine.xcframework` (`floor-mobile`) |
| Baseline | `macOS (Apple Silicon) × Safari` | Shipped R1 / R2 | Safari Web Extension | XPC helper + Metal Rust engine (`floor-mac`) |
| R3 (#1) | `Windows 11 x64 × Chrome` | **R3 target** | Chrome MV3 (Chrome Web Store) | Native Messaging (`connectNative`) -> Authenticode-signed installer + `unpolar-host` (`backend-ggml-cpu` / `backend-ggml-vulkan`) |
| R3 (#2) | `macOS (Apple Silicon) × Chrome` | **R3 target** | Chrome MV3 (shared) | Native Messaging (`connectNative`) -> Developer ID `arm64`-only DMG `unpolar-host` (R2 Metal) |
| R3 (#3) | `Linux (x86_64) × Chrome` (native `.deb`/`.rpm` only) | **R3 target** | Chrome MV3 (shared) | Native Messaging (`connectNative`) -> native `.deb`/`.rpm` `unpolar-host` (`backend-ggml-cpu` / `backend-ggml-vulkan`); Flatpak/Snap Chrome excluded |
| Excluded | `Android` (all browsers), `Windows 10` (EOL), `Edge`, `Firefox`, Flatpak/Snap Linux Chrome | **Excluded** | None | Android: Chrome holds ~all users & lacks extensions; Windows 10: EOL / no floor hardware; Edge/Firefox & Flatpak/Snap Chrome: out of scope per owner decision |

Architectural leverage: **one Chrome MV3 extension bundle** (Chrome Web Store)
reusing the pure TypeScript filtering core and bundled `@unpolar/sites` plugins
(`x`, `instagram`), **one cross-platform Rust Native Messaging host binary**
(`unpolar-host`), and **one shared Rust inference core** (`unpolar-inference`)
cover all three R3 desktop operating systems.

```text
Legend: --> IPC / runtime boundary; [ ] shared artifact across platforms.

              [Chrome MV3 extension] (Chrome Web Store)
               reuses @unpolar/sites (x, instagram)
                               |
                chrome.runtime.connectNative()
                 (stdin/stdout, <= 1 MB host->ext)
                               v
                     [unpolar-host] (Rust)
                               |
                               v
                      [unpolar-inference]
         +---------------------+---------------------+
         v                     v                     v
   Windows x64          macOS Apple Silicon     Linux x86_64
  (ggml-cpu / vulkan)     (R2 Metal, arm64)    (ggml-cpu / vulkan)
```

## 37.2 Platform and Chrome limits researched in `R3-01`

Every R3 target must pass an explicit, evidence-backed limits investigation in
`R3-01` before implementation (`R3-02`..`R3-05`) begins:

1. **Chrome MV3 & Native Messaging limits:**
   - **Message size caps ([verified]** via
     [Chrome Native Messaging docs](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging),
     accessed 2026-12-26**):** Chrome documents a **1 MB** maximum message
     size from native host to extension and **64 MB** from extension to native
     host. To stay strictly under both decimal `1 MB` and binary `1 MiB`
     interpretations, `unpolar-host` enforces a conservative **`<= 1,000,000`
     bytes** host-to-extension framing cap (`PLAT-01`, `R3-03`), and the
     Native Messaging host manifest pins `allowed_origins` strictly to the
     single Chrome Web Store extension ID (`R3-03`).
   - **MV3 Service Worker lifecycle ([verified]** via
     [Chrome Service Worker Lifecycle docs](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle),
     accessed 2026-12-26**):** Since Chrome 105, an open
     `chrome.runtime.connectNative()` port keeps the MV3 service worker alive;
     idle termination (~30 s) occurs after the port closes, and individual
     events/requests remain subject to timeout ceilings. `R3-01` verifies
     host-crash/disconnect recovery, port-close -> 30 s idle worker teardown ->
     clean reconnection, in-flight request cancellation, and
     `REQ-REVEAL-PRECEDENCE` across host/worker restarts.
   - **Chrome Web Store policies:** review requirements for `nativeMessaging`
     and exact site host permissions (`x.com`, `instagram.com`; zero
     `<all_urls>` or `optional_host_permissions` in R3, keeping imported sites
     in R5).
2. **Desktop OS limits (`Windows`, `Linux`, `macOS Chrome`):**
   - **Windows 11 x64:** Supported Windows target is **Windows 11 x64**
     (Windows 10 reached EOL in October 2025 and has no owned floor device in
     `device_pool`, so it is excluded from R3 qualification). Native Messaging
     registration uses the per-user registry key
     (`HKCU\Software\Google\Chrome\NativeMessagingHosts`) written by the
     Windows installer and removed cleanly on uninstall. **Mandatory
     Authenticode digital code signing** applies to both the installer and
     `unpolar-host.exe` (`signtool verify /pa`, owned by `R3-04`): unsigned
     binaries trigger SmartScreen warnings immediately, while **[assumption]**
     Authenticode signing is necessary but not sufficient by itself because
     SmartScreen also scores file/publisher reputation (even EV certificates
     no longer guarantee instant reputation); `R3-01` locks the signing
     pipeline/certificate choice and `R3-04`/`R3-05` verify actual SmartScreen
     behavior on `floor-windows`. Backend selection is strictly between
     `backend-ggml-cpu` (AVX2/AVX-512) and cross-vendor `backend-ggml-vulkan`
     (NVIDIA/AMD/Intel iGPU/dGPU), measuring idle daemon memory, Windows
     Defender cold-load scan latency, and locking an explicit user hardware
     floor (minimum RAM, CPU ISA, iGPU/CPU fallback, and clean startup refusal
     in `R3-01`). Dedicated CUDA remains in R6 (`ENG-R6-01`).
   - **Linux x86_64:** Same backend choice (`backend-ggml-cpu` or
     `backend-ggml-vulkan`) and native system packages **`.deb` and `.rpm`
     only** at launch. Because `.deb` and `.rpm` packages install system-wide
     as root, they install the Chrome Native Messaging host manifest in
     Chrome's **system-wide directory `/etc/opt/chrome/native-messaging-hosts/`**
     (**[verified]** via
     [Chrome Native Messaging docs](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging),
     accessed 2026-12-26; `~/.config/google-chrome/NativeMessagingHosts/` is
     for per-user developer/manual installs only, never written by root
     packages). **Flatpak (and Snap) Google Chrome is explicitly excluded at
     launch [user requirement, 2026-12-26 UTC]:** sandboxed Flatpak Chrome may
     fail to connect to the native `unpolar-host` engine binary over Native
     Messaging, so R3 supports only standard native `.deb`/`.rpm` Chrome
     packages and documents the Flatpak/Snap exclusion clearly in user-facing
     setup docs and diagnostics. `R3-01` confirms the manifest path on
     `floor-linux` and locks the Linux user hardware floor and clean refusal
     mechanism.
   - **macOS Apple Silicon (`Chrome`):** macOS App Sandbox wall — an App Store
     sandboxed macOS app cannot register or be spawned as an arbitrary Chrome
     Native Messaging host. `R3-01` locks the non-sandboxed Developer ID signed
     `unpolar-host` helper / DMG installer path reusing the R2 Metal Rust
     engine (`~/Library/Application Support/Google/Chrome/NativeMessagingHosts`)
     without compromising App Store compliance for the Safari app. Because DMG
     distribution has no App Store device-restriction manifest
     (`REQ-DEVICE-FLOOR`), `unpolar-host` is built strictly as a single-slice
     `arm64` (Apple silicon, macOS 26.0+) binary so the build itself enforces
     the Apple silicon floor.
3. **Worst-case no-dGPU laptop measurement & R3 optimization loop [user requirement, 2026-12-26 UTC]:**
   - **Unmeasured baseline (`[assumption]`):** the `<= 5 s` per-post (p95)
     target (`ADR-0057`) has **not yet been measured on Windows or Linux**.
     The realistic worst case for a large share of users is an **ordinary
     laptop without a strong / dedicated GPU** (CPU-only or weak integrated
     GPU).
   - **Mandatory floor-laptop profiling:** `floor-windows` and `floor-linux`
     in `device_pool` MUST include a representative **laptop without a
     dedicated GPU (no-dGPU floor laptop)** — not only a high-end GPU desktop
     — measured across both `ggml-cpu` and `ggml-vulkan` (iGPU where
     available) on EN and PL worst-case `1,200`-char posts.
   - **End-to-end breakdown & optimization inside R3:** `R3-01`..`R3-04`
     measure and attribute latency across three explicit stages —
     (a) **Chrome MV3 extension overhead** (DOM extraction, content-script
     scheduling, service-worker wake/routing, JSON serialization),
     (b) **Native Messaging IPC & host lifecycle** (`stdin`/`stdout` framing,
     `unpolar-host` cold-start/Defender scan, persistent warm host reuse), and
     (c) **engine prefill + per-question inference** (`ggml-cpu` vs
     `ggml-vulkan`). Whenever no-dGPU floor measurements exceed `5 s` p95 (or
     extension/IPC overhead eats a material share of the budget), R3 runs a
     measurement-driven **optimization pass** across both the Windows/Linux
     engine profiles (`R3-02`: backend selection, threading, `n_ubatch`, and
     if needed `R3-01`-approved quantization/model or no-dGPU question-cap
     tuning without violating `MODEL-05`) and the Chrome MV3 extension +
     `unpolar-host` (`R3-03`: warm persistent host pooling, minimal JSON/IPC
     framing, visible-first + 3-below batching, cache hits, zero main-thread
     jank). If a hardware tier still cannot hit `<= 5 s` p95 after
     optimization, `R3-01`/`R3-05` raises the enforced `REQ-PLATFORM-FLOOR`
     or records an explicit owner-signed exception — never masking unmeasured
     or failing latency.
4. **Owned floor device pool rule ([ADR-0050](adr/0050-runpod-training-and-device-tests.md), [ADR-0076](adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)):**
   `R3-01` names and registers owned floor hardware in `device_pool`
   (`floor-windows`, `floor-linux`, prioritizing no-dGPU laptops alongside
   existing `floor-mac`) for every OS admitted into R3 closure before any R3
   target enters blocking `PERF-13` release qualification. Any OS without
   owned floor hardware (or failing feasibility in `R3-01`) receives an
   explicit owner-approved exclusion or deferral in `R3-01` and remains
   `build-only` ("not measured"), so missing hardware for one OS never
   deadlocks `R3-05` or R4.

## 37.3 Invariants preserved across every R3 desktop Chrome build

Every R3 build must preserve all core R1/R2 product and privacy invariants:

- **Local inference only (`REQ-LOCAL-INFERENCE`):** zero remote inference or
  cloud API calls; fail-open when `unpolar-host` is absent or slow.
- **5 s p95 per-post deadline (`REQ-EFFICIENCY`, [ADR-0057](adr/0057-five-seconds-per-post.md)):**
  currently **`[assumption]` (unmeasured on Windows and Linux)** — must be
  measured rigorously on EN and PL worst-case `1,200`-char posts on each OS's
  owned floor machine (specifically including a laptop without a dedicated GPU
  on Windows and Linux) with the same visible-first + 3-below priority window
  and cache, and optimized in R3 (`R3-02`/`R3-03`/`R3-04`) whenever
  measurements exceed the budget.
- **Reveal precedence & per-site switches (`REQ-REVEAL-PRECEDENCE`, `REQ-SITE-CHOICE`):**
  stale replies never re-dim revealed posts; bundled `x` and `instagram`
  plugins from `github.com/bajor/unpolar-sites` behave identically in Chrome
  and Safari.
- **Zero collection, zero sync, zero paid code (`REQ-NO-COLLECTION`, `REQ-CONFIG-SYNC`, `REQ-FREE`, `REQ-OPEN-SOURCE`):**
  no telemetry, no accounts, no cloud sync of filters, no BYOM/imported sites
  (R5), no training (R6+), and 100% Apache-2.0 source code.
