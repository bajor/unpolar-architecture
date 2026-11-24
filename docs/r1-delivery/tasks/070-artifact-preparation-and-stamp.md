---
id: "070"
trail: I
repository: et/unpolar/unpolar
depends_on: ["069"]
status: Planned
---
# 070. Prepare artifacts in the app and stamp them

**[design choice]** The containing app prepares; the handler maps only what its own build prepared.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [Preparation and the stamp](../../30-inference-placement.md#302-shared-design)
- [Lifecycle and recovery](../../30-inference-placement.md#306-lifecycle-fallback-and-recovery)

## Deliver

1. Prepare in the app when it runs: verify digests, write artifacts to the App
   Group container, run the self-check (load, the option-code check, one fixture
   decision) and write the preparation stamp.
2. Make the stamp hold the artifact digest, the app build number, the
   `ArtifactValidation` version, the OS build and the runtime and tokenizer
   versions, and have the handler compare it with its own compiled constants
   before mapping anything.
3. Return `Unavailable(needsPreparation)` on any mismatch, dim nothing, and show
   the status that asks the user to open the app.

## Verification and evidence

MODEL-03's stamp cases: a stamp differing in any one field yields `NeedsPreparation`, a stamp-less artifact is never mapped, and the SMK-01 update journey installs build N, prepares, installs build N+1 without launching the app, sees pages unchanged, then resumes after a launch.

## Stop conditions

The handler never prepares an artifact itself: the first load of a session cost 4.9 s **[measured, M-2026-11-11]**.

## Acceptance

Only artifacts prepared and stamped by the running build are mapped, and a mismatch degrades to a visible, explained pause.
