---
type: Issue
id: "PE-05"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-04"]
status: Deferred
tier: Free
release: R2
---
# PE-05. Tokenizer, prompt rendering and option-code readout

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it.

## Read first

- [Section 30.5](../../30-inference-placement.md#305-filters-at-inference)
- DEC-01, DEC-02 and TOK-01 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. A pure tokenizer, prompt rendering for the decision contract and the
   state-window cut, in `core`.
2. The option-code readout: probabilities over the answer codes from the
   last position's logits.

## Verification and acceptance

Every vendored golden prompt renders and tokenizes to the token IDs
`BasalRuntime` produces. The same logits give bit-identical probabilities
in both runtimes. No golden file is edited.
