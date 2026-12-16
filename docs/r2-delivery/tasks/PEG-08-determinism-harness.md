---
type: Issue
id: "PEG-08"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-08. Determinism harness

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 8
- [Section 35](../../35-deterministic-inference.md) and DEC-03

## Deliver

1. A harness that runs a kernel or a whole item twice, with different thread counts, and compares the outputs bit for bit.
2. A fixed reduction order and fixed chunk boundaries as the workspace's only reduction helpers.

## Verification and acceptance

A seeded reduction whose order depends on the thread split fails the harness; the workspace's helper passes it.
