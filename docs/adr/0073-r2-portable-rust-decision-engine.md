---
type: ADR
status: Proposed
amends: "0037 (from R2 the inference repository also holds a Rust workspace, and DecisionKit becomes the Swift facade over a second runtime written in Rust)"
---
# ADR-0073: From R2 the decision engine is a portable Rust library configured by target profiles

## Context

**[user requirement, 2026-12-15 UTC]** The owner asked for the parts of
the architecture that can be platform-agnostic, probably only
`unpolar-inference`, to be refactored so that they could later run on
Android or Windows and inside other browsers' extensions. Inference is to
be treated as a library, not a fixed solution for Safari and iOS. The
limits of the system and the browser are configured per device, and the
optimizations and the whole engine adapt to them. The work starts with
macOS and iOS only and stays extensible. The engine is to be written in a
low-level language, functional with a rich type system if possible, and
to be model-agnostic. The owner asked whether language bindings and
per-platform builds are needed, and asked for verification skills that
record every commit's performance before and after in
`github.com/bajor/unpolar-performance`.

**[user requirement, 2026-12-16 UTC]** The owner narrowed the request:
only `unpolar-inference`, in Rust, starting in R2; R1 keeps its current
engine; R2 gets placeholder cards for the engine's guardrails and
architecture. The owner's draft lists the Rust features to use: sealed
traits, typestate, newtypes, const generics, branded lifetimes, move
semantics, zero-copy casting, `Infallible`, checked arithmetic, workspace
lints, a tagless-final `Backend`, sum types, and a pure core with an
imperative shell. The owner also asked how the constraints of each OS and
OS version are configured, whether there is a binary per platform or per
OS version, and how the models the engine may use are constrained.

Facts:

1. R1's engine is llama.cpp `b12110`, not Ollama: `BasalRuntime` in Swift
   over XCFrameworks built from source
   ([ADR-0037](0037-inference-repository.md),
   [section 30.2](../30-inference-placement.md#302-shared-design))
   **[verified in this repository]**.
2. A narrow per-platform configuration already exists:
   `contract/profiles.yaml` with the profiles `ios-decision` and
   `macos-decision`
   ([decision profiles](../specs/decision-profiles.example.yaml)).
3. The engine is pluggable: a new runtime arrives behind `DecisionEngine`
   as a DecisionKit release (ADR-0037 decision 4).
4. Until the June 2027 talk only inference work runs, and deferred intent
   is recorded, not built
   ([ADR-0055](0055-inference-only-until-dss-2027.md)). Gate G1 of
   [section 34.6](../34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)
   chooses, for the talk, between patching llama.cpp and an own engine in
   C.
5. iOS links no Metal (PERF-08): linking it charged 74 to 76 MB of the
   130 MB cap
   ([M-2026-11-24](../measurements/2026-11-24-decision-runtime-spike/index.md)).

## Decision

1. **R1 is unchanged [user requirement].** R1 and the optimization
   program before the talk run llama.cpp `b12110`
   ([section 34](../34-inference-optimization.md)). No Rust enters any
   repository before R2.
2. **A portable Rust engine from R2 [user requirement; layout: design
   choice].** `github.com/bajor/unpolar-inference` holds a Rust workspace,
   `engine/`, that implements the decision engine as a library with one C
   ABI ([section 37](../37-portable-inference-engine.md)). Only the engine
   is portable. The app, the extension and the site plugins stay
   Apple-specific.
3. **Target profiles [design choice].** The engine is configured by a
   target profile composed of layers (engine, OS family, OS version, host,
   device class, product) that may only narrow. The R1 profile names and
   values are kept
   ([section 37.5](../37-portable-inference-engine.md#375-target-profiles)).
4. **Builds [design choice].** One binary per build target (Rust triple,
   minimum OS, linked backends), not per OS version. CPU and GPU
   differences inside a build target are chosen at run time
   ([section 37.6](../37-portable-inference-engine.md#376-one-binary-per-build-target)).
5. **Models [design choice].** Admission is a pure function of the model
   manifest, a capability manifest that the build generates, and the
   target profile. It predicts the memory ledger before any weight is read;
   the device probe measures and decides. Architecture families are a
   closed set, and adding one is an engine release
   ([section 37.7](../37-portable-inference-engine.md#377-which-models-the-engine-admits)).
6. **Bindings [design choice].** R2 needs only Swift, over the C ABI. A
   desktop browser would reach a Rust native messaging host with no
   binding, an Android app would use Kotlin over JNI, and a browser
   without a native host would use WebAssembly with generated TypeScript
   declarations
   ([section 37.8](../37-portable-inference-engine.md#378-bindings-and-hosts)).
7. **Shipped scope in R2 [user requirement].** Safari on macOS and on
   iOS/iPadOS only. Other targets are outlines.
8. **Agent guardrails and a gate [design choice].** The rules of
   [section 37.9](../37-portable-inference-engine.md#379-guardrails-for-ai-agents)
   hold in the inference repository from card PE-02, and gate ENG-01
   enforces the mechanical ones
   ([section 20.3](../20-enforcement.md#eng-01-portable-engine-r2)).
9. **Performance before and after [user requirement, 2026-12-15].** Every
   merged engine commit publishes its before-and-after metrics to
   `github.com/bajor/unpolar-performance` (card PE-12).
10. **Delivery [design choice].** Track PE, cards PE-01 to PE-13, in the
    [R2 backlog](../r2-delivery/README.md#pe-portable-rust-decision-engine-r2-free).
    PE-01 is a design card the owner approves. No PE implementation card
    starts before PE-01 and
    [BYOM-01](../r2-delivery/tasks/BYOM-01-custom-model-verification-architecture.md)
    close.

Rejected:

- **Porting the whole product now.** The app, the extension and the site
  plugins integrate one browser; the owner limited the change to
  `unpolar-inference`.
- **Rust before the talk.** It would break ADR-0055's single goal and move
  the baseline that section 34 measures on llama.cpp.
- **A binary per OS version.** It multiplies builds and digests without a
  link-time reason; feature detection at run time covers the differences.
- **Loading model-specific code at run time** (dynamic libraries, or a
  WebAssembly module per model). A model would become executable code,
  which App Review 2.5.2 forbids
  ([section 36.2](../36-custom-model-verification-and-import.md#362-hard-qualification-criteria-unpolar-performance-unpolar-inference-unpolar)),
  and admission could no longer be decided from data.
- **Profiles that may widen.** A later layer could raise a product cap;
  REQ-USER-MODELS allows no producer, fork or report to widen admission.
- **C, C++, Zig, Swift, OCaml or Haskell for the portable engine.** The
  reasons are in
  [section 37.2](../37-portable-inference-engine.md#372-why-rust).
- **Making only llama.cpp's build portable.** llama.cpp already runs on
  many platforms, but the owner chose an engine whose types, limits and
  readout the project owns. llama.cpp stays as the reference build and the
  shipped engine until a profile's default switches, so nothing is lost.

## Consequences

- ADR-0037: the inference repository holds Swift and Rust. DecisionKit is
  the Swift facade over two runtimes, and `contract/` gains target layers
  and generated capability manifests.
- Section 20 gains gate ENG-01, first required in R2 with stage I. FMT-01,
  LINT-01, TYPE-01, PURE-01, TEST-01, PROP-01, MUT-01, LIC-01 and OSS-01
  apply to the Rust workspace through Cargo tools
  ([section 20.8](../20-enforcement.md#208-the-inference-repository)).
- Section 34.6 is unchanged; G1's results are inputs to track PE.
- Section 36: the capability manifest and `admit` are the engine half of
  the generalized admission, and BYOM-01 aligns the two.
- The R1 profiles keep their names and values.
- Cost: a second engine is maintained beside llama.cpp until the owner
  retires one of them.

## Verification

Gate ENG-01 and the existing PERF-01, PERF-08, PERF-11, MODEL-05,
MODEL-08, DEC-03, BUDGET-03 and REL-02 in
[section 20](../20-enforcement.md#203-gate-catalog). Specification:
[section 37](../37-portable-inference-engine.md). Delivery: track PE of
the R2 backlog. This repository runs none of these checks.
