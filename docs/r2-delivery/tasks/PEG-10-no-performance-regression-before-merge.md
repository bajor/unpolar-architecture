---
type: Issue
id: "PEG-10"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-12"]
status: Deferred
tier: Free
release: R2
---
# PEG-10. No performance regression before merge

**Placeholder [user requirement, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code.

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 12
- [ENG-03](../../20-enforcement.md#eng-03-no-performance-regression-before-merge-r2)
- [Section 34.2](../../34-inference-optimization.md#342-metrics) and PERF-11

## Deliver

1. A `device-lab` job on every engine PR that measures M1 to M3 and the peak for the PR head and its merge base on each required configuration.
2. A comparison against each configuration's noise band, recorded by PE-12 and approved by the owner (Q12).

## Verification and acceptance

A seeded slowdown above the noise band and a seeded extra allocation above it each block the merge; a change within the band passes; an unavailable floor device blocks, never skips.
