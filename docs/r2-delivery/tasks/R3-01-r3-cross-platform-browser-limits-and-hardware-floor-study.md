---
type: Issue
id: "R3-01"
trail: R3-PLAT
release: R3
repository: github.com/bajor/unpolar-architecture
depends_on: ["REL-R2-01"]
owner_gate: true
status: Deferred
---
# R3-01. Desktop Chrome (`Windows`, `Linux`, `macOS`) limits study, hardware floors, and R3 build matrix gate

**[user requirement, 2026-12-26 UTC; HARD R3 PRE-IMPLEMENTATION DESIGN & LIMITS GATE; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
No R3 implementation card (`R3-02`..`R3-05`) may start until this research and
design gate is completed with empirical measurements and explicitly approved by
the product owner. Scope is strictly **Google Chrome on `Windows`, `Linux`, and
`macOS`** (alongside R1/R2 Apple+Safari); Android, Edge, and Firefox are
explicitly excluded.

## Read first

- [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
- [Section 37: Cross-Platform Desktop Chrome Limits and Native Builds (R3)](../../37-cross-platform-and-browser-limits.md)
- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
  [ADR-0076](../../adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md), and
  [ADR-0057](../../adr/0057-five-seconds-per-post.md)
- [engine-build-config.example.yaml](../../specs/engine-build-config.example.yaml) and
  [engine-perf-matrix.example.yaml](../../specs/engine-perf-matrix.example.yaml)
- [Gate catalog (`PLAT-01`, `PERF-13`, `BUILD-01`, `REL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Owned floor device pool selection — prioritizing no-dGPU laptops (`ADR-0050`, `ADR-0076`):**
   - Identify and register owned floor hardware in `device_pool` for R3
     (alongside existing `floor-mac`), explicitly targeting the common
     worst-case **laptop without a strong/dedicated GPU**:
     - `floor-windows` (Windows 11 x64 floor laptop **without a dedicated GPU**
       — CPU-only / integrated GPU; recording RAM, CPU ISA AVX2/AVX-512, iGPU
       Vulkan support, plus optional dGPU comparison row), and
     - `floor-linux` (Linux x86_64 floor laptop **without a dedicated GPU** or
       dual-boot partition; recording distro, kernel, native `.deb`/`.rpm`
       Chrome package, CPU ISA, and Mesa Vulkan iGPU support).
2. **Chrome MV3 & Native Messaging limits measurements (`REQ-CROSS-PLATFORM-LIMITS`, `REQ-MULTI-BROWSER-EXTENSION`):**
   - Measure and document Chrome MV3 Native Messaging lifecycle (open
     `chrome.runtime.connectNative()` port keepalive since Chrome 105, host
     crash/disconnect recovery, port-close -> 30 s idle service-worker teardown
     -> clean reconnect, in-flight cancellation), `allowed_origins` pinning to
     the single Chrome Web Store extension ID, and conservative `<= 1,000,000`-byte
     host-to-extension framing against Chrome's `1 MB` host-to-extension
     (`64 MB` ext-to-host) limit (`PLAT-01`).
   - Verify Chrome Web Store review requirements for `nativeMessaging` and
     bundled `@unpolar/sites` host permissions (`x.com`, `instagram.com`; zero
     `<all_urls>` or `optional_host_permissions` in R3).
3. **Desktop OS performance baseline, signing, packaging, and hardware-floor decisions (`REQ-PLATFORM-FLOOR`):**
   - **No-dGPU worst-case latency measurement (`[assumption]` -> `[measured]`):**
     `<= 5 s` per-post (p95) is unmeasured on Windows and Linux. Measure both
     `backend-ggml-cpu` (AVX2/AVX-512) and `backend-ggml-vulkan` (iGPU and
     optional dGPU) latency, memory, cold-load overhead (including Windows
     Defender scan cost), and end-to-end **Chrome MV3 extension + Native
     Messaging IPC** overhead on `floor-windows` (Windows 11 x64; EOL Windows
     10 excluded) and `floor-linux` no-dGPU laptops at the EN+PL `1,200`-char
     worst-case workload (`ADR-0057`). Produce an explicit **R3 optimization
     plan** for `R3-02` (engine backend/threading/model or no-dGPU tuning) and
     `R3-03` (extension + `unpolar-host` hot-path optimization) whenever
     measured p95 approaches or exceeds `5 s`. Dedicated CUDA remains in R6
     (`ENG-R6-01`).
   - **Windows Authenticode digital signing & SmartScreen plan [user requirement, 2026-12-26 UTC]:**
     lock the Authenticode code-signing certificate/service (e.g. OV/EV or
     Trusted Signing) and signing pipeline (`signtool verify /pa`) for both
     the Windows 11 installer (with
     `HKCU\Software\Google\Chrome\NativeMessagingHosts` registry registration)
     and `unpolar-host.exe` (`R3-04`, `R3-05`), and record **[assumption]**
     that signing is necessary but SmartScreen also depends on file/publisher
     reputation, to be empirically checked on `floor-windows`.
   - **Linux native-only packaging & system manifest path [user requirement, 2026-12-26 UTC]:**
     lock **`.deb` and `.rpm` packages only** at launch targeting standard
     native Google Chrome packages, verify Chrome's system-wide Native
     Messaging manifest directory `/etc/opt/chrome/native-messaging-hosts/` on
     `floor-linux` (root `.deb`/`.rpm` packages never write into user home
     directories), and explicitly exclude Flatpak (and Snap) Chrome at launch
     due to Flatpak Native Messaging sandbox connection failures (with clear
     user-facing diagnostics/docs).
   - Lock the **Windows and Linux user hardware floors and refusal mechanism**
     (`REQ-PLATFORM-FLOOR`: minimum RAM, required CPU ISA such as AVX2 vs
     baseline x86_64, CPU vs Vulkan iGPU/dGPU fallback, and installer/startup
     clean refusal on below-floor machines).
   - Lock the **macOS Chrome Native Messaging distribution path**
     (non-sandboxed Developer ID signed `arm64`-only `unpolar-host` helper /
     DMG reusing R2's Metal Rust engine without breaking App Store compliance
     for the Safari app).
4. **Architecture & spec updates (with explicit exclusion/deferral record):**
   - Record all measured limits and pinned market-share snapshots under
     `docs/measurements/` (never inventing numbers), record explicit
     owner-approved exclusions or deferrals for any OS lacking owned floor
     hardware or failing feasibility (so `R3-04`/`R3-05` inherit the approved
     target subset), and update
     [section 37](../../37-cross-platform-and-browser-limits.md),
     `docs/specs/engine-build-config.example.yaml`, and
     `docs/specs/engine-perf-matrix.example.yaml` with the owner-approved R3
     profiles and device-pool entries.

## Verification and acceptance

- Every desktop Chrome OS target (`Windows`, `Linux`, `macOS`) has empirical
  measurement records under `docs/measurements/` or an explicit evidence-backed
  exclusion/deferral.
- Windows/Linux hardware floors, refusal behavior, GPU backend choice, and
  macOS Developer ID helper design are owner-approved.
- `verify_architecture.py all` and `verify_performance_sync.py all` pass.

## Stop conditions

Do not start before R2 release closure (`REL-R2-01`) is `Done`. Do not start
`R3-02`..`R3-05` without explicit owner sign-off on `R3-01`. Zero Android,
Edge, Firefox, BYOM, imported sites, training, collection, or paid-feature
scope may enter R3.
