---
id: "017a"
trail: P
repository: et/unpolar/unpolar
depends_on: ["007-bdd"]
status: Planned
---
# 017a. Verify owner-supplied device-lab and signing-worker readiness

**[design choice]** Establish observed prerequisites before their first consumer.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Required physical devices](../../29-device-performance.md#295-device-coverage)
- [Queues and isolation](../../24-buildkite-automation.md#243-queues-and-hardware)
- [Apple preflight](../../22-apple-verification.md#222-native-preflight-builds-and-result-inspection)

## Deliver

1. The product owner supplies hardware, approved signing/access and any required
   worker setup. The executor records each prerequisite as ready or blocked, with
   its next owner action. Reported availability is not an executed device check.
2. Verify actual device connections, OS/SDK compatibility, pairing, Developer Mode,
   GUI session, observed Buildkite queue/tags and exclusive device scheduling.
   **[verified]** On 2026-11-18 the organization had only hosted `macos-*` and
   `linux-*` queues (Buildkite MCP); `device-lab` and `release` did not exist.
3. Verify the isolated release worker's authorized signing route, with no signing
   secrets on PR workers. Check narrowly permitted kernel-log collection without
   changing privileges, credentials or personal device settings implicitly.
4. Use non-product platform canaries now; task 018 adds real app measurements and
   task P17 proves Store eligibility. Keep identifiers/secrets out of shared evidence.
5. Qualify the pre-publication executor path to run on the lab Mac as the approved
   agent user, locally or through already-authorized access. Native runs and CI must
   acquire the same per-device OS lock on that host; Buildkite concurrency alone
   cannot exclude a local run. Confirm this identity has the narrowly approved log
   access. Missing remote/local access is blocked, not permission to set it up.

## Verification and evidence

Record preflight results for every required row and demonstrate scheduler exclusion.
Race a local canary with a CI canary and prove they cannot use the same device
concurrently. Record the qualified invocation and lock ownership, without secrets.
Missing access/device rows fail the consuming APL-01, DEV-01 or performance gate;
an unverified signing worker blocks archive/submission. No substitute simulator
or different device can fill a required physical row.

## Stop conditions

Missing setup is an explicit owner action, not permission to install agents,
broaden root access, expose signing credentials or change the supported devices.

## Acceptance

Accept when every required device, development-signing and pre-publication execution
prerequisite for task 018 is ready. Record the independent release-signing-worker
status even if blocked; that blocker stops tasks P17/063, not development-only app
work. Those tasks refresh signing/worker checks on their actual candidates instead
of treating this early inventory as current release evidence.
