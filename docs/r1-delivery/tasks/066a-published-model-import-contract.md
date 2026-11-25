---
id: "066a"
trail: I
repository: et/unpolar/unpolar
depends_on: ["066"]
status: Planned
---
# 066a. Publish the model import contract as a versioned package

**[design choice]** What a device may run is decided here, in the repository that ships the app, and published so that one producer cannot drift from it.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0036](../../adr/0036-separate-training-repository.md)
- [Model contract and user imports](../../30-inference-placement.md#decision-contract-and-user-imported-models)
- [Device checks](../../08-ml-architecture.md#85-device-checks)
- [MODEL-08, MODEL-03, TRACE-01 and the protected paths](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Assemble `shared/contracts/model-import/` from what task 066 defined: the
   manifest and release schema, the profile caps, the allowed derivations, the
   basal register rules and the pointers to the format-2 conformance fixtures,
   with a `VERSION` file and a documented host checker entry point.
2. Implement `tools/repo check-contract-version`, which fails a change under
   the contract paths that does not raise `VERSION`, and add those paths to
   `tools/repo/protected-paths.yaml`.
3. Tag each released contract version in the release pipeline, and record in
   TRACE-01 which requirement portions another repository delivers against a
   pinned commit, so no portion is counted twice or lost.

## Verification and evidence

MODEL-08's product-side fixtures: an edited contract path without a `VERSION` raise fails; an untagged version fails the release pipeline; the protected-path block holds a contract change for a maintainer. MODEL-03 keeps passing with no training CLI or report anywhere in the app's path.

## Stop conditions

Do not move a check, schema or fixture out of this repository, and do not add a producer report, account or tool as a precondition of import. Do not let any consumer edit the contract.

## Acceptance

The contract is one versioned, protected, tagged package here, and a change to it cannot ship without raising its version.
