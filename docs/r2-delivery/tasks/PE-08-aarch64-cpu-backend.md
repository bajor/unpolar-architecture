---
type: Issue
id: "PE-08"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-16"]
status: Deferred
tier: Free
release: R2
---
# PE-08. CPU backend for aarch64 with run-time feature choice

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it.

## Read first

- [Section 37.6](../../37-portable-inference-engine.md#376-one-binary-per-build-target)
- [Section 34.5](../../34-inference-optimization.md#345-leads) and the
  record of Gate G1
- PERF-08 and MODEL-05 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The `cpu` backend for aarch64 in `engine/crates/backends/cpu/`,
   implementing the backend contract of PE-16: kernels over read-only
   mapped weights, chosen at run time by CPU feature, and a thread pool
   that lives as long as the session.
2. The backend conformance kit of PE-16 passing, which includes the
   differential tests against `CpuRef` and the test that the item path
   makes no heap allocation after warm-up.
3. A `bench/` measurement on the floor devices against the adopted
   llama.cpp state, with its prediction written first (34.4).

## Verification and acceptance

Differential tests and MODEL-05 pass. The measurement record states M1 to
M3. This card adopts nothing; PE-11 does.
