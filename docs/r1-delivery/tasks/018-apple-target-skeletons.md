---
id: "018"
trail: P
repository: et/unpolar/unpolar
depends_on: ["007"]
status: Planned
---
# 018. Create the app and native extension skeletons

**[design choice]** Build native targets with inert defaults and no product backend.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Feature and platform ownership](../../04-component-architecture.md#ownership-and-volatility)
- [Apple preflight](../../22-apple-verification.md#222-native-preflight-builds-and-result-inspection)
- [Distribution settings](../../29-device-performance.md#295-device-coverage)
- [Qualified lab readiness](017a-device-lab-readiness.md)

## Deliver

1. Establish iOS/iPadOS and native macOS app/extension targets in the task P02
   app components, plus the embedded read-only `UnpolarBundledModel.framework`
   target skeleton (shared by `.app` and `.appex` for task 071a, ADR-0064
   decision 11), with explicit schemes and composition entry points. Task 017
   adds the root Swift package later and integrates it with these targets.
2. Add approved bundle/App Group entitlement structure and deployment settings.
   Keep private signing identities outside shared files and CI logs.
3. Make launch/extension activation inert: no page extraction, capture or external
   traffic. Do not add model resources, cloud entitlements or Premium packages.
4. Introduce maintained native launch/idle measurements and `make check-r1-performance`
   (PERF-09) for these first runnable targets. Record the initial physical app
   baseline on the two required floor devices (`floor-mobile` — iPad or iPhone,
   [ADR-0065](../../adr/0065-single-mobile-floor-device.md) — plus `floor-mac`),
   using task 017a's executor when physical hardware is attached (simulator and
   macOS build checks do not block on `017a`; task P09 joins `018` and `017a`
   to lock the first physical baseline). Subsequent tasks compare existing
   cases; P09 and 026a extend the same commands (task 026 is deferred by
   ADR-0055).

## Verification and evidence

Build the declared simulator and macOS destinations with warnings as errors.
Inspect product membership, nested extensions and entitlements. Record the actual
toolchain and command outputs; signed device behavior is qualified later.
Physical development-build measurements here use task 017a's approved route;
task P17's Store qualification is not a prerequisite for those runs. Show the
app builds from a clean public clone without Premium secrets and needs no
purchase or account; tasks 008 and 010 later add the OSS-01 and FREE-01 checks.
Do not claim future model journeys.

## Stop conditions

Missing signing access or unknown group-identifier semantics needs owner/platform
qualification, not an invented identifier, entitlement or broader permission.

## Acceptance

All native skeleton targets build from the public repository and cannot collect
anything before real consent and site authorization are implemented.
