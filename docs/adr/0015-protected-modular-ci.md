---
type: ADR
status: Proposed
would_supersede: "none"
---
# ADR-0015: Reusable Buildkite modules and protected evidence admission

## Context

The existing architecture change reports no CI and disabled gates. Candidate
scripts, green aggregate checks and self-authored result files cannot establish
independent verification. The user selected bajor/buildkite-pipelines.

Evidence: [research snapshot](../research/0001-verification-tooling.md).

## Decision

**[design choice]** Define shared modules once in buildkite-pipelines and use immutable consumer
references/configuration. Independent policy/verifier/requirements and expected
job inventory govern isolated execution. Collect authenticated exact-revision,
base, attempt and raw-artifact evidence before host admission.

## Consequences

A dispatcher is only orchestration until real verifier/worker/admission controls
are provisioned and negative cases pass. Signed steps do not protect mutable
scripts/environment. Reject candidate-driven policy promotion, missing/old green
results, automatic baseline acceptance and unsupported host merge assumptions.

## Verification

Specification: [owned architecture section](../24-buildkite-automation.md).
Required fitness functions: TRUST-01, EVID-01 and MERGE-01; see the
[authoritative matrix](../20-enforcement-matrix.md) for exact IDs/commands.
Acceptance includes passing baseline and meaningful deliberate violation, current
source/policy evidence, independent review and the relevant
[infrastructure PRs](../25-infrastructure-roadmap.md). This proposed decision is
not evidence that those checks are implemented or its supersession ratified.
