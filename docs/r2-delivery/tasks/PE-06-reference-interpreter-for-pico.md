---
type: Issue
id: "PE-06"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-04", "PE-05"]
status: Deferred
tier: Free
release: R2
---
# PE-06. The reference interpreter for the pico family

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it.

## Read first

- [Section 37.4](../../37-portable-inference-engine.md#374-type-level-design)
- MODEL-05 in the [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The op vocabulary trait `Ops` and the forward pass of the pico
   architecture family (embeddings, Gated DeltaNet, attention, norms,
   readout), written once and generic over `Ops`.
2. `CpuRef`: an `f32` interpreter that cannot fail, built one layer at a
   time against the llama.cpp reference build.

## Verification and acceptance

Every fixture probability is within 0.01 of the llama.cpp reference build,
and gate decisions change only within 0.01 of a threshold (MODEL-05).
`CpuRef` then becomes the oracle for every backend.
