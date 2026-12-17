---
id: "O09"
trail: O
repository: github.com/bajor/unpolar-inference
depends_on: ["O05", "O07", "O08"]
status: Planned
week: "T13, 2027-03-01"
---
# O09. Gate G1: patch llama.cpp or write an engine

**Decided [user requirement, 2026-12-17 UTC]
([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).**
The owner chose branch B, the project's own engine, written in Rust as
track PE; branch A is dropped. This card no longer chooses; it records the
decision with the numbers the talk shows next to it.

**Question.** How large is the work outside the matrix products and the
recurrence in B0, the reason for an own engine?

## Read first

- [Section 34.6](../../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
- The records of O01 to O04

## Deliver

1. The share of B0's item time outside the matrix products and the
   recurrence (graph build, scheduling, thread start and barriers, copies
   and dequantization), from the O02 profile, measured with M6.
2. The record of the owner's decision of 2026-12-17, citing ADR-0075 and
   the share of step 1.

## Acceptance

A record with the share, its source and the decision. The new order and
dates of the later cards are question Q-D of
[PE-01](../../r2-delivery/tasks/PE-01-portable-engine-architecture-and-guardrails.md).
