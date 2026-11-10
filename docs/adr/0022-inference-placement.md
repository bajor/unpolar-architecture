---
type: ADR
status: Proposed
---
# ADR-0022: Device-sized student model in the Safari extension process

## Context

The earlier design ran `basal-2.0-mini` on the device. It is a 1.5B-parameter
model whose smallest file is 1.1 GB, while the iOS Safari extension handler
was limited to 80 MB in the last official statement (iOS 15.1). On iOS the
containing app is not running while the user browses and an extension cannot
call it, so the app cannot host inference. Apple's system model is
rate-limited for Safari extensions on battery. JavaScript inference in the
extension runs in contexts that iOS terminates and that cannot use the Neural
Engine reliably.

## Decision

**[design choice, pending Phase 0]** Run one small multilingual encoder
"student", distilled from `basal-2.0-max` labels, inside the Safari native
extension handler on iPhone, iPad and Mac, on the Neural Engine through Core ML
(Core AI compared in Phase 0). The containing app verifies, compiles and
specializes the model into the App Group container and runs the self-check; it
is never on the live path. The basal models run only on user-controlled
hardware as teacher and evaluator. No Mac-only helper unless Phase 0 measures
a need.

## Consequences

The device model is smaller and less capable than `basal-2.0-mini`; quality
must be proven on the independent benchmark. REQ-MODEL-CHOICE's "stock basal"
starting model needs a product decision on its meaning. Personal adaptation
retrains student heads or a small adapter. One model, runtime and evaluation
serve all platforms.

## Verification

Specification: [section 30](../30-inference-placement.md). Gates ML-01,
PERF-01 and PERF-02 in [section 20](../20-enforcement.md). Accepted only with
Phase 0 measurements of the handler ceiling, lifetime and student results.
