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
# R3-01. Cross-platform & multi-browser limits study, Android hardware floor, and R3 build matrix gate

**[user requirement, 2026-12-26 UTC; HARD R3 PRE-IMPLEMENTATION DESIGN & LIMITS GATE; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
No R3 implementation card (`R3-02`..`R3-06`) may start until this research and
design gate is completed with empirical measurements and explicitly approved by
the product owner.

## Read first

- [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
- [Section 37: Cross-Platform & Multi-Browser Limits and Native Builds (R3)](../../37-cross-platform-and-browser-limits.md)
- [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md),
  [ADR-0076](../../adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md), and
  [ADR-0057](../../adr/0057-five-seconds-per-post.md)
- [engine-build-config.example.yaml](../../specs/engine-build-config.example.yaml) and
  [engine-perf-matrix.example.yaml](../../specs/engine-perf-matrix.example.yaml)
- [Gate catalog (`PLAT-01`, `PERF-13`, `BUILD-01`, `REL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Owned floor device pool selection (`ADR-0050`, `ADR-0076`):**
   - Identify and register owned floor devices in `device_pool` for R3:
     - `floor-windows` (Windows 11 x64 floor machine; RAM, CPU AVX2/AVX-512,
       GPU vendor),
     - `floor-linux` (Linux x86_64 floor machine or partition; distro, kernel,
       native browser packages vs Flatpak/Snap), and
     - `floor-android` (owned `arm64-v8a` Android floor smartphone/tablet with
       ARMv8.2-A+ `dotprod`/`fp16`/`i8mm` and `>= 8 GB` / `>= 12 GB` RAM).
2. **Browser extension & IPC limits measurements (`REQ-CROSS-PLATFORM-LIMITS`, `REQ-MULTI-BROWSER-EXTENSION`):**
   - Measure and document Chromium MV3 (`Chrome`, `Edge`) Native Messaging
     lifecycle (open `runtime.connectNative()` port keepalive since Chrome 105,
     host crash/disconnect recovery, port-close -> 30 s idle service-worker
     teardown -> clean reconnect, in-flight cancellation) and `<= 1 MiB`
     host-to-extension (64 MiB ext-to-host in Chrome) message framing (`PLAT-01`).
   - Measure and document Firefox MV3 (desktop Event Page + Native Messaging)
     and Firefox for Android extension limits, plus Mozilla AMO source-code
     submission requirements.
   - Verify Microsoft Edge for Android mobile extension curation policy and
     decide whether `Android × Edge` ships in R3 alongside `Android × Firefox`
     or stays excluded behind curation/IPC limits.
   - Confirm and document the `Android × Chrome` exclusion (stock Chrome for
     Android smartphones supports zero extensions).
3. **Desktop OS sandboxing & GPU backend decision:**
   - Measure `ggml-cpu` (AVX2/AVX-512) vs cross-vendor `ggml-vulkan`
     (NVIDIA/AMD/Intel) latency, memory, and cold-load overhead (including
     Windows Defender scan cost) on `floor-windows` and `floor-linux` at the
     EN+PL `1,200`-char worst-case workload (`<= 5 s` p95, `ADR-0057`).
   - Decide whether dedicated CUDA builds remain in R5 (`ENG-R5-01`) or whether
     new CUDA build scope is added directly to `R3-02` (leaving `ENG-R5-01` for
     RunPod CUDA or withdrawing it via ADR — never shifting `ENG-R5-01` across
     release order).
   - Lock the **Windows and Linux user hardware floors and refusal mechanism**
     (`REQ-PLATFORM-FLOOR`: minimum RAM, required CPU ISA such as AVX2 vs
     baseline x86_64, GPU/Vulkan fallback, and installer/startup clean refusal
     on below-floor machines).
   - Lock the **Linux Flatpak/Snap policy** (documenting native distro `.deb`
     / `.rpm` / AppImage support where Native Messaging works vs Flatpak/Snap
     sandbox restrictions).
   - Lock the **macOS non-Safari (`Chrome`, `Edge`, `Firefox`) Native
     Messaging distribution path** (non-sandboxed Developer ID signed
     `arm64`-only `unpolar-host` helper / DMG reusing R2's Metal Rust engine
     without breaking App Store compliance for the Safari app).
4. **Android IPC, pairing threat model & hardware-floor lock (`REQ-PLATFORM-FLOOR`):**
   - Benchmark and select the Android local-inference transport:
     - *Option A:* Companion Android APK running `unpolar-inference` with an
       authenticated `127.0.0.1` loopback HTTP/WebSocket bridge (per-install
       bearer token defending against other local apps that can spoof `Origin`,
       strict `Origin`/CORS refusal of web pages, Foreground Service, Doze and
       mixed-content verification) — explicitly locking the **token pairing
       flow** (evaluating user-confirmed pairing code / QR / custom scheme vs
       clipboard leakage risks) and threat model; vs
     - *Option B:* In-extension WASM/WebGPU (if memory and latency pass).
   - Measure `pico-t` (up to 3 questions/domain) across `ggml-cpu`
     (`arm64-v8a` NEON + candidate ISA flags `dotprod`/`fp16`/`i8mm`),
     `ggml-vulkan`, and `ggml-opencl` (Adreno) on `floor-android` (p95 latency,
     peak RSS, thermal throttling over sustained scroll).
   - Lock the exact Android hardware floor (`arm64-v8a`, empirically chosen
     CPU ISA flags, `>= 8 GB` vs `>= 12 GB` RAM cutoff, Play Console Device
     Catalog exclusions, and startup runtime refusal contract).
5. **Architecture & spec updates (with explicit exclusion/deferral record):**
   - Record all measured limits and pinned market-share snapshots under
     `docs/measurements/` (never inventing numbers), record explicit
     owner-approved exclusions or deferrals for any platform lacking owned
     floor hardware or failing feasibility (so `R3-04`/`R3-06` inherit the
     approved target subset), and update
     [section 37](../../37-cross-platform-and-browser-limits.md),
     `docs/specs/engine-build-config.example.yaml`, and
     `docs/specs/engine-perf-matrix.example.yaml` with the owner-approved R3
     profiles and device-pool entries.

## Verification and acceptance

- Every target in the R3 matrix has empirical measurement records under
  `docs/measurements/` or an explicit evidence-backed exclusion/deferral.
- Android hardware floor (`arm64-v8a`, ISA flags, RAM cutoff, model tier,
  transport) and desktop GPU/packaging decisions are owner-approved.
- `verify_architecture.py all` and `verify_performance_sync.py all` pass.

## Stop conditions

Do not start before R2 release closure (`REL-R2-01`) is `Done`. Do not start
`R3-02`..`R3-06` without explicit owner sign-off on `R3-01`. Zero BYOM,
imported sites, training, collection, or paid-feature scope may enter R3.
