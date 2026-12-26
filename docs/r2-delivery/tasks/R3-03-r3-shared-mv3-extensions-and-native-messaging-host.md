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
# R3-03. Shared Chromium/Firefox MV3 WebExtension core, Rust Native Messaging host (`unpolar-host`), and `PLAT-01` gate

**[user requirement, 2026-12-26 UTC; Deferred to R3; [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)]**
Builds the shared browser-extension packaging for **Chromium MV3** (`Chrome`,
`Edge`) and **Firefox MV3** (desktop + Android), implements the cross-platform
local Rust Native Messaging host binary (`unpolar-host`), and introduces
blocking gate **`PLAT-01`** in `github.com/bajor/unpolar`.

## Read first

- [Task R3-01](R3-01-r3-cross-platform-browser-limits-and-hardware-floor-study.md)
  (approved IPC framing, service-worker lifecycle, and manifest policy)
- [ADR-0089](../../adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)
- [Section 37](../../37-cross-platform-and-browser-limits.md)
- [Section 6: Plugin architecture](../../06-plugin-architecture.md) and
  [Gate catalog (`PLAT-01`, `SITE-01`, `CON-01`, `REL-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Shared Chromium MV3 & Firefox MV3 extension targets (`REQ-MULTI-BROWSER-EXTENSION`):**
   - Reuse the pure TypeScript filtering core and bundled `@unpolar/sites`
     plugins (`x`, `instagram`; zero `<all_urls>` or `optional_host_permissions`
     in R3, keeping imported sites in R4) across:
     - a **Chromium MV3** target (`Chrome` and `Edge`, service worker +
       `chrome.runtime.connectNative`), and
     - a **Firefox MV3** target (desktop Event Page + `browser.runtime.connectNative`,
       plus Android transport adapter locked in `R3-01`).
   - Preserve exact R1/R2 semantics: `REQ-REVEAL-PRECEDENCE`, `REQ-SITE-CHOICE`,
     `REQ-USER-FILTERS`, `REQ-LOCAL-INFERENCE` (fail-open when host is absent
     or timed out), `REQ-INFORMED-CONSENT`, and `REQ-NO-COLLECTION`.
2. **Cross-platform Rust Native Messaging host (`unpolar-host`):**
   - Implement the local native host binary wrapping `unpolar-inference` FFI
     (`unpolar-ffi`) over length-prefixed JSON `stdin`/`stdout` Native
     Messaging framing, enforcing the **1 MiB** host-to-extension message limit
     with chunking/bounded responses and clean cancellation on port disconnect.
   - Keep `unpolar-host` strictly local (zero outbound network sockets,
     `SEC-01`, `REQ-NO-COLLECTION`), keeping per-device filters and settings
     strictly local (`REQ-CONFIG-SYNC`, `CFG-01`).
   - Handle host crash/disconnect and post-port-close Chromium MV3 30 s idle
     service-worker teardown/reconnection cleanly without re-dimming manually
     revealed posts (`REQ-REVEAL-PRECEDENCE`).
3. **Gate `PLAT-01` implementation:**
   - Add automated checks (`make check-platform`) verifying:
     - Chrome, Edge, and Firefox MV3 manifests parse strictly with zero
       `<all_urls>` / `optional_host_permissions` and exact pinned site hosts;
     - golden `CON-01` wire fixtures round-trip between TypeScript extension
       and Rust `unpolar-host` including `<= 1 MiB` host-to-extension framing
       boundary tests;
     - seeded host crash/disconnect, post-port-close service-worker teardown &
       reconnection, and missing-host fail-open behavioral tests pass
       deterministically;
     - Windows, Linux, and Android hardware-floor refusal fixtures prove
       below-floor machines refuse cleanly without loading weights.

## Verification and acceptance

- `PLAT-01`, `CON-01`, `SITE-01`, `SEC-01`, and `REL-01` pass on both Chromium
  MV3 and Firefox MV3 targets plus `unpolar-host`.
- Inline behavioral tests (`@task-R3-03`, `@REQ-MULTI-BROWSER-EXTENSION`,
  `@REQ-REVEAL-PRECEDENCE`, `@REQ-LOCAL-INFERENCE`) cover service-worker
  restart, 1 MiB framing boundary, and fail-open behavior.

## Stop conditions

Do not start before `R3-01` is owner-approved. Never relax `SITE-01` host
scoping, never add remote inference or cloud sync, and never pull R4 BYOM or
imported sites into R3.
