---
id: "069"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["068"]
status: Planned
---
# 069. Pin the llama.cpp build and the runtime envelope

**[design choice]** Most of the handler footprint is decided by the build, so the build is part of the envelope and of the artifact identity.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [The llama.cpp build is part of the envelope](../../30-inference-placement.md#the-llamacpp-build-is-part-of-the-envelope)
- [PERF-08 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [M-2026-11-24](../../measurements/2026-11-24-decision-runtime-spike/index.md)

## Deliver

1. Build the pinned llama.cpp release from source for both platforms with
   `GGML_METAL` off and Accelerate BLAS on, link it into DecisionKit, and
   record the resulting binary's digest in `contract/profiles.yaml` beside the
   tag. R1 builds the Mac without Metal too
   ([ADR-0037](../../adr/0037-inference-repository.md) decision 2).
2. Build the typed `RuntimeSettings` per profile only from the envelope:
   `load_mode`, `use_extra_bufts`, `kv_unified`, `n_ctx`, `n_batch`, `n_ubatch`,
   `n_seq_max`, `n_outputs_max`, `n_rs_seq`, threads and one sequence per
   `llama_decode`.
3. Report the registered backends at start-up so a build can be checked, not
   only a setting.

## Verification and evidence

PERF-08 rejects a registered GPU backend on iOS and, in R1, on macOS, a `load_mode` other than mmap, `use_extra_bufts` on, `n_rs_seq` other than 0, `n_outputs_max` below `n_seq_max`, more than one sequence per decode, and any shape outside the envelope. A binary whose digest differs from the envelope fails.

## Stop conditions

Do not use a prebuilt XCFramework that links Metal for an extension target: **[measured]** it charges 74 to 76 MB of the 130 MB iOS cap and no run-time setting removes it.

## Acceptance

DecisionKit links a Metal-free runtime of the pinned release for both platforms, the contract's envelope names its digest, and PERF-08 fails every setting and build outside it.
