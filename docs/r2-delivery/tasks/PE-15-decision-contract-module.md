---
type: Issue
id: "PE-15"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-03", "BYOM-02"]
status: Deferred
tier: Free
release: R2
---
# PE-15. Decision contract and model admission as one versioned module

**Placeholder [user requirement, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. The owner's answer to Q1: these stay separate from the engine itself, but in one versioned module.

## Read first

- [Section 37.3](../../37-portable-inference-engine.md#373-repository-layout) and [section 37.12](../../37-portable-inference-engine.md#3712-open-questions), Q1
- [BYOM-02](BYOM-02-generalized-decision-contract-and-cli.md)
- PURE-01 and MODEL-08

## Deliver

1. The pure crate `decision-contract`: the decision contract and model admission rules that `DecisionContract` and `ModelAdmission` hold in Swift today, in one module versioned by `contract/VERSION`, with no dependency on the engine crates.
2. Swift `DecisionContract` and `ModelAdmission` become facades over it through the C ABI (PE-09), with their public Swift API unchanged.

## Open decisions parked here

**[user requirement, 2026-12-17 UTC]** Still open after the owner's iPad
review of 2026-12-17; the owner asked to park unanswered questions on the
cards they block. The step a question affects does not start before the
owner answers it in the engine's
[open questions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions),
where its proposed default stands.

- **Q16.** Where do the admission rules and `admit` live? Proposed: the rules in `decision-contract`, which depends only on `profile`; `admit` in `core`, which applies them.

## Verification and acceptance

The R1 Swift tests of `DecisionContract` and `ModelAdmission` pass unchanged against the facades; the crate builds for `wasm32-unknown-unknown`; it depends on no engine crate.
