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
# PE-02. Rust workspace and agent guardrails

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. Guardrails come before any engine code.

## Read first

- [Section 37.3](../../37-portable-inference-engine.md#373-repository-layout) and
  [section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents)
- [ENG-01](../../20-enforcement.md#eng-01-portable-engine-r2) and
  [section 20.8](../../20-enforcement.md#208-the-inference-repository)

## Deliver

1. The `engine/` workspace with the crate tiers of section 37.3 as empty
   crates, a pinned toolchain and the denied workspace lints.
2. `cargo-deny` configuration against the repository's license register
   (LIC-01, OSS-01).
3. `make check-engine` in `make check`, the hooks and the merge workflow.
4. The R2 section of the repository's `AGENTS.md` with the rules of
   section 37.9, and a local verification skill that runs them.
5. The new files added to the repository's protected paths.

## Verification and acceptance

A seeded `unsafe` block in a pure crate, an `#[allow]`, an `unwrap()` and
a dependency with an unapproved license each fail `make check-engine`
locally and in the merge workflow. No engine logic is added.
