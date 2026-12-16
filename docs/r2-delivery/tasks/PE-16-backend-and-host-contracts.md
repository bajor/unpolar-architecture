---
type: Issue
id: "PE-16"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-06"]
status: Deferred
tier: Free
release: R2
---
# PE-16. The backend contract and the host contract, with their conformance kits

**Placeholder [user requirement, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. The owner asked for one module per compute API and one
thin layer per platform, each behind one contract, with only the Apple
layer and the `cpu` and `metal` backends built.

## Read first

- [Engine backends](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/backends.md)
  and [platform layers](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/platforms.md)
- [Engine design §3](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#3-repository-layout),
  the repository tree
- ENG-01, PURE-01 and MODEL-05 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The pure crate `backend-contract`: the closed `Op` vocabulary, `Plan`,
   the `Backend` and `Executable` traits, `BackendError`, `BackendKind`
   and the tolerance table per operation and element type, versioned by
   `contract/VERSION`.
2. `PlanBuilder` in `core`, which records a family's forward pass as a
   `Plan`, and `backend-registry`, the only crate that names concrete
   backends, linking them by Cargo feature and target.
3. The test crate `backend-conformance`, generic over any `Backend`, with
   `CpuRef` as its oracle: the checks of backends §7.
4. The host contract in `host` and the test crate `host-conformance`:
   request and result fixtures under `contract/engine/fixtures/`,
   recorded from the engine, that every platform layer replays.
5. No directory for an outline backend or platform.

## Verification and acceptance

A `CpuRef`-backed test backend passes the whole conformance kit, and a
seeded backend that changes one result beyond its tolerance, panics on an
unsupported operation or declares an operation it does not compile each
fails it. A seeded change to the tolerance table without a
`contract/VERSION` raise fails PEG-04's check. The dependency check of
PEG-02 fails on a seeded dependency from `core` to a backend, from a
backend to `core` or to another backend, and from an adapter to anything
but `host`.
