---
id: "017a"
trail: P
repository: et/unpolar/unpolar-architecture
depends_on: []
owner_gate: true
status: Planned
---
# 017a. Verify owner-supplied local device-lab and devicectl readiness

**[design choice; amended 2026-12-10 by ADR-0067]** Establish observed
**local** hardware, OS lockfile, and `devicectl` prerequisites on **Day 1** in
`et/unpolar/unpolar-architecture` (in parallel with `P00`, `P00a`, `P00b`,
`P01a`, and `001`) before their first physical consumers (`069p`, `020a`,
`030`, `023`, `P09`, and via `017b` -> `017c`, `078a`, `079`, `026a`). Self-hosted Buildkite
qualification never stall on Buildkite agent hosting (`device-lab` moves to
[task 017b](017b-buildkite-device-lab-workers.md) and isolated `release`
signing moves to [task 017c](017c-buildkite-release-signing-worker.md)).

## Read first

- [Agent protocol](../agent-protocol.md)
- [Required physical devices](../../29-device-performance.md#295-device-coverage)
- [Queues and isolation](../../24-buildkite-automation.md#243-queues-and-hardware)
- [Apple preflight](../../22-apple-verification.md#222-native-preflight-builds-and-result-inspection)

## Deliver

1. The product owner supplies the two required physical floor devices (`floor-mobile`
   = iPad Air M3 per [ADR-0065](../../adr/0065-single-mobile-floor-device.md),
   and `floor-mac` = MacBook Air M4 16 GB, `Mac16,12`), connected via **either
   a USB cable or the local network** (paired `devicectl` / Xcode wireless
   debugging; no USB-only requirement except unplugged wireless runs for battery
   and Power Profiler), and local developer
   signing access. Record each local prerequisite as ready or blocked with its
   next owner action; reported availability is not an executed check.
2. Verify actual local connections via `xcrun devicectl list devices` and `xcodebuild
   -showdestinations`, OS/SDK compatibility, pairing, Developer Mode, active
   GUI session, and exclusive per-device OS lockfile scheduling on the lab Mac.
3. Verify the local pre-publication executor path under the approved agent user,
   confirming local runs acquire the shared per-device OS lockfile (which Buildkite
   workers in `017b` will share), unprivileged `IOPSCopyPowerSourcesInfo` +
   `caffeinate -dimsu` for `floor-mac` battery telemetry (zero `powermetrics` or
   expanded `sudo` permissions), approved kernel/process log collection
   (`ledger_phys_footprint_peak`), an unplugged wireless
   `sudo log collect --device-udid` canary on `floor-mobile` (with documented
   `sysdiagnose` fallback if Wi-Fi log collection drops on iPadOS), and
   `.appex` telemetry export via `XCUITest` attachments (`.xcresult`) or
   containing-app copy to `Documents/export/` +
   `xcrun devicectl device copy from --domain-type appDataContainer` (avoiding
   CoreDevice error `7000/11007` on `appGroupDataContainer`, `M-2026-12-09`)
   without changing host privileges or personal settings.
   Record the one-time manual setup step enabling the Safari Web Extension and
   approving the `020a` fixture host permission on `iPad Air M3` and `floor-mac`
   (including the Mac Development provisioning profile for `floor-mac`).
4. Use non-product platform canaries now; task 018 adds runnable app targets,
   task P09 locks the first local physical baseline, task 017b separately
   qualifies self-hosted Buildkite `device-lab` workers, and task 017c
   separately qualifies the isolated `release` signing worker.
   Keep device identifiers and signing identities out of shared evidence.

## Verification and evidence

Record local `devicectl` and lockfile canary results for both required floor
devices and demonstrate mutual exclusion between two concurrent local canary
invocations acquiring the OS lockfile. Missing local access/device rows block
local physical baselines (`P09`), while Buildkite CI `device-lab` rows live in
`017b` and release signing-worker rows live in `017c`. No simulator can fill a
required physical row.

## Stop conditions

Missing setup is an explicit owner action, not permission to install agents,
broaden root access, expose signing credentials or change the supported devices.

## Acceptance

Accept when both local floor devices (`floor-mobile`, `floor-mac`), local
development signing, and the shared OS per-device lockfile canary are ready
for `069p`, `020a`, `030`, `023`, and `P09`. Record any pending Buildkite `device-lab` items
as delegated to [task 017b](017b-buildkite-device-lab-workers.md) (which gates
`017c`, `078a`, `079`, and `026a`, not `069p`, `020a`, `030`, `P09`, or `018`), and any pending isolated
`release` signing items as delegated to
[task 017c](017c-buildkite-release-signing-worker.md) (which gates `P17` and
`063`).
