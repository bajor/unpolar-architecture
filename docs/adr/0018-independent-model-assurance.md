---
type: ADR
status: Proposed
would_supersede: "0006,0010,0011"
---
# ADR-0018: Independent model evaluation and qualified release claims

## Context

Upstream calibration/algorithm rankings do not prove task quality or iOS
feasibility. Teacher-generated gold can reproduce teacher errors. Dataset-card
licenses and public availability are not complete redistribution permission.

Evidence: [research snapshot](../research/0001-verification-tooling.md).

## Decision

**[design choice]** Keep the basal family as a candidate until task/runtime/device gates pass.
Independently approve rubrics, split lineage, untouched evaluation and
viewpoint/language/ambiguity/adversarial slices. Fit and package calibration for
the exact tuple. Require actual license and physical performance evidence.

## Consequences

Undefined thresholds, inadequate sample coverage, unsupported hardware or
unclear rights block the relevant release. Stock/dataset-tuned choices and optional
personal training remain separate. Preserve minus-only collection/system labeling;
no mandatory manual user annotation. Premium remains excluded from V1.

## Verification

Specification: [owned architecture section](../08-ml-architecture.md).
Required fitness functions: ML-01, PERF-01, SEC-01 and approved independent evaluation policy; see the
[authoritative matrix](../20-enforcement-matrix.md) for exact IDs/commands.
Acceptance includes passing baseline and meaningful deliberate violation, current
source/policy evidence, independent review and the relevant
[infrastructure PRs](../25-infrastructure-roadmap.md). This proposed decision is
not evidence that those checks are implemented or its supersession ratified.
