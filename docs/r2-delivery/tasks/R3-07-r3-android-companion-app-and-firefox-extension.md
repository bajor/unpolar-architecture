---
type: Issue
id: "R3-07"
trail: R3-EXT
release: R3
repository: github.com/bajor/unpolar
depends_on: ["R3-03", "R3-06"]
owner_gate: false
status: Deferred
---
# R3-07. Android companion app, authenticated `127.0.0.1` loopback transport, Firefox for Android MV3 extension, and `floor-android` E2E

**[user requirement, 2026-12-27 UTC; Deferred to R3; [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)]**
Builds, hardens, and qualifies the **Android companion app** (foreground
service + authenticated `127.0.0.1:<port>` loopback HTTP bridge over `R3-06`'s
`android-decision` Rust engine) and the **Firefox for Android MV3** extension
target (reusing `R3-03`'s pure TypeScript filtering core and bundled
`@unpolar/sites` plugins) on the owner's physical `floor-android` phone.

**Non-blocking Android deferral rule:** if the owner explicitly deferred
Android in `R3-01`, `R3-07` closes cleanly with a dated owner-deferral record
referencing `R3-01` so `R3-05` proceeds with desktop Chrome + Firefox release
without delay.

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  (approved loopback protocol, `specialUse` FGS policy, `docs/32` model
  delivery option, AMO `gecko_android` + `data_collection_permissions`, and
  `floor-android` floor)
- [Task R3-03](R3-03-r3-chrome-mv3-extension-and-native-messaging-host.md) and
  [Task R3-06](R3-06-r3-android-arm64-engine-profile.md)
- [ADR-0093](../../adr/0093-r3-add-firefox-desktop-and-android-companion.md)
- [Section 37.3: Firefox on Android](../../37-cross-platform-and-browser-limits.md#373-firefox-on-android-companion-app-loopback-security-and-store-limits)
- [Section 32: Model delivery constraints](../../32-secure-training-model-delivery.md)
- [Gate catalog (`PLAT-01`, `SEC-01`, `SITE-01`, `CON-01`, `LEGAL-01`, `REL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Android companion app (`arm64-v8a`, `16 KiB` aligned, `docs/32` model delivery):**
   - Build the local Android companion app wrapping `R3-06`'s `16 KiB`-aligned
     `libunpolar_ffi.so` via JNI, local filter/settings UI (per-device only,
     `REQ-CONFIG-SYNC`), consent notice (`LEGAL-01`), and the `R3-01`-selected
     **zero-runtime-download model delivery** compliant with
     [section 32](../../32-secure-training-model-delivery.md) (Google Play
     Asset Delivery `install-time` pack or direct signed APK fallback, keeping
     read-only `mmap` weights with SHA-256 verification and zero heap copies).
   - Enforce the `R3-01`-locked Android hardware floor refusal check
     (`REQ-PLATFORM-FLOOR`: API level, `arm64-v8a`, RAM/ISA) cleanly in EN/PL
     before mapping weights.
   - Implement the **foreground service** (`android:foregroundServiceType="specialUse"`
     candidate per `R3-01`, with `PROPERTY_SPECIAL_USE_FGS_SUBTYPE`), a
     persistent visible ongoing notification with status and quick Pause/Stop
     control, and clean deterministic handling of LMK/user process kill,
     device reboot (no hidden background auto-start), and Battery Saver / Doze
     / OEM restrictions.
2. **Authenticated `127.0.0.1:<port>` loopback HTTP server (`PLAT-01`):**
   - Bind strictly to `127.0.0.1` (`Ipv4Addr::LOCALHOST`; never `0.0.0.0` or
     `[::]`).
   - Implement **one-time pairing code** setup establishing a shared secret
     stored locally (Android Keystore / encrypted local prefs in the app;
     `storage.local` in Firefox) and recording the extension's per-install
     random `moz-extension://<uuid>` origin (never hardcoded). Re-pairing
     rotates and invalidates the prior secret.
   - Enforce **mutual authentication** (HMAC-SHA256 challenge-response with
     fresh nonces on both sides and per-request authenticated MACs) **before
     any post text is transmitted**, defending against both unauthorized local
     apps and malicious port squatting / server impersonation.
   - Enforce strict `Host` (`127.0.0.1:<port>`) and paired `Origin`
     (`moz-extension://<paired-uuid>`) validation, **zero `Access-Control-Allow-Origin: *`**
     (negative fixture in `PLAT-01`), strict request/response body size caps,
     header/read timeouts, rate limiting / concurrency cap, and auth-failure
     lockout.
3. **Zero-egress proof despite `android.permission.INTERNET` (`SEC-01`, `PLAT-01`):**
   - Add static `PLAT-01` checks verifying minimal manifest permissions,
     `network_security_config.xml` (cleartext limited strictly to `127.0.0.1`,
     no user CAs), zero outbound HTTP client or telemetry/analytics SDKs in
     Gradle/Cargo trees, and bind-only-`127.0.0.1` server code.
   - Add dynamic `SEC-01` verification on `floor-android` proving **`0` bytes**
     of non-loopback egress across the full lifecycle (cold start, pairing,
     active browsing/inference, background/idle, error paths).
4. **Firefox for Android MV3 extension target (`REQ-MULTI-BROWSER-EXTENSION`):**
   - Package the Firefox MV3 extension with `browser_specific_settings.gecko.id`,
     `browser_specific_settings.gecko_android` (`R3-01`-verified min version),
     and the `R3-01`-resolved `data_collection_permissions`.
   - Implement the Android `NativeTransport` adapter using **`fetch` strictly
     from the background script** (never from content scripts; zero WebSocket
     dependency), performing mutual HMAC authentication prior to sending post
     content, handling ungranted `host_permissions` cleanly, and **failing
     open** immediately on missing app, unpaired state, stopped foreground
     service, auth mismatch, or timeout (`REQ-LOCAL-INFERENCE`,
     `REQ-REVEAL-PRECEDENCE`).
5. **End-to-end qualification on owned `floor-android`:**
   - Run E2E journeys on **release** Firefox for Android + the companion app
     on owned `floor-android`: pairing, scroll/dim/reveal on bundled `x` and
     `instagram` fixtures, stale-reply non-re-dimming, ungranted
     `host_permissions`, rogue-server impersonation rejection (no post text
     sent), unauthorized local-client rejection, companion kill/restart
     fail-open recovery, `0`-byte non-loopback egress (`SEC-01`), `16 KiB`
     APK/AAB native-lib alignment check, and EN+PL `1,200`-char `<= 5 s` p95
     end-to-end latency qualification (extension + loopback `fetch`/HMAC +
     Rust CPU inference).

## Verification and acceptance

- When Android is admitted by `R3-01`: `PLAT-01`, `SEC-01` (`0` non-loopback
  bytes despite `INTERNET`), `SITE-01`, `CON-01`, `LEGAL-01`, `REL-01`,
  `16 KiB` alignment checks, and release Firefox for Android E2E journeys pass
  on owned `floor-android` within `<= 5 s` p95 EN+PL latency.
- Inline behavioral tests (`@task-R3-07`, `@REQ-CROSS-PLATFORM-LIMITS`,
  `@REQ-MULTI-BROWSER-EXTENSION`, `@REQ-PLATFORM-FLOOR`,
  `@REQ-LOCAL-INFERENCE`, `@REQ-REVEAL-PRECEDENCE`) cover pairing, mutual
  HMAC auth rejecting spoofed servers and rogue local clients, `Host`/`Origin`
  and no-CORS-`*` enforcement, size/rate limits, background-only `fetch`,
  foreground-service kill/reboot/battery-saver fail-open, and `0`-egress proof.
- When Android is owner-deferred in `R3-01`: a dated deferral note referencing
  `R3-01` closes `R3-07` without blocking `R3-05`.

## Stop conditions

Do not start before `R3-03` and `R3-06` are `Done` (or before `R3-01` admits
Android). Never call `127.0.0.1` from content scripts, never send post text
before mutual authentication succeeds, never allow `Access-Control-Allow-Origin: *`,
never download models at runtime (`docs/32`), and never ship Android Chrome or
iOS Firefox targets.
