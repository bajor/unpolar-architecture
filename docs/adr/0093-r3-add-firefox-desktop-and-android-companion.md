---
type: ADR
status: Accepted
amends: "0085 (resolves Android page-size alignment contradiction: android-arm64 uses Alignment::Page16K = 16_384 bytes and 16 KiB-aligned ELF LOAD segments per Android 15+ / Google Play 16 KB page-size compatibility, while Alignment::Page4K stays strictly for x86_64), 0089 (reverses the blanket exclusion of Firefox and Android and the rejection of a separate Android companion app with loopback transport; expands R3 to add Firefox on Windows 11 x64, macOS Apple Silicon, Linux x86_64, and Android arm64 alongside desktop Google Chrome while keeping Android Chrome, iOS/iPadOS Firefox, Edge, Windows 10, other browsers, and Flatpak/Snap Linux Chrome excluded; adds R3-06 and R3-07 and allows R3-01 owner deferral of Android without blocking R3-05 or desktop release), 0091 (adds Android arm64 CPU to the R4 catalog-driven engine optimization target platforms alongside iOS/iPadOS, macOS, Windows 11 x64, and Linux x86_64 when Android is admitted by R3-05, while keeping Hexagon, OpenCL, WebGPU, and WASM excluded)"
---
# ADR-0093: Add Firefox (Desktop & Android companion) to Release R3, resolve Android 16 KiB page alignment, and include Android arm64 CPU in R4

## Context

**[user requirement, 2026-12-27 UTC]** Reviewing [ADR-0089](0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
and browser extension availability across desktop and mobile operating systems,
the product owner decided to expand **Release R3** to include **Firefox on
every platform where Firefox supports extensions**, while keeping desktop
Google Chrome in R3 and leaving R1 and R2 completely unchanged:

1. **Added in R3 [user requirement, 2026-12-27 UTC]:**
   - **Desktop Firefox:** `Windows 11 x64 × Firefox`, `macOS (Apple Silicon) ×
     Firefox`, and `Linux (x86_64) × Firefox`.
   - **Mobile Firefox:** `Android (arm64) × Firefox` via a dedicated local
     Android companion app exposing an authenticated loopback HTTP endpoint on
     `127.0.0.1:<port>` backed by a foreground service and the Rust
     `unpolar-inference` engine (`arm64`, CPU backend initially `[design choice]`).
2. **Kept in R3:** `Windows 11 x64 × Chrome`, `macOS (Apple Silicon) × Chrome`,
   and `Linux (x86_64) × Chrome` (native `.deb`/`.rpm` only; Flatpak/Snap Linux
   Chrome remains excluded). R1 and R2 (Apple + Safari) remain untouched.
3. **Still explicitly excluded [user requirement, 2026-12-27 UTC]:**
   - **`Android × Chrome`** (stock Google Chrome for Android smartphones does
     not support extensions, **[verified]** via
     [Chrome Web Store Help](https://support.google.com/chrome_webstore/answer/2664769),
     accessed 2026-12-26).
   - **`iOS / iPadOS × Firefox`** (Firefox on iOS/iPadOS runs on WebKit and
     does not support browser extensions `[verified]` via
     [MDN Firefox for Android / mobile extension support](https://extensionworkshop.com/documentation/develop/differences-between-desktop-and-android-extensions/)).
   - **`Edge`**, **`Windows 10`** (EOL), and all other non-Safari / non-Chrome /
     non-Firefox browsers.
4. **Reversal of prior ADR-0089 sub-decisions:** This ADR reverses strictly the
   clauses of [ADR-0089](0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
   that excluded Firefox and Android and rejected an Android companion app over
   loopback transport. All other ADR-0089 invariants (R1/R2 scope, release
   numbering, no-dGPU floor laptop measurements, Authenticode signing on
   Windows, native `.deb`/`.rpm` Linux Chrome, `arm64`-only macOS helper,
   zero BYOM/imported-sites/training/collection/paid features in R3) remain in
   effect.
5. **Contradiction in ADR-0085 on Android page size:**
   [ADR-0085](0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)
   (and card `ENG-02a`) previously grouped Android with x86_64 as a `4 KiB`
   page-size target (`Alignment::Page4K = 4_096`). However, Android 15+ devices
   and Google Play's native-code compatibility policy require `arm64-v8a`
   native libraries (`.so`) and memory-mapped / arena allocations to support
   **16 KB (`16 KiB`) memory page sizes** (`ELF` `LOAD` segment alignment
   `16_384` bytes, zero hardcoded `4096` page-size assumptions). This
   contradiction must be resolved before R3 introduces `android-decision`.

## Decision

1. **Expand Release R3 to desktop Chrome + desktop Firefox + Firefox for Android
   [user requirement, 2026-12-27 UTC].**
   - **Desktop Firefox (`Windows 11 x64`, `macOS Apple Silicon`, `Linux x86_64`):**
     - Shares the pure TypeScript filtering core, bundled `@unpolar/sites`
       plugins (`x`, `instagram`), and the same cross-platform Rust Native
       Messaging host binary (`unpolar-host`) as desktop Chrome.
     - Ships a separate Firefox MV3 manifest using `background.scripts` (event
       page) instead of `service_worker`, a fixed `browser_specific_settings.gecko.id`,
       explicit handling of ungranted/revoked MV3 `host_permissions` (detecting
       missing site access cleanly, surfacing status/prompt via
       `permissions.request`, and failing open), and Native Messaging host
       manifests using `allowed_extensions` (keyed by the fixed Firefox add-on
       ID) rather than Chrome's `allowed_origins`.
     - Host manifest registration paths (`R3-04`):
       - Windows: `HKCU\SOFTWARE\Mozilla\NativeMessagingHosts\<name>`
       - macOS: `~/Library/Application Support/Mozilla/NativeMessagingHosts/`
       - Linux: `/usr/lib/mozilla/native-messaging-hosts/` or
         `/usr/lib64/mozilla/native-messaging-hosts/` (distribution-dependent
         system path for `.deb`/`.rpm` packages).
     - **Linux Snap / Flatpak Firefox is NOT auto-excluded:** because Ubuntu
       ships Firefox as a Snap by default and Snap Firefox routes Native
       Messaging through the `xdg-desktop-portal` (`WebExtensions`) portal,
       `R3-01` must empirically measure Snap and Flatpak Firefox Native
       Messaging on `floor-linux` before deciding support for sandboxed Linux
       Firefox packages (whereas Flatpak/Snap Linux Chrome stays excluded).
     - **AMO `data_collection_permissions` (`R3-01` decision gate):** do NOT
       blindly declare `"none"`. `R3-01` must verify against current AMO policy
       whether transmitting page post text to a local process outside the
       browser (`unpolar-host` on desktop or the Android companion app over
       loopback) requires declaring `websiteContent` in
       `browser_specific_settings.gecko.data_collection_permissions` on both
       desktop and Android, while documenting clearly that zero data leaves the
       user's device (`REQ-NO-COLLECTION`, `LEGAL-01`).
   - **Firefox on Android (`Android arm64 × Firefox`, full specification in
     [section 37.3](../37-cross-platform-and-browser-limits.md#373-firefox-on-android-companion-app-loopback-security-and-store-limits)):**
     - Because ordinary Firefox for Android extensions do not have
       `runtime.connectNative`, Android uses a dedicated local companion app:
       `content script -> extension background -> HTTP on 127.0.0.1:<port> ->
       Android app foreground service -> Rust engine (unpolar-inference) ->
       response`.
     - **Transport:** `fetch` strictly from the extension background script,
       never from content scripts. Do not assume WebSockets work (reports
       indicate Firefox Local Network Access can block WebSockets even from
       extensions `[assumption — verify in R3-01]`). `R3-01` must empirically
       measure `fetch` to `127.0.0.1:<port>` on the **release** build of
       Firefox for Android on the owner's real phone (`floor-android`).
     - **Loopback security boundary (`PLAT-01`, `SEC-01`):** because any app on
       Android with `INTERNET` can connect to `127.0.0.1:<port>` and another
       app could squat on the port to impersonate the engine, the loopback
       protocol must enforce: (1) bind strictly to `127.0.0.1` only; (2)
       one-time pairing code between app and extension establishing a shared
       secret stored locally; (3) **mutual authentication** (e.g., HMAC
       challenge-response) *before* sending any post text; (4) strict `Host`
       and `Origin` validation against the paired per-install random
       `moz-extension://<uuid>` (never hardcoded like a Chrome extension ID);
       (5) zero wildcard CORS (`Access-Control-Allow-Origin: *` forbidden); and
       (6) strict request/response size caps and rate/concurrency limits.
     - **Android `INTERNET` permission vs zero-egress proof (`SEC-01`,
       `PLAT-01`):** loopback sockets on Android require
       `android.permission.INTERNET`. `PLAT-01` (static manifest/network
       security config, bind-only-`127.0.0.1` audit, zero outbound HTTP client
       or telemetry dependencies) and `SEC-01` (dynamic on-device/E2E traffic
       isolation check proving `0` outbound bytes off `lo`/`127.0.0.1`) must
       prove zero external network egress despite declaring `INTERNET`.
     - **Companion app lifecycle:** foreground service (candidate type:
       `specialUse`, requiring Google Play policy declaration verified in
       `R3-01`), persistent visible notification, deterministic handling of
       LMK/user process kill, device reboot, and battery-saving / Doze / OEM
       restrictions. Missing app, unpaired state, stopped service, or timeout
       always **fails open** (`REQ-LOCAL-INFERENCE`, `REQ-REVEAL-PRECEDENCE`).
     - **Model delivery (`docs/32` compliance):** `R3-01` checks the active
       model file size (`pico-t`) against Google Play base-module and Play
       Asset Delivery (`install-time`) limits and selects a delivery mechanism
       that keeps zero runtime model downloads by the app in R1–R7
       ([section 32](../32-secure-training-model-delivery.md)) and preserves
       read-only `mmap` weights (zero heap copies).
     - **AMO Android metadata:** Firefox manifest declares `gecko_android` and
       the `R3-01`-resolved `data_collection_permissions`.
     - **Hardware floor (`floor-android`):** `floor-android` must be an
       **owner-owned physical Android phone** (`owned: true` in `device_pool`,
       [ADR-0050](0050-runpod-training-and-device-tests.md),
       [ADR-0076](0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)),
       measuring EN+PL `1,200`-char p95 latency (`<= 5 s` budget), peak
       RSS/PSS and LMK behavior, cold-start cost, and thermal/battery behavior.
2. **Resolve the ADR-0085 Android page-size contradiction (`16 KiB` on Android
   `arm64`) [design choice].**
   - Amends [ADR-0085](0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)
     and [`ENG-02a`](../r2-delivery/tasks/ENG-02a-rust-type-level-design-and-typestates.md):
     the `android-decision` profile (`aarch64-linux-android`, `arm64-v8a`) uses
     `backend-ggml-cpu` initially `[design choice]` and requires **`16 KiB`
     page alignment** — `slab_align = Alignment::Page16K` (`16_384` bytes) in
     `unpolar-core` / `unpolar-arena` and `16 KiB`-aligned ELF `LOAD` segments
     (`-Wl,-z,max-page-size=16384`, verified by `readelf -l` / `llvm-readelf`
     in `BUILD-01` and `PLAT-01`). Because `16_384` is a multiple of `4_096`,
     `16 KiB` alignment runs cleanly on both `16 KB` Android 15+ kernels and
     legacy `4 KB` Android kernels without runtime branching.
     `Alignment::Page4K` (`4_096`) stays exclusively for `x86_64` targets.
3. **Add R3 backlog cards `R3-06` and `R3-07`, update `R3-01`/`R3-03`/`R3-04`/`R3-05`,
   and protect desktop delivery from Android deferral.**
   - **`R3-06` (`github.com/bajor/unpolar-inference`, trail `R3-PLAT`,
     `depends_on: ["R3-01"]`):** `android-decision` (`aarch64-linux-android`,
     `backend-ggml-cpu`, `16 KiB` ELF & arena alignment, `BUILD-01`/`MOD-01`/
     `TOK-02`/`MODEL-05`, and `PERF-13` baseline on owned `floor-android`).
   - **`R3-07` (`github.com/bajor/unpolar`, trail `R3-EXT`,
     `depends_on: ["R3-03", "R3-06"]`):** Android companion app (foreground
     service, model delivery, `127.0.0.1` authenticated loopback server,
     `SEC-01`/`PLAT-01` zero-egress proofs), Firefox for Android MV3 extension
     packaging (`gecko_android`, background-only `fetch`,
     `data_collection_permissions`), and end-to-end qualification on
     `floor-android`.
   - **`R3-05` (`depends_on: ["R3-04", "R3-07"]`):** adds AMO publication
     (desktop + Android if admitted) and Android companion app distribution
     alongside Chrome Web Store and desktop installers.
   - **Non-blocking Android deferral rule [user requirement, 2026-12-27 UTC]:**
     if `R3-01` determines that Android cannot ship in R3 (e.g., missing owned
     `floor-android`, Firefox release LNA blocking loopback `fetch`, Google
     Play `specialUse` / asset-delivery wall, or unachievable `<= 5 s` p95) and
     the owner records an explicit Android deferral in `R3-01`, **that deferral
     must NOT block `R3-05` or desktop Chrome + Firefox delivery**. In that
     case `R3-06` (kept `build-only` or closed as owner-deferred) and `R3-07`
     (closed as owner-deferred) close with a dated deferral record referencing
     `R3-01`, unblocking `R3-05` to ship the admitted desktop targets and
     unlock R4.
4. **Include `Android arm64 CPU` in Release R4 engine optimization [user
   requirement, 2026-12-27 UTC].**
   - Amends [ADR-0091](0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md),
     [section 38](../38-r4-engine-optimization.md), `REQ-ENGINE-OPT-CATALOG`,
     and R4 backlog cards (`R4-01`, `R4-02`, `R4-03`, `R4-04`, `R4-05`,
     `R4-07`, `R4-08`) to include **`Android arm64 CPU`** (`android-decision`
     on owned `floor-android` when admitted by `R3-05`) in the R4
     catalog-driven engine optimization matrix alongside `iOS/iPadOS` ARM64
     CPU, `macOS` Metal/CPU, `Windows 11 x64` CPU/Vulkan, and `Linux x86_64`
     CPU/Vulkan.
   - **`Hexagon` NPU, `OpenCL` (Adreno / host-pointer), `WebGPU`, `WASM`, and
     `SYCL` remain strictly excluded** from R3 and R4 (and dedicated `CUDA`
     stays in R6 `ENG-R6-01`).

## Consequences

- `R1` and `R2` scopes, tasks, gates, and the June 2027 DSS talk milestone
  remain completely unchanged.
- Release identifiers remain `{R1, R2, R3, R4, R5, R6, R7, R8}` with zero
  release renumbering.
- Desktop Chrome and desktop Firefox reuse one pure TypeScript core, one
  bundled `@unpolar/sites` package, and one Rust `unpolar-host` binary,
  differing only in extension manifest dialect (`service_worker` vs
  `background.scripts` + `gecko.id`), host-permission UX, host manifest
  allowlist (`allowed_origins` vs `allowed_extensions`), and OS registration
  paths.
- Android adds a cleanly isolated companion-app + loopback-security +
  `android-decision` (`16 KiB` `arm64` CPU) track (`R3-06` -> `R3-07`) that
  shares the same Rust engine and `@unpolar/sites` core, is strictly gated by
  empirical `R3-01` measurements on owned `floor-android`, and can be
  owner-deferred in `R3-01` without delaying desktop R3 or R4.
- Historical ADRs (`0085`, `0089`, `0091`) keep their original historical text
  and receive only `amended_by: "0093 ..."` annotations.

Acceptance: `ADR-0093` is accepted; `0085`, `0089`, and `0091` carry only
`amended_by` updates; `docs/37`, `R3-01`..`R3-07`, `R4-01`/`R4-07` (and
affected R4 cards), `docs/02`, `docs/20`, `docs/r2-delivery/README.md`,
`linear_plan.py`, and all remaining Firefox/Android references are consistent;
`verify_architecture.py all`, `next_ticket.py --check`, `linear_plan.py`, and
`verify_performance_sync.py all` pass with zero errors.
