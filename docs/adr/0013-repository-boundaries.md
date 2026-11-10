---
type: ADR
status: Proposed
would_supersede: "0002"
---
# ADR-0013: Repository boundaries and independent releases

## Context

The prior five/six-product-repository design confuses release units with source
repositories and has no actual application consumers to preserve. Only the
architecture repository exists in the Entire project. The user selected existing
shared Buildkite infrastructure and requested reuse of existing shared skills.

Evidence: [research snapshot](../research/0001-verification-tooling.md).

## Decision

**[design choice]** Use one future unpolar product monorepo for features, contracts, native/browser
targets and local training. Keep the architecture home and existing tools-configs
and buildkite-pipelines ownership. Release app, browser, trainer, contract and model
artifacts independently; isolate worker credentials and packaged source closures.

## Consequences

Fewer cross-repository migrations and pins, with stricter source/build ownership
checks inside unpolar. Reject separate contracts/plugins/collection/training repos
without demonstrated independent ownership or release need. One repository does
not imply one release or shared signing/training authority.

## Verification

Specification: [owned architecture section](../05-repository-architecture.md).
Required fitness functions: OWN-01, OWN-02, DEP-01, DEP-02 and PKG-01; see the
[authoritative matrix](../20-enforcement-matrix.md) for exact IDs/commands.
Acceptance includes passing baseline and meaningful deliberate violation, current
source/policy evidence, independent review and the relevant
[infrastructure PRs](../25-infrastructure-roadmap.md). This proposed decision is
not evidence that those checks are implemented or its supersession ratified.
