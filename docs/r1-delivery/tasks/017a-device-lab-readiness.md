---
id: "017a"
trail: C
repository: et/unpolar/unpolar
depends_on: ["017"]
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
3. Verify the isolated release worker's authorized signing route, with no signing
   secrets on PR workers. Check narrowly permitted kernel-log collection without
   changing privileges, credentials or personal device settings implicitly.
4. Use non-product platform canaries now; task 018 adds real app measurements and
   task 024 proves Store eligibility. Keep identifiers/secrets out of shared evidence.

## Verification and evidence

Record preflight results for every required row and demonstrate scheduler exclusion.
Missing access/device rows fail the consuming APL-01, DEV-01 or performance gate;
an unverified signing worker blocks archive/submission. No substitute simulator
or different device can fill a required physical row.

## Stop conditions

Missing setup is an explicit owner action, not permission to install agents,
broaden root access, expose signing credentials or change the supported devices.

## Acceptance

Each required device and worker prerequisite has actual readiness evidence or an
explicit blocker. Accept only when the prerequisites for task 018 are ready;
later Store/device gates still require their own exact-build evidence.
