---
id: "022"
trail: C
repository: et/unpolar/unpolar
depends_on: ["021-bdd"]
status: Planned
---
# 022. Add actual Apple build and smoke jobs

**[design choice]** Native CI asserts behavior and preserves native failure results.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Native commands](../../22-apple-verification.md#222-native-preflight-builds-and-result-inspection)
- [Observable smoke](../../22-apple-verification.md#223-debugging-and-observable-smoke-verification)
- [CI selection](../../24-buildkite-automation.md#242-how-selection-works)

## Deliver

1. Add maintained explicit-destination build/test targets for iOS simulator and
   native macOS; record the iPad destination coverage required by the matrix.
2. Select Apple jobs from the product dependency closure and preserve exit status,
   raw output and `.xcresult` identities for the exact source commit.
3. Add a small real smoke journey: inert launch, absent consent and typed bridge
   response. Later tasks extend it when behavior becomes available.

## Verification and evidence

Show a seeded warning and a failed smoke assertion make CI fail. Verify an empty
test selector or missing destination cannot pass. Validate changed Buildkite YAML
with the official schema validator and attach actual native result links.

## Stop conditions

Do not treat a screenshot, saved result bundle or successful app launch as the
behavioral assertion. Missing Mac GUI/SDK prerequisites block the relevant job.

## Acceptance

APL-01 and initial SMK-01 execute real target behavior on their declared destinations
and report correct failures rather than a successful wrapper command.
