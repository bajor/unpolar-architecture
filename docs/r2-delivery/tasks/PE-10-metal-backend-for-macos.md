---
type: Issue
id: "PE-10"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-08", "PE-16"]
status: Deferred
tier: Free
release: R2
---
# PE-10. Metal backend for macOS

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it, including whether this backend is native MSL (37.12,
Q3).

## Read first

- [Section 37.4](../../37-portable-inference-engine.md#374-type-level-design)
- [Section 30.4](../../30-inference-placement.md#304-macos-profile-macos-decision)
- PERF-01 and PERF-08 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The `metal` backend in `engine/crates/backends/metal/` for the macOS
   build target only, implementing the backend contract of PE-16: MSL
   kernels in its `kernels/`, command passes as typestate, and
   compile-time layout checks of shared argument structs.
2. Metal validation in the merge workflow, and agreement with the CPU
   reference build (PERF-01).

## Verification and acceptance

Differential tests against `CpuRef` and MODEL-05 pass, Metal validation
reports no error, and a `floor-mac` record states M1 to M3. The iOS build
targets still link no Metal.
