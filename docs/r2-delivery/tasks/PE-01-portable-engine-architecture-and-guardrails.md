---
type: Issue
id: "PE-01"
trail: PortableEngine
repository: github.com/bajor/unpolar-architecture
depends_on: ["065-bdd"]
owner_gate: true
status: Deferred
tier: Free
release: R2
---
# PE-01. Approve the portable engine architecture and its agent guardrails

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only.
This is the design card of track PE: no PE implementation card starts
before it and
[BYOM-01](BYOM-01-custom-model-verification-architecture.md) close
([ADR-0073](../../adr/0073-r2-portable-rust-decision-engine.md)).

## Read first

- [Section 37](../../37-portable-inference-engine.md) and [ADR-0073](../../adr/0073-r2-portable-rust-decision-engine.md)
- [Section 36](../../36-custom-model-verification-and-import.md) and BYOM-01
- [Section 34.6](../../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
  and the record of Gate G1
- [ADR-0037](../../adr/0037-inference-repository.md)

## Deliver

1. The owner's answers to the open questions of
   [section 37.12](../../37-portable-inference-engine.md#3712-open-questions)
   that are still open (Q1 was answered on 2026-12-16), recorded in
   section 37 and ADR-0073.
2. One set of admission inputs shared by section 36 and
   [section 37.7](../../37-portable-inference-engine.md#377-which-models-the-engine-admits), agreed with
   BYOM-01.
3. A refined scope for the guardrail cards PEG-01 to PEG-10 and for PE-02
   to PE-16, each one change in one repository.

## Verification and acceptance

The criteria of [section 37.14](../../37-portable-inference-engine.md#3714-acceptance-of-this-design). The
agent prepares the evidence and stops at the decision; the owner decides.
