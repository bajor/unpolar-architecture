---
id: "017"
trail: C
repository: et/unpolar/unpolar
depends_on: ["016", "018"]
status: Planned
---
# 017. Establish Swift targets and property-test support

**[design choice]** Introduce the strict native foundation before business logic.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Layer dependencies](../../05-monorepo.md#56-allowed-dependencies)
- [Pure subset](../../27-functional-core-verification.md#272-compiler-and-syntax-aware-enforcement)
- [Property testing](../../27-functional-core-verification.md#273-mandatory-property-based-testing)

## Deliver

1. Add the root Swift package and only the feature-layer targets currently needed.
   Use Swift 6 strict concurrency and warnings as errors under the approved Xcode.
   Integrate the package with task 018's existing app and extension targets.
2. Qualify and pin the selected property library with a small real value invariant,
   reproducible generation/shrinking and a replayable seeded failure.
3. Wire compiler target restrictions and pure-source checks into native validation.
   Keep effectful platform APIs out of Domain/Application.

## Verification and evidence

Run `swift test` through the maintained native check. Prove a warning, hidden
clock read, re-exported IO dependency and aliased mutable input cannot pass the
declared pure subset. Do not add an empty test just to make a runner green.

## Stop conditions

An incompatible property runner blocks meaningful Swift domain work; do not remove
PROP-01 or build an unqualified substitute. Keep model and training targets absent.

## Acceptance

Strict native checks execute real tests and properties and mechanically reject
the named dependency/purity violations.
