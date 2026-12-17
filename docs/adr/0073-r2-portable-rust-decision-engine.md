---
type: ADR
status: Proposed
amends: "0037 (from R2 the inference repository also holds a Rust workspace, and DecisionKit becomes the Swift facade over a second runtime written in Rust)"
amended_by: "0075 (the Rust engine replaces llama.cpp in one step before the talk; one engine core; decision models only)"
---
# ADR-0073: From R2 the decision engine is a portable Rust library whose design lives in unpolar-inference

**Amended on 2026-12-17 UTC by
[ADR-0075](0075-r2-before-the-talk-and-one-rust-engine.md):** R2 ships
before the talk, and the talk shows this engine. It replaces llama.cpp in
one step (card PE-11) and is the one engine core; DecisionKit is a facade
over one runtime. It computes decision readouts only. The decisions below
are amended to match.

## Context

**[user requirement, 2026-12-15 UTC]** The owner asked for the parts of
the architecture that can be platform-agnostic, probably only
`unpolar-inference`, to be refactored so that they could later run on
Android or Windows and inside other browsers' extensions: inference as a
library configured per OS, browser and device, model-agnostic, written in
a low-level language with a rich type system, with before-and-after
performance recorded for every commit.

**[user requirement, 2026-12-16 UTC]** The owner narrowed it: only
`unpolar-inference`, in Rust, starting in R2; R1 keeps its engine. After
reviewing the first version of this ADR on the iPad, the owner asked for
one card per guardrail before any engine code, a check that catches
agents who weaken a guardrail, no performance regression on a required
configuration, an entry in `unpolar-performance` for every merge, a model
compatibility skill, WebExtensions as a standing assumption, owner
approval of every engine change and version
([ADR-0074](0074-owner-approval-of-decisions-engine-changes-and-releases.md)),
and answered Q1. Then the owner required that the engine's whole design,
its decisions and its diagrams live in `unpolar-inference`, as the single
source of truth, with a verification skill in both repositories, and that
the engine be split into modules: one per compute API (Metal, CUDA,
Vulkan and others) and one thin layer per platform (Apple, Android,
Windows and others), each behind one contract, with only the Apple layer
built and the split enforced.

Facts:

1. R1's engine is llama.cpp `b12110`, not Ollama: `BasalRuntime` in Swift
   over XCFrameworks built from source
   ([ADR-0037](0037-inference-repository.md),
   [section 30.2](../30-inference-placement.md#302-shared-design))
   **[verified in this repository]**.
2. The engine is pluggable: a new runtime arrives behind `DecisionEngine`
   as a DecisionKit release (ADR-0037 decision 4).
3. Until the June 2027 talk only inference work ran
   ([ADR-0055](0055-inference-only-until-dss-2027.md)), and Gate G1 of
   [section 34.6](../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
   chose, for the talk, between patching llama.cpp and an own engine in
   C. ADR-0075 moved R2 before the talk and decided G1 for this engine.

## Decision

1. **R1 is unchanged [user requirement].** R1 runs llama.cpp `b12110`.
   No Rust enters any repository before card PE-02.
2. **A portable Rust engine from R2 [user requirement].**
   `github.com/bajor/unpolar-inference` holds a Rust workspace, `engine/`,
   that implements the decision engine as a library. R2 ships it for Safari
   on macOS and on iOS/iPadOS only, before the talk, and it replaces
   llama.cpp in one step (ADR-0075); other targets are outlines. The app,
   the extension and the site plugins stay Apple-specific.
3. **One home for the engine's design [user requirement, 2026-12-16].**
   The design, every engine decision (ED-01 onward), the open questions and
   the diagrams live only in
   [unpolar-inference docs/engine](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/README.md).
   This repository restates none of it:
   [section 37](../37-portable-inference-engine.md) is a pointer, and
   `engine-docs.lock.json` pins the documentation commit this repository
   was last checked against. Gate ENG-04 holds both sides: in the inference
   repository an engine change without a `docs/engine` change fails `make
   check`; here an engine-related change that does not move the pin to a
   commit with updated documentation fails `verify-engine-docs-sync`.
4. **Gates [design choice].** ENG-01 (mechanical guardrails), ENG-02
   (guardrail diff check before every push), ENG-03 (no performance
   regression of a required configuration before merge) and ENG-04
   (documentation has one home), in
   [section 20.3](../20-enforcement.md#203-gate-catalog); owner approval by
   POL-02 and REL-03 (ADR-0074).
5. **Modules behind two contracts [user requirement, 2026-12-16].**
   Every compute backend is its own crate behind the backend contract, and
   every platform's thin layer its own crate behind the host contract. R2
   builds the `cpu` and `metal` backends and the Apple layer (DecisionKit
   over the C ABI); the other backends and layers have a place in the
   repository and no code. The dependency check of ENG-01 enforces the
   split.
6. **Delivery [design choice].** Track PE in the
   [R2 backlog](../r2-delivery/README.md#pe-portable-rust-decision-engine-r2-free):
   PE-01 is the owner's design card; the guardrail cards PEG-01 to PEG-10,
   PE-12 and PE-17 merge before any engine code; PE-02 to PE-16 build the
   engine, and PE-11 removes llama.cpp. No PE card starts before PE-01 and
   [BYOM-01](../r2-delivery/tasks/BYOM-01-custom-model-verification-architecture.md)
   close.

Rejected:

- **Keeping the design here with a copy in the inference repository.** Two
  copies drift at the first change; the owner asked for one source.
- **Porting the whole product now.** The owner limited the change to
  `unpolar-inference`.
- **Rust before the talk** was rejected on 2026-12-16 and adopted by
  ADR-0075 on 2026-12-17: the talk now shows this engine, and B0 on
  llama.cpp stays the trajectory's start.
- The engine-level alternatives (other languages, a binary per OS version,
  model code loaded at run time, widening profiles, a tensor-level ABI,
  all guardrails in one card) are recorded with their decisions in the
  engine's
  [decisions.md](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md).

## Consequences

- ADR-0037: the inference repository holds Swift and Rust, and
  DecisionKit becomes the Swift facade over one runtime, the Rust engine
  (ADR-0075).
- Section 20 gains ENG-01 to ENG-04; FMT-01, LINT-01, TYPE-01, PURE-01,
  TEST-01, PROP-01, MUT-01, LIC-01 and OSS-01 apply to the Rust workspace
  through Cargo tools
  ([section 20.8](../20-enforcement.md#208-the-inference-repository)).
- A design change lands in `unpolar-inference` first; a pull request here
  that touches the engine waits for that one and pins its merged commit.
- Section 34.6: G1 is decided for this engine (ADR-0075); its profile of
  llama.cpp is an input to track PE.
- Cost: until PE-11, R1's product keeps llama.cpp while the Rust engine
  is built in `engine/`; nothing ships both.

## Verification

Gates ENG-01 to ENG-04, POL-02 and REL-03 and the existing PERF-01,
PERF-08, PERF-11, MODEL-05, MODEL-08, DEC-03, BUDGET-03 and REL-02 in
[section 20](../20-enforcement.md#203-gate-catalog). Design:
[unpolar-inference docs/engine](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/README.md).
Delivery: track PE of the R2 backlog. Here, `verify-engine-docs-sync` runs
before every push; the engine checks run in the inference repository.
