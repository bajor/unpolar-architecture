---
type: Issue
id: "PEG-03"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-03. Denied workspace lints and no suppressions

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 3
- LINT-01 in the [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The workspace lint table of rule 3, set to deny.
2. A check that the table is present and unchanged, and that no `#[allow]`, `#[expect]` or `#[ignore]` enters the workspace.

## Verification and acceptance

A seeded `unwrap()`, an `#[allow(clippy::panic)]`, an `#[ignore]` test and a lint removed from the table each fail `make check-engine`.
