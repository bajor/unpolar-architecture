---
type: ADR
status: Proposed
amends: "0055 (until the talk the project ships R1 and R2, and the talk's subject is the project's own engine), 0071 (R2 ships before the talk), 0072 (ANE-01 moves before the talk with R2 and waits for Q17), 0073 (the Rust engine replaces llama.cpp in one step; one engine core), section 34.6 (Gate G1 is decided: branch B, in Rust)"
---
# ADR-0075: R2 ships before the DSS 2027 talk, and the project's own Rust engine replaces llama.cpp in one step

## Context

**[user requirement, 2026-12-17 UTC, iPad review of the engine deep dive]**
On the 17-page explanation of the engine (notes on pages 1 to 6) the owner
wrote that the Rust engine is to be done before the talk and be its main
subject, "optimizations of our own engine"; that in R2 llama.cpp is removed
completely; that there should be one core under the kernels; that the
one-step replacement, which engine decision ED-17 rejected, is what R2
does; and that the engine is only for decision models. Asked whether only
the engine or the whole of R2 moves before the talk, the owner chose the
whole of R2 (2026-12-17 UTC).

Facts:

1. [ADR-0055](0055-inference-only-until-dss-2027.md) placed every R2 track
   after the talk, and [ADR-0071](0071-r2-custom-model-import-and-free-local-collection-export.md)
   defined R2's scope. [ADR-0073](0073-r2-portable-rust-decision-engine.md)
   started the Rust engine in R2 beside llama.cpp, with a default engine
   switched per profile (engine decision ED-17)
   **[verified in this repository]**.
2. Gate G1 of [section 34.6](../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
   (card O09, week T13, 2027-03-01) chose between a patch series on
   llama.cpp (branch A, the default) and an own engine for `pico-t` in C
   (branch B) **[verified in this repository]**.
3. ADR-0055 records the owner's time after the agent break of 2026-12-21
   to 2027-01-04: about 5 to 6 hours a week until the talk
   **[verified in ADR-0055]**. R2 holds 55 cards
   ([R2 backlog](../r2-delivery/README.md)) **[verified 2026-12-17]**.

## Decision

1. **R1 and R2 both ship before the talk [user requirement].** R1
   (llama.cpp `b12110`, ended by the TestFlight external beta of
   [ADR-0069](0069-r1-testflight-beta-and-website-invitations.md)) and then
   R2 with its whole scope (tracks BYOM, COL, DTI, ANE, D and PE, imported
   site documents and the training repository, ADR-0071) ship before the
   June 2027 talk. R2 still starts only after R1's authorized release and
   the close of `BYOM-01`. R3 Premium is unchanged: R3 or later.
2. **The talk's subject is the project's own engine [user requirement].**
   Section 34's program measures the Rust engine of track PE. B0, measured
   on llama.cpp `b12110` by card O01, stays the start of the trajectory
   that the talk shows.
3. **Gate G1 is decided [user requirement].** Branch B, written in Rust as
   track PE, is the engine; branch A, a patch series on llama.cpp, is
   dropped. Card O09 records this decision instead of choosing, and O12's
   branch B is track PE.
4. **One engine core [user requirement].** No second engine runs beside
   llama.cpp. DecisionKit stays the product's API over one runtime, the
   Rust engine. One change, card
   [PE-11](../r2-delivery/tasks/PE-11-qualify-and-switch-defaults.md),
   removes llama.cpp, `BasalRuntime`, their XCFrameworks and the profile's
   engine choice, after the Rust engine qualifies on `floor-mobile` and
   `floor-mac`. Before that change, fixtures recorded from llama.cpp
   `b12110` on each floor device freeze MODEL-05's reference; after it,
   the Rust engine is compared with those frozen fixtures and with its own
   `CpuRef`.
5. **Decision models only [user requirement].** The engine computes
   decision readouts, one prefill and the option-code probabilities of
   each question, and nothing else: no sampler, no text generation, no
   chat and no embedding service. The closed operation vocabulary and the
   host contract, which has no call that generates, hold it
   ([PEG-04](../r2-delivery/tasks/PEG-04-closed-vocabularies-and-contract-version.md)).

Rejected:

- **Only the engine before the talk, the other R2 tracks after it.** The
  owner chose the whole of R2.
- **llama.cpp beside the Rust engine with a per-profile switch (ED-17).**
  Two engines to keep and to test. Its reason, a reference for MODEL-05,
  survives as frozen fixtures.
- **Branch A first.** Patches on an engine that R2 removes.

## Consequences

- Every document that placed R2 after the talk now places it before; the
  earlier ADRs keep their text and list this ADR among their amendments.
- The optimization backlog's weekly plan (weeks T05 to T21, ending
  2027-04-26) measured llama.cpp; its later cards (O05 to O08, O10 to O12)
  move to the Rust engine. Their new order and dates are the owner's open
  question Q-D, parked on [PE-01](../r2-delivery/tasks/PE-01-portable-engine-architecture-and-guardrails.md).
- **Risk [assumption].** R1 and 55 R2 cards before June 2027 at about 5 to
  6 owner hours a week is unmeasured; the plan of Q-D sets what fits, and
  what does not fit is the owner's to cut.
- [ANE-01](../r2-delivery/tasks/ANE-01-coreml-ane-mlstate-backend.md), the
  Core ML / ANE fallback of ADR-0072, would be a second engine core; it
  waits for the owner's engine question Q17.
- In `unpolar-inference` `docs/engine`, decision ED-21 records decision 4,
  amends ED-01 and supersedes ED-17.

## Verification

`verify-unpolar-architecture` and `verify-engine-docs-sync` on this
repository; ENG-04 on the inference repository; REL-01 holds each
release to its scheduled capabilities
([section 20.3](../20-enforcement.md#203-gate-catalog)). Card PE-11
amends MODEL-05 when it removes llama.cpp.
