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
# PE-11. Qualify the Rust engine and replace llama.cpp in one step

**Placeholder [user requirement, 2026-12-17 UTC].** High-level scope only;
PE-01 refines it. The owner decided that R2 removes llama.cpp completely
and that one engine core sits under the kernels
([ADR-0075](../../adr/0075-r2-before-the-talk-and-one-rust-engine.md),
engine decision ED-21). This is a decision card: the agent prepares the
evidence and stops before the removal merges.

## Read first

- [Engine design §11](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#11-migration-from-llamacpp)
  and ED-21 in the engine's
  [decisions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md)
- [Section 34.4](../../34-inference-optimization.md#344-rules-for-every-experiment)
- [Section 35](../../35-deterministic-inference.md)
- MODEL-05, PERF-01, PERF-08, PERF-11 and DEC-03 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Before anything is removed: MODEL-05 fixtures recorded from llama.cpp
   `b12110` on `floor-mobile` and `floor-mac`, with their build digests,
   frozen in `contract/engine/fixtures/` as the reference that outlives
   llama.cpp.
2. The floor-device qualification of the Rust engine on both profiles:
   PERF-11, PERF-01, MODEL-05 against the frozen fixtures, DEC-03, and
   M1 to M3 against B0.
3. The owner's decision, recorded with its numbers.
4. One change that removes llama.cpp, `BasalRuntime`, the llama.cpp
   XCFrameworks and the profile's engine choice, leaves `RustRuntime` as
   DecisionKit's only runtime, and amends MODEL-05 in
   [section 20.3](../../20-enforcement.md#203-gate-catalog) to compare with
   the frozen fixtures and `CpuRef`; then a release (REL-02).

## Verification and acceptance

The removal merges only when both profiles pass step 2 and the owner
adopts it; a profile that fails keeps the release from shipping, not a
second engine. After the change no file, symbol or digest of llama.cpp
remains in the shipped slices, and the frozen fixtures still pass.
