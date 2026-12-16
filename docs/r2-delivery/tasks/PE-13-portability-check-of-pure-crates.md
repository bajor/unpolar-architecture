---
type: Issue
id: "PE-13"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-04"]
status: Deferred
tier: Free
release: R2
---
# PE-13. Portability check of the pure crates

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. It ships nothing for another platform; it keeps the
pure crates portable.

## Read first

- [Section 37.3](../../37-portable-inference-engine.md#373-repository-layout) and
  [section 37.10](../../37-portable-inference-engine.md#3710-adding-an-os-or-a-browser)

## Deliver

1. A merge-workflow job that builds and tests `profile`,
   `decision-contract`, `backend-contract` and `core`, including `CpuRef`,
   on a non-Apple host, and compiles them for
   `wasm32-unknown-unknown` and `aarch64-linux-android`.

## Verification and acceptance

A seeded Apple-only API in `core` fails the job. The job uses only
hosted runners the repository already has.
