---
type: Issue
id: "R3-03"
trail: R3-EXT
release: R3
repository: github.com/bajor/unpolar
depends_on: ["R3-01"]
owner_gate: false
status: Deferred
---
# R3-03. Chrome MV3 WebExtension, Rust Native Messaging host (`unpolar-host`), and `PLAT-01` gate

**[user requirement, 2026-12-26 UTC; Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Builds the desktop **Google Chrome MV3** extension packaging (shared across
`Windows`, `Linux`, and `macOS`), implements the cross-platform local Rust
Native Messaging host binary (`unpolar-host`), and introduces blocking gate
**`PLAT-01`** in `github.com/bajor/unpolar`.

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  (approved Chrome Native Messaging framing, service-worker lifecycle, and
  manifest policy)
- [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Section 6: Plugin architecture](../../06-plugin-architecture.md) and
  [Gate catalog (`PLAT-01`, `SITE-01`, `CON-01`, `REL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Desktop Chrome MV3 extension target (`REQ-MULTI-BROWSER-EXTENSION`):**
   - Reuse the pure TypeScript filtering core and bundled `@unpolar/sites`
     plugins (`x`, `instagram`; zero `<all_urls>` or `optional_host_permissions`
     in R3, keeping imported sites in R4) for one **Chrome MV3** extension
     target (`chrome.runtime.connectNative`).
   - Preserve exact R1/R2 semantics: `REQ-REVEAL-PRECEDENCE`, `REQ-SITE-CHOICE`,
     `REQ-USER-FILTERS`, `REQ-LOCAL-INFERENCE` (fail-open when host is absent
     or timed out), `REQ-INFORMED-CONSENT`, and `REQ-NO-COLLECTION`.
2. **Cross-platform Rust Native Messaging host (`unpolar-host`):**
   - Implement the local native host binary wrapping `unpolar-inference` FFI
     (`unpolar-ffi`) over length-prefixed JSON `stdin`/`stdout` Native
     Messaging framing, enforcing a conservative **`<= 1,000,000`-byte**
     host-to-extension message cap (strictly under Chrome's documented `1 MB`
     host-to-extension limit; `64 MB` ext-to-host) with chunking/bounded
     responses and clean cancellation on port disconnect.
   - Keep `unpolar-host` strictly local (zero outbound network sockets,
     `SEC-01`, `REQ-NO-COLLECTION`), keeping per-device filters and settings
     strictly local (`REQ-CONFIG-SYNC`, `CFG-01`).
   - Handle host crash/disconnect and post-port-close Chromium MV3 30 s idle
     service-worker teardown/reconnection cleanly without re-dimming manually
     revealed posts (`REQ-REVEAL-PRECEDENCE`).
   - **Hot-path performance instrumentation & optimization [user requirement, 2026-12-26 UTC]:**
     instrument and minimize end-to-end overhead in both the Chrome MV3
     extension and `unpolar-host` (keeping `unpolar-host` warm across posts so
     model weights stay mapped with zero per-post process spawn, minimizing
     DOM-extraction / service-worker / JSON-framing latency, enforcing
     visible-first + 3-below batching, cache hits on scroll-back, and zero
     main-thread UI jank) so extension + IPC overhead leaves maximal headroom
     for no-dGPU laptop inference under the `5 s` p95 ceiling.
3. **Gate `PLAT-01` core implementation (`R3-03`-owned checks):**
   - Add automated checks (`make check-platform`) verifying:
     - the Chrome MV3 manifest parses strictly with zero `<all_urls>` /
       `optional_host_permissions` and exact pinned site hosts, and the Native
       Messaging host manifest template pins `allowed_origins` strictly to the
       single Chrome Web Store extension ID;
     - golden `CON-01` wire fixtures round-trip between TypeScript extension
       and Rust `unpolar-host` including `<= 1,000,000`-byte host-to-extension
       framing boundary tests;
     - seeded host crash/disconnect, post-port-close service-worker teardown &
       reconnection, and missing-host fail-open behavioral tests pass
       deterministically;
     - extension + Native Messaging IPC latency-overhead benchmark bounds pass
       on synthetic fixtures;
     - Windows and Linux hardware-floor refusal fixtures prove below-floor
       machines refuse cleanly without loading weights.
     (Packaging-specific `PLAT-01` sub-checks — `signtool verify /pa`,
     `.deb`/`.rpm` system manifest validation, and `arm64`-only macOS binary
     verification — are implemented in `R3-04`.)

## Verification and acceptance

- `PLAT-01`, `CON-01`, `SITE-01`, `SEC-01`, and `REL-01` pass on the Chrome MV3
  target and `unpolar-host`.
- Inline behavioral tests (`@task-R3-03`, `@REQ-MULTI-BROWSER-EXTENSION`,
  `@REQ-REVEAL-PRECEDENCE`, `@REQ-LOCAL-INFERENCE`, `@REQ-PLATFORM-FLOOR`)
  cover host disconnect/reconnect, `<= 1,000,000`-byte framing boundary,
  `allowed_origins` pinning, IPC overhead bounds, hardware-floor refusal, and
  fail-open behavior.

## Stop conditions

Do not start before `R3-01` is owner-approved. Never add Android, Edge, or
Firefox targets, never relax `SITE-01` host scoping, never add remote inference
or cloud sync, and never pull R4 BYOM or imported sites into R3.
