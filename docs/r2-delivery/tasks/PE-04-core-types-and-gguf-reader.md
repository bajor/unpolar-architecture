---
type: Issue
id: "PE-04"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02", "PEG-01", "PEG-09", "PEG-10"]
status: Deferred
tier: Free
release: R2
---
# PE-04. Core types and a zero-copy GGUF reader

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it.

## Read first

- [Section 37.4](../../37-portable-inference-engine.md#374-type-level-design)
- MODEL-01 and MODEL-04 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The sealed element types and memory spaces in the pure crate
   `backend-contract`, which `core` and every backend share, and the
   newtypes for indices, offsets and counts in `core`.
2. A GGUF reader over mapped bytes: metadata and the tensor index, with
   checked arithmetic and no copy of tensor data.
3. A fuzz target, Kani harnesses for header and index arithmetic, and Miri
   over the reader's tests.

## Open decisions parked here

**[user requirement, 2026-12-17 UTC]** Still open after the owner's iPad
review of 2026-12-17; the owner asked to park unanswered questions on the
cards they block. The step a question affects does not start before the
owner answers it in the engine's
[open questions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions),
where its proposed default stands.

- **Q4.** Weight formats: GGUF only, or also safetensors? Affects the reader.
- **Q8.** Is `core` `no_std` with `alloc`? Affects the crate's attributes.

## Verification and acceptance

The pico and pico-t headers produce the tensor table the reference build
reports. Truncated, overflowing or inconsistent headers are refused with a
typed error and never panic. The time-boxed fuzz run finds no crash.
