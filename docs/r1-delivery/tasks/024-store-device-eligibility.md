---
id: "024"
trail: C
repository: et/unpolar/unpolar
depends_on: ["023"]
status: Planned
---
# 024. Prove first-submission device eligibility

**[design choice]** Qualify distribution restrictions before the first submission.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Device coverage](../../29-device-performance.md#295-device-coverage)
- [Store decision](../../adr/0026-app-store-device-restriction.md)
- [Archive verification](../../22-apple-verification.md#225-release-evidence-and-acceptance)

## Deliver

1. Compare built/archived settings with the approved `distribution` record:
   deployment targets, arm64 macOS and the exact capability key.
2. Arrange owner-authorized signing and a narrow TestFlight eligibility canary on
   the floor iPad. Keep provisioning/account identity outside public evidence.
   Refresh task 017a's release-worker/signing readiness against this candidate's
   actual OS/Xcode, identities and route; a recorded earlier blocker must be closed.
3. Record the actual Store/TestFlight acceptance and installation result; make
   required human/Apple steps explicit rather than assuming automation can do them.

## Verification and evidence

Inspect archive `Info.plist` and signatures, then attach privacy-safe proof that
the TestFlight route admits the required iPad. A local sideload does not prove
Store capability behavior. Validate no runtime device allowlist was introduced.

## Stop conditions

Missing signing authorization, Beta review access or an unavailable floor device
leaves the check blocked. Do not alter account permissions or raise device floors
to avoid qualifying the approved configuration.

## Acceptance

Actual archive and TestFlight evidence confirms the approved first-submission
device settings without an in-app not-supported check.
