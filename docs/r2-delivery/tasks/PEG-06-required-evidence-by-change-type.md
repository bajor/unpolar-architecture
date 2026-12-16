---
type: Issue
id: "PEG-06"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-06. Required evidence by change type

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 6
- ENG-01, PROP-01 and MODEL-05

## Deliver

1. A map from changed paths to the evidence rule 6 requires (a fuzz corpus and Kani harness for parsers, differential property tests for kernels, layout assertions for FFI, a counting-allocator test for the item path, a prediction and a record for performance).
2. A check that a change carries the evidence its paths require.

## Verification and acceptance

A seeded parser change without a fuzz target and a kernel change without a differential test each fail; the same changes with their evidence pass.
