---
type: Issue
id: "PEG-05"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-05. No number without a record; layers only narrow

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 5
- [Section 37.5](../../37-portable-inference-engine.md#375-target-profiles)
- BUDGET-03 and ENG-01

## Deliver

1. A check that every value of a target layer cites a measurement record or an owner's design choice that exists.
2. A check that a change never raises a cap or widens an allowed set relative to the merge base, unless the owner approved it on that PR.

## Verification and acceptance

A seeded value without a citation, a citation to a missing record and a raised `peak_handler_footprint_mb` each fail `make check-engine`.
