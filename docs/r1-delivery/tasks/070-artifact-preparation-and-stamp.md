---
id: "070"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["069-bdd"]
status: Planned
---
# 070. Provide artifact preparation and the stamp

**[design choice]** DecisionKit provides the preparation and the stamp; the containing app runs the first, and the handler maps only what its own build prepared (task 072a wires both).

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [Preparation and the stamp](../../30-inference-placement.md#302-shared-design)
- [Lifecycle and recovery](../../30-inference-placement.md#306-lifecycle-fallback-and-recovery)

## Deliver

1. Implement `ModelPreparation`: verify digests, write artifacts to a
   container directory the caller names, run the self-check (load, the
   option-code check, one fixture decision) and write the preparation stamp.
2. Make `PreparationStamp` hold the artifact digest, the app build number, the
   `ArtifactValidation` version, the OS build, the runtime and tokenizer
   versions and `n_ubatch`, which moves the readouts
   ([section 30.2](../../30-inference-placement.md#302-shared-design)), with
   a pure comparison against the caller's compiled constants that needs no
   model bytes.
3. Return `NeedsPreparation` on any mismatch, so that a caller can refuse to
   map the artifact.

## Verification and evidence

MODEL-03's stamp cases in this repository: a stamp differing in any one field yields `NeedsPreparation`, and a stamp-less artifact is never usable. The SMK-01 update journey belongs to task 072a in the product.

## Stop conditions

The handler never prepares an artifact itself: the first load of a session cost 4.9 s **[measured, M-2026-11-11]**.

## Acceptance

Preparation and the stamp exist as tested DecisionKit functions, and a mismatch in any field is detected without reading model bytes.
