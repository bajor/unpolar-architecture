---
type: ADR
status: Proposed
---
# ADR-0022: Two inference profiles in the Safari extension process

## Context

On iOS the containing app is usually not running while Safari is, and an
extension cannot call it, so live inference must run in the Safari native
extension handler. The probe held 187.1 MB there on iPhone Air and iPad Air M3
and at least 2,152 MB on a Mac. iOS 27 restricts background Neural Engine
access and counts Neural Engine memory against the process. No basal model is
smaller than 811.8 MB, and no Polish-capable generative model fits iOS.
Foundation Models is rate-limited for Safari extensions on battery and does not
support Polish.

## Decision

**[design choice, pending measurement]** One shared `InferencePort` with two
profiles, both running in the extension handler:

- `ios-encoder` on iPhone and iPad: trimmed multilingual-e5-small, int8, Core
  ML, budgeted for CPU-only execution.
- `macos-decision` on Mac: basal-omni-pico Q8_0 GGUF on llama.cpp, with
  `ios-encoder` as the first-pass screen and as the fallback (Intel Macs, memory
  pressure, load or latency failure).

The containing app prepares models and is never on the live path. Caps are
defined in section 29.3 (ADR-0023).

## Consequences

Two model artifacts from one training: the Mac model is trained and the iOS
model is derived from it ([ADR-0025](0025-one-training-derived-ios-model.md)).
Both are evaluated, and there is one Swift port of basal's prompt contract to
maintain. Custom zero-shot categories exist only on Mac; iOS gets them as heads
distilled from the Mac model. Rejected: app-hosted inference on
iOS, Foundation Models, JavaScript inference, basal-2.0-mini (Bielik terms forbid processing personal data; over the Mac
artifact cap) and MLX on Mac.

## Verification

Specification: [section 30](../30-inference-placement.md). Gates MODEL-01 to
MODEL-03, PERF-01, PERF-03 and ML-01 in [section 20](../20-enforcement.md).
Accepted only after both models are measured in the handler on the lowest-RAM
device of each platform.
