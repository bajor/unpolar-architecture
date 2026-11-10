---
type: ADR
status: Proposed
would_supersede: "none"
---
# ADR-0016: Pinned shared skills and official Apple tooling

## Context

Generic skills already have a suitable common repository. Dimillian debugging
uses XcodeBuildMCP; Apple supplies official MCP/CLI with version-sensitive
capabilities. Every future Apple repository needs reliable automatic propagation.

Evidence: [research snapshot](../research/0001-verification-tooling.md).

## Decision

**[design choice]** Adopt/adapt pinned pstack and selected Dimillian workflows with MIT attribution,
provenance and immutable catalog. Use official xcrun mcpbridge interactively and
native Apple CLI unattended. Bootstrap/sync install relevant generic payloads;
application verification/scenarios stay local. Prove effective harness discovery.

## Consequences

Require on-Mac capability canaries, explicit missing-tool outcomes and reviewed
updates. No redundant general Xcode wrapper/MCP or independently edited skill
copies. Reject installing broad UI/refactor/Tuist guidance as mandatory verification.
Current Linux package validation is not native execution proof.

## Verification

Specification: [owned architecture section](../21-shared-skills-and-distribution.md).
Required fitness functions: SKL-01, BOOT-01, APPLE-01, SMOKE-01 and DEV-01; see the
[authoritative matrix](../20-enforcement-matrix.md) for exact IDs/commands.
Acceptance includes passing baseline and meaningful deliberate violation, current
source/policy evidence, independent review and the relevant
[infrastructure PRs](../25-infrastructure-roadmap.md). This proposed decision is
not evidence that those checks are implemented or its supersession ratified.
