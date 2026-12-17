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
([ADR-0073](../../adr/0073-r2-portable-rust-decision-engine.md)). R2, with
this engine, ships before the June 2027 talk, and the engine replaces
llama.cpp in one step
([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).

## Read first

- [Section 37](../../37-portable-inference-engine.md) and [ADR-0073](../../adr/0073-r2-portable-rust-decision-engine.md)
- [Section 36](../../36-custom-model-verification-and-import.md) and BYOM-01
- [Section 34.6](../../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
  and the record of Gate G1
- [ADR-0037](../../adr/0037-inference-repository.md) and
  [ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)

## Deliver

1. The owner's answers to the open questions of
   [section 37.12](../../37-portable-inference-engine.md#3712-open-questions)
   that are still open (Q1 was answered on 2026-12-16), recorded in
   section 37 and ADR-0073.
2. One set of admission inputs shared by section 36 and
   [section 37.7](../../37-portable-inference-engine.md#377-which-models-the-engine-admits), agreed with
   BYOM-01.
3. A refined scope for the guardrail cards PEG-01 to PEG-10 and for PE-02
   to PE-17, each one change in one repository.
4. The owner's plan to the talk (Q-D below): the order and weeks of R2's
   tracks and of the optimization cards O05 to O15 on the Rust engine.

## Open decisions parked here

**[user requirement, 2026-12-17 UTC]** The owner's iPad review of
2026-12-17 answered Q3 (native MSL, starting from existing kernels) and Q7
(Rust) and left the rest open; the owner asked to park unanswered
questions on the cards they block. Each is answered in the engine's
[open questions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions)
or in the ADR named.

| Question | Blocks |
|---|---|
| **Q-D** ([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)). R1 and the whole of R2 now come before the talk, and the optimization cards after O04 move to the Rust engine: in what order and in which weeks, and what is cut if it does not fit 5 to 6 hours a week? | This card |
| **Q9.** Which non-Apple target comes first? | This card |
| Q2 | [PE-09](PE-09-c-abi-swift-binding-and-packaging.md) |
| Q4, Q8 | [PE-04](PE-04-core-types-and-gguf-reader.md) |
| Q5 | [PE-03](PE-03-target-layers-and-profile-resolution.md) |
| Q6 | [PE-10](PE-10-metal-backend-for-macos.md) |
| Q12 | [PE-12](PE-12-before-and-after-performance-per-commit.md) |
| Q13, Q14, Q15, Q18 | [PE-16](PE-16-backend-and-host-contracts.md) |
| Q16 | [PE-15](PE-15-decision-contract-module.md) |
| Q17 | [ANE-01](ANE-01-coreml-ane-mlstate-backend.md) |
| Q-A, Q-B, Q-C ([ADR-0074](../../adr/0074-owner-approval-of-decisions-engine-changes-and-releases.md)) | [PEG-01](PEG-01-owner-approval-of-engine-prs-and-releases.md) |

## Verification and acceptance

The criteria of [section 37.14](../../37-portable-inference-engine.md#3714-acceptance-of-this-design). The
agent prepares the evidence and stops at the decision; the owner decides.
