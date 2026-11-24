---
id: "066"
trail: I
repository: et/unpolar/unpolar
depends_on: ["056"]
status: Planned
---
# 066. Define and validate the model artifact contract

**[design choice]** Validation owns the contract before any weights load, so a bad artifact never reaches a runtime.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [Model contract and lineage](../../30-inference-placement.md#decision-contract-and-user-imported-models)
- [Device checks](../../08-ml-architecture.md#85-device-checks)
- [Caps](../../29-device-performance.md#293-budgets-and-hard-caps)

## Deliver

1. Create `features/model-management` with the typed artifact manifest: profile,
   basal directory files, GGUF digest, lineage, artifact bytes, ledger load
   increment, runtime and supported envelope shapes.
2. Implement `ArtifactValidation` as a pure function over the manifest and the
   files' digests, and the register of basal bases it checks lineage against.
3. Refuse, with a distinct typed reason each: bytes over the profile cap, the
   wrong profile, a missing or contradicting contract field, an option code that
   is not a single token, a calibration file of another format, a category head,
   a baked question list, prompt text of its own, and a lineage that does not end
   at a registered base.

## Verification and evidence

MODEL-01 and MODEL-03 fixtures: a model one byte over its cap fails locally and in a unit test; each refusal reason has a case; DEC-02's manifest cases pass. No test loads weights.

## Stop conditions

Do not weaken a refusal to admit a fixture, and do not add a cap or a register entry to make one pass.

## Acceptance

`model-management` validates manifests and lineage with no runtime and no weights, and every refusal is a typed reason with a test.
