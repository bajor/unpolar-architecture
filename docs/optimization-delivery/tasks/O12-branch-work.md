---
id: "O12"
trail: O
repository: github.com/bajor/unpolar-inference
depends_on: ["O09"]
status: Planned
week: "T16 to T18, 2027-03-22"
---
# O12. Build the branch G1 chose

**Question.** How far can three weeks of the chosen branch move M1 and M2,
with M3 within 0.01?

## Read first

- The record of [O09](O09-gate-g1.md) and [section 34.6](../../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
- Every technique rated for unpolar: <https://bajor.github.io/open-source-inference-engines/unpolar/>

**[user requirement, 2026-12-17 UTC]** G1 chose branch B, in Rust
([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).
Branch A is dropped, and branch B is track PE of the
[R2 backlog](../../r2-delivery/README.md#pe-portable-rust-decision-engine-r2-free):
its cards PE-02 to PE-17 replace the C prototype below, which stays as the
record of the plan before that decision.

## Deliver, branch B (an engine of the project's own)

1. The `pico-t` forward pass in `bench/`: embeddings, the 24 layers, the
   final norm and the option-code readout, in C with Accelerate, mapping the
   GGUF weights read-only.
2. Parity with the stock engine on the MODEL-05 fixtures within 0.01 (and
   `DEC-03` bit-repeatability), layer by layer first, then the readouts.
3. M1 and M2 against B0 and against branch A's best patch. It reaches the
   app only as a second `DecisionEngine` in a DecisionKit release (REL-02).

## Acceptance

A record per patch or per milestone of the prototype (with `DEC-03`
bit-repeatability recorded), and the owner's decision on each.
