---
type: Issue
id: "PEG-07"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-07. Banned constructs and the dependency gate

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 7
- LIC-01, OSS-01 and PKG-01

## Deliver

1. `cargo-deny` against the repository's license register.
2. A check that rejects `transmute`, `static mut`, run-time code loading, build scripts that download and configuration read from environment variables in engine crates.

## Verification and acceptance

A seeded `transmute`, `static mut`, `std::env::var` in `core`, a downloading `build.rs` and a dependency with an unapproved license each fail `make check-engine`.
