---
type: Issue
id: "PEG-02"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-02. Crate tiers and purity

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 2
- [Section 37.3](../../37-portable-inference-engine.md#373-repository-layout)
- [ENG-01](../../20-enforcement.md#eng-01-portable-engine-r2) and PURE-01

## Deliver

1. A check that `profile`, `decision-contract` and `core` declare `#![forbid(unsafe_code)]` and import no file, network, clock, thread or randomness API.
2. A check that every `unsafe` block elsewhere holds one operation and a `// SAFETY:` comment.
3. A dependency-direction check that matches the arrows of section 37.3.

## Verification and acceptance

A seeded `unsafe` block in `core`, a clock call in `profile`, an `unsafe` block without `// SAFETY:` and a dependency from `core` to `host` each fail `make check-engine` locally and in the merge workflow.
