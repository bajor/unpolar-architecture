---
type: Issue
id: "PE-11"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-09", "PE-10"]
owner_gate: true
status: Deferred
tier: Free
release: R2
---
# PE-11. Qualify the Rust engine and switch defaults per profile

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. This is a decision card: the agent prepares the evidence
and stops.

## Read first

- [Section 37.11](../../37-portable-inference-engine.md#3711-migration-from-llamacpp)
- [Section 34.4](../../34-inference-optimization.md#344-rules-for-every-experiment)
- [Section 35](../../35-deterministic-inference.md)

## Deliver

1. The floor-device qualification of the Rust engine for each profile:
   PERF-11, PERF-01, MODEL-05 and DEC-03, against the llama.cpp build the
   profile ships.
2. The owner's decision per profile, recorded with its numbers, and a
   release (REL-02) that switches only the profiles the owner adopted.

## Verification and acceptance

A profile switches only when the adoption rule of section 34.4 holds and
DEC-03 passes. A profile that does not switch keeps llama.cpp, and its
record says why. llama.cpp stays available as the reference build.
