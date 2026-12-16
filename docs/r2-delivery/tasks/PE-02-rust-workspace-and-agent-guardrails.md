---
type: Issue
id: "PE-02"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-01", "BYOM-01"]
status: Deferred
tier: Free
release: R2
---
# PE-02. Rust workspace skeleton and the agents' rulebook

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. This card creates the empty workspace; each guardrail of
section 37.9 is its own card, PEG-01 to PEG-10 and PE-12, and all of them
land before any engine code (owner's review, 2026-12-16 UTC).

## Read first

- [Section 37.3](../../37-portable-inference-engine.md#373-repository-layout) and
  [section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents)
- [ENG-01](../../20-enforcement.md#eng-01-portable-engine-r2) and
  [section 20.8](../../20-enforcement.md#208-the-inference-repository)

## Deliver

1. The `engine/` workspace with the crate tiers of section 37.3 as empty
   crates (`profile`, `decision-contract`, `core`, `cpu`, `metal`, `host`,
   `ffi`)
   and a pinned toolchain.
2. `make check-engine` in `make check`, the hooks and the merge workflow,
   so each guardrail card adds its check to one target.
3. The R2 section of the repository's `AGENTS.md`: the rules of section
   37.9, each naming the card and the gate that enforce it.

## Verification and acceptance

`make check-engine` runs on the empty workspace in `pre-push` and in the
merge workflow, and fails when a crate of section 37.3 is missing. No
engine logic is added.
