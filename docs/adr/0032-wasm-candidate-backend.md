---
type: ADR
status: Proposed
---
# ADR-0032: WebAssembly is a gated candidate, not part of R1

## Context

On 2026-11-16 the owner asked to support WebAssembly (WASM) for ML
tokenization and inference where it is technically justified, with low memory
use on iOS first, existing model compatibility and local-only inference kept.
[ADR-0022](0022-inference-placement.md) had rejected "JavaScript inference" in
one phrase without a record. The evidence is now written down in
[section 30.11](../30-inference-placement.md#3011-webassembly-evaluated-not-adopted-in-r1)
(findings W1 to W10). Its main points:

- Policy is written once in Swift, so a JavaScript backend still needs the
  native handler for every batch (W1).
- The design maps weights and never copies them, which WebAssembly memory
  cannot do **[assumption, measured by spike row S2]**, and the extension's
  JavaScript process has no measured memory limit (W2, W3).
- iOS backgrounds are nonpersistent, so a WASM instance and its model reload
  at every restart (W4); Safari's handling of `wasm-unsafe-eval` was broken in
  Safari 18 and its state on the 26.0 deployment target is unknown (W5).
- A compiled WASM tokenizer is not needed: the mature JavaScript tokenizer is
  pure JavaScript, and a JavaScript tokenizer would be a third implementation
  (W10).

## Decision

**[design choice]**

1. In R1, tokenization and inference stay in the native handler on both
   profiles ([ADR-0022](0022-inference-placement.md)). No WebAssembly ships in
   the extension. Gate WASM-01 enforces this through `wasm_backend.adopted` in
   `perf/budgets.yaml`.
2. WASM is never used for `macos-decision`.
3. For `ios-encoder`, an ONNX Runtime Web backend on the CPU `wasm` provider
   is specified behind the same interface (30.11.3), so the native interface
   does not change if it is adopted.
4. Adoption requires the spike of 30.11.4: every row S1 to S8 passes on the
   floor devices, at least one row beats the native baseline, and the owner
   names that row. Otherwise this ADR becomes Rejected.
5. The iOS tokenizer library is chosen and measured in R1 regardless
   (30.11.5); swift-transformers `Tokenizers` is the first candidate.

## Consequences

- No WASM dependency is installed and no benchmark is run until the owner
  schedules the spike. This change is documentation only.
- Adoption would need protected changes: an exception to PERF-08, a ledger
  section and cap for the JavaScript process, a new artifact cap decision (the
  Core ML file stays as the Mac fallback, so a second 29.5 MB format exceeds
  the 32 MB cap), and a release-schema `format` value.
- Rejected: WASM inference for pico (weights cannot be mapped); WebGPU, WebNN
  and WebGL providers (GPU is forbidden on iOS by PERF-08); hosting in a
  content script; a JavaScript tokenizer beside the Swift and Python ones; a
  quality benchmark of the WASM backend (ADR-0029 forbids evaluating models;
  the spike compares only one set of weights across two runtimes).

## Verification

Specification: section 30.11. Gate WASM-01 in
[section 20](../20-enforcement.md). If adopted, the spike's measurement record
under `docs/measurements/` and the existing gates MODEL-01, MODEL-05, PERF-01,
PERF-03, PERF-04 and BUDGET-01 apply to the backend unchanged.
