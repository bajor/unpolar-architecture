---
id: "017c"
trail: P
repository: et/unpolar/unpolar
depends_on: ["017b", "P16"]
owner_gate: true
status: Planned
---
# 017c. Provision isolated Buildkite `release` signing worker

**[design choice, [ADR-0067](../../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)]**
Keep release signing credentials on an isolated self-hosted Buildkite `release`
Mac separate from PR execution (`linux-*`, `macos-26-medium`) and `device-lab`
(`017b`) queues. Splitting `017c` from `017b` ensures a pending signing host or
App Store credential enrollment gates only release delivery (`P17`, `063`) rather
than blocking inference, filter, or UI development (`078a`–`079`).

## Read first

- [Agent protocol](../agent-protocol.md)
- [Task 017b](017b-buildkite-device-lab-workers.md)
- [Task P16](P16-release-manifest-and-notes.md)
- [Queues and hardware](../../24-buildkite-automation.md#243-queues-and-hardware)

## Deliver

1. Verify the owner-supplied isolated self-hosted Buildkite Mac on the `release`
   queue with App Store Connect / `Apple Distribution` (supporting TestFlight
   external beta delivery per [ADR-0069](../../adr/0069-r1-testflight-beta-and-website-invitations.md)
   and future App Store exports) **and** `Apple Development`
   signing access plus provisioning profiles carrying the `floor-mobile` and
   `floor-mac` UDIDs (required for `device-lab` exports and
   `xcodebuild build-for-testing` `.xctestproducts` in `release.example.yml`),
   confirming no PR or `device-lab` builds can run on it.
2. Run a non-publishing signing-readiness canary on a sealed empty/fixture
   payload (dry-run `xcodebuild -exportArchive` for both App Store Connect /
   TestFlight and `device-lab` exports plus `build-for-testing` codesign access,
   verifying zero secret or identity leakage in Buildkite logs).
3. Validate a minimal `release`-queue canary pipeline YAML with
   `validate_pipeline` (via Buildkite MCP or `buildkite-agent pipeline
   validate`) confirming `queue: release` routing before `P17` creates and
   validates the full `unpolar-ios-delivery` and `unpolar-macos-delivery`
   pipelines.

## Inline behavioral tests (`@task-017c`, `@REQ-DEVICE-FLOOR`, `@REQ-OPEN-SOURCE`)

- **B1 (Signing worker isolation):** The `release` worker exists separately
  from PR and `device-lab` queues (`linux-small`, `linux-medium`,
  `macos-26-medium`, `device-lab`) and rejects non-release/PR jobs.
- **B2 (Signing readiness canary):** A dry-run codesign / App Store Connect
  `exportArchive` canary on the `release` queue succeeds with zero private
  credentials, signing identities, or keychain tokens printed in logs.
- **A1 (Pipeline validation):** The `release`-queue canary pipeline YAML parses
  cleanly and passes `validate_pipeline` (or local `buildkite-agent pipeline
  validate`) pinned to `queue: release` (full `unpolar-ios-delivery` /
  `unpolar-macos-delivery` validation runs in `P17`).

## Seeded deviations

- Route a release signing step onto `macos-26-medium` or `device-lab`: **B1**
  and **A1** fail.
- Print a signing identity or provisioning profile secret into Buildkite logs:
  **B2** fails.

## Stop conditions

Never install Buildkite agents or enroll Apple Distribution certificates or
credentials autonomously; the owner supplies the isolated worker and signing
route. If the `release` worker is not provisioned yet, stop and record the
blocker in `HANDOFF.md`.

## Acceptance

The isolated self-hosted Buildkite `release` worker is online, passes the
signing-readiness dry-run canary with zero credential leakage, and unblocks
`P17` and `063`.
