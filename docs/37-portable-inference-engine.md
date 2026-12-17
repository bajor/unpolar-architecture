---
type: Architecture View
status: Pointer — the design lives in unpolar-inference docs/engine
---
# 37. Portable inference engine (R2)

**[user requirement, 2026-12-16 UTC; timing amended 2026-12-17]** From R2,
which ships after R1 and before the June 2027 talk
([ADR-0075](adr/0075-r2-before-the-talk-and-one-rust-engine.md)), the
decision engine in `github.com/bajor/unpolar-inference` is a portable
library written in Rust, configured by target profiles and shipped for
Safari on macOS and iOS/iPadOS only. It replaces llama.cpp in one step and
is the one engine core; it computes decision readouts only. Its design, its decisions and its diagrams have one home:
**[unpolar-inference docs/engine](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/README.md)**.
This section restates none of it; it names what this repository keeps and
where each former subsection now lives.

This repository keeps:

1. The project-level decisions that the engine exists, where it lives,
   when it ships and that it is the only engine:
   [ADR-0073](adr/0073-r2-portable-rust-decision-engine.md) and
   [ADR-0075](adr/0075-r2-before-the-talk-and-one-rust-engine.md).
2. Owner approval of every engine change and every published version:
   [ADR-0074](adr/0074-owner-approval-of-decisions-engine-changes-and-releases.md).
3. The gates: ENG-01 to ENG-04, POL-02 and REL-03 in
   [section 20.3](20-enforcement.md#203-gate-catalog).
4. The delivery cards: track
   [PE](r2-delivery/README.md#pe-portable-rust-decision-engine-r2-free),
   PE-01 to PE-17 and the guardrail cards PEG-01 to PEG-10.
5. `engine-docs.lock.json` at the repository root: the commit of
   `docs/engine` this repository was last checked against. The
   `verify-engine-docs-sync` skill fails when an engine-related change here
   does not move it to a commit that updated the documentation (ENG-04).

Nothing here changes R1
([ADR-0055](adr/0055-inference-only-until-dss-2027.md)): R1 ships
llama.cpp `b12110`, and no Rust enters any repository before card PE-02.
The Rust engine is the subject of the talk, and Gate G1 is decided for it
([ADR-0075](adr/0075-r2-before-the-talk-and-one-rust-engine.md)).

## 37.1 Scope

Moved to
[design §1](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#1-scope):
what is portable, what stays Apple-specific, WebExtensions first, and what
the engine is not.

## 37.2 Why Rust

Moved to
[design §2](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#2-why-rust).

## 37.3 Repository layout

Moved to
[design §3](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#3-repository-layout):
the repository tree, the crate tiers and the `decision-contract` crate
(Q1). The compute backends and their contract are in
[backends](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/backends.md),
and the thin platform layers and theirs in
[platforms](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/platforms.md).

## 37.4 Type-level design

Moved to
[design §4](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#4-type-level-design).

## 37.5 Target profiles

Moved to
[design §5](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#5-target-profiles):
the six layers, narrowing by meet, and the budgets the engine inherits.

## 37.6 One binary per build target

Moved to
[design §6](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#6-one-binary-per-build-target),
including why Metal is macOS-only.

## 37.7 Which models the engine admits

Moved to
[design §7](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#7-which-models-the-engine-admits);
the admission inputs align with
[section 36](36-custom-model-verification-and-import.md) in BYOM-01.

## 37.8 Bindings and hosts

Moved to
[design §8](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#8-bindings-and-hosts):
hosts, the host message schema, the coarse ABI, the binding generator and
DecisionKit's role.

## 37.9 Guardrails for AI agents

Moved to
[design §9](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#9-guardrails-for-ai-agents):
the thirteen rules and the card that builds each. The gates that hold them
are in [section 20](20-enforcement.md#eng-01-portable-engine-r2), and the
cards in the
[R2 backlog](r2-delivery/README.md#pe-portable-rust-decision-engine-r2-free).

## 37.10 Adding an OS or a browser

Moved to
[design §10](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#10-adding-an-os-or-a-browser).

## 37.11 Migration from llama.cpp

Moved to
[design §11](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#11-migration-from-llamacpp).
Gate G1 of
[section 34.6](34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
is decided: branch B, in Rust, is track PE, and card PE-11 removes
llama.cpp in one step
([ADR-0075](adr/0075-r2-before-the-talk-and-one-rust-engine.md)).

## 37.12 Open questions

Moved to
[decisions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions).
Card PE-01 records the owner's answers there.

## 37.13 Risks

Moved to
[design §13](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/design.md#13-risks).

## 37.14 Acceptance of this design

PE-01 closes when:

1. The owner has answered the open questions in the engine's
   `decisions.md`.
2. Section 36 and the engine design agree on the admission inputs
   (BYOM-01).
3. Every PE and PEG card fits one change in one repository, every
   guardrail rule has its card, and the R2 task graph has no cycle.
4. `engine-docs.lock.json` pins a commit of `docs/engine` on
   `unpolar-inference` `main`, and `verify-engine-docs-sync` passes in its
   strict form.
5. `verify-unpolar-architecture` passes on the final tree.
