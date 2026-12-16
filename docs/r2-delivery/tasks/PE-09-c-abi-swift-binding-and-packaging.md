---
type: Issue
id: "PE-09"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-07", "PE-08", "PE-15"]
status: Deferred
tier: Free
release: R2
---
# PE-09. C ABI, Swift binding and packaging

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it.

## Read first

- [Section 37.8](../../37-portable-inference-engine.md#378-bindings-and-hosts)
- [ADR-0037](../../adr/0037-inference-repository.md) decision 4
- PERF-08 and REL-02 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The coarse C ABI of `ffi` in `engine/crates/adapters/ffi/`, the Rust
   side of the Apple platform layer, depending only on `host`, and its
   header.
2. A `DecisionEngine` in DecisionKit, `RustRuntime`, over that ABI.
3. XCFramework slices per build target of section 37.6, each digest in its
   profile, and the runtime value for the Rust engine in the contract.
4. One host message schema for engine requests and results, generated
   from the Rust types, that every WebExtensions host uses: the Safari
   handler today, a native messaging host or the WebAssembly build later
   (section 37.8).
5. `DecisionContract` and `ModelAdmission` as Swift facades over the
   `decision-contract` crate of PE-15.
6. The Swift layer replays the host conformance fixtures of PE-16 in
   DecisionKit's tests. No other platform layer is created.

## Verification and acceptance

DecisionKit's tests pass with both runtimes. No iOS slice holds a Metal
symbol (PERF-08). Every exported struct has a layout assertion. The
committed host message schema equals the generated one. The Swift layer
returns the fixtures' results unchanged. No consumer
changes its pin in this card.
