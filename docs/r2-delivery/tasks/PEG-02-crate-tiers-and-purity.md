---
type: Issue
id: "PEG-02"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PEG-02. Crate tiers and purity

**Placeholder [design choice, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 2
- [Section 37.3](../../37-portable-inference-engine.md#373-repository-layout)
- [ENG-01](../../20-enforcement.md#eng-01-portable-engine-r2) and PURE-01

## Deliver

1. A check that `profile`, `decision-contract` and `core` declare `#![forbid(unsafe_code)]` and import no file, network, clock, thread or randomness API.
2. A check that every `unsafe` block elsewhere holds one operation and a `// SAFETY:` comment.
3. A dependency-direction check that matches the arrows of
   [engine design §3](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#3-repository-layout):
   `core` depends on no backend and no adapter; a backend only on
   `backend-contract` and its compute API's binding; an adapter only on
   `host` and its platform's binding; only `backend-registry` names
   concrete backends; no backend or adapter depends on another.
4. A check that `cfg(target_os)` and OS APIs appear only in backends,
   adapters, `host` and `backend-registry`.

## Verification and acceptance

A seeded `unsafe` block in `core`, a clock call in `profile`, an `unsafe` block without `// SAFETY:` a dependency from `core` to `host`, from `core` to a backend, from one
backend to another and from an adapter to `core`, and a `cfg(target_os)`
in `profile` each fail `make check-engine` locally and in the merge workflow.
