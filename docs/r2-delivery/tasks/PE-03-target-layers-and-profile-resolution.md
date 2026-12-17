---
type: Issue
id: "PE-03"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02", "PEG-01", "PEG-09", "PEG-10"]
status: Deferred
tier: Free
release: R2
---
# PE-03. Target layers and profile resolution

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it.

## Read first

- [Section 37.5](../../37-portable-inference-engine.md#375-target-profiles)
- [Decision profiles](../../specs/decision-profiles.example.yaml)
- MODEL-08 and BUDGET-03 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. The pure `profile` crate: layer schema, the narrowing meet and profile
   resolution.
2. The R1 profiles `ios-decision` and `macos-decision` expressed as
   layers under `contract/`, with a `contract/VERSION` raise.
3. Property tests for the meet: commutative, associative, idempotent, and
   never wider than any input layer.

## Open decisions parked here

**[user requirement, 2026-12-17 UTC]** Still open after the owner's iPad
review of 2026-12-17; the owner asked to park unanswered questions on the
cards they block. The step a question affects does not start before the
owner answers it in the engine's
[open questions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions),
where its proposed default stands.

- **Q5.** Is the product layer of a profile a pinned copy in the inference repository, or composed in the product? Affects deliverable 1.

## Verification and acceptance

Both R1 profiles resolve to exactly the values they hold today. A layer
that would widen a cap fails resolution. Every value cites a record
(BUDGET-03).
