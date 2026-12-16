---
type: Issue
id: "PEG-04"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-04. Closed vocabularies raise the contract version

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 4
- MODEL-08 in the [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Sealed traits or `enum`s for element types, memory spaces, architecture families, quantizations and backends, each listed in a generated vocabulary file under `contract/`.
2. A check that a change to that file raises `contract/VERSION`.

## Verification and acceptance

A seeded new quantization without a `contract/VERSION` raise fails; with the raise it passes and the PR waits on POL-02.
