---
type: Architecture View
status: Draft — R2 design, owner approval in PE-01
---
# 37. Portable inference engine (R2)

**[user requirement, 2026-12-15 and 2026-12-16 UTC; design choice where
marked]** From R2 the decision engine in `github.com/bajor/unpolar-inference`
becomes a library written in Rust. It is one engine, configured by a
*target profile* that states the limits of one operating system, browser
host and device class, and its optimizations are chosen inside those
limits. R2 ships it only for Safari on macOS and on iOS/iPadOS. Android,
Windows, Linux and other browsers are designed for, not built. The decision
and its rejected alternatives are in
[ADR-0073](adr/0073-r2-portable-rust-decision-engine.md). The cards are
track [PE](r2-delivery/README.md#pe-portable-rust-decision-engine-r2-free)
of the R2 backlog.

This section is a draft. Card
[PE-01](r2-delivery/tasks/PE-01-portable-engine-architecture-and-guardrails.md)
finishes it, and the owner approves it before any PE implementation card
starts. Nothing here changes R1
([ADR-0055](adr/0055-inference-only-until-dss-2027.md)).

## 37.1 Scope

| Topic | R1 (until the June 2027 talk) | R2 |
|---|---|---|
| Engine | `BasalRuntime` in Swift over llama.cpp `b12110` ([section 30.2](30-inference-placement.md#302-shared-design)) | A Rust engine behind the same `DecisionEngine` protocol; llama.cpp stays as the reference build until the owner retires it |
| The library | DecisionKit, Swift, Apple only | The Rust engine with one C ABI; DecisionKit becomes its Swift facade |
| Shipped targets | Safari on macOS and iOS/iPadOS | The same; no new platform ships in R2 |
| Optimization | The [section 34](34-inference-optimization.md) program on llama.cpp, Gate G1 | Rust kernels per build target, chosen by profile and by CPU features at run time |

**[design choice]** Every limit of
[section 34.1](34-inference-optimization.md#341-the-workload-and-the-limits)
holds for the Rust engine unless the owner changes it.

What stays platform-specific: the app, the Safari extension, the site
plugins, consent, settings and presentation. They integrate a browser and
an operating system; they do not infer. Porting them is a product decision
for a later release **[design choice]**.

**WebExtensions first [user requirement, 2026-12-16 UTC].** Every
browser-facing part assumes the standard WebExtensions API, the extension
API that Chrome, Edge, Firefox and Safari share. R1's extension already is
one: Manifest V3, a nonpersistent background script and
`browser.runtime.sendNativeMessage`
([section 6](06-plugin-architecture.md#official-platform-constraints))
**[verified in this repository]**. So:

1. The engine's requests and results have one host message schema, used
   by every WebExtensions host (37.8; ENG-01).
2. The extension reaches Safari-only APIs from one adapter, so another
   browser replaces that adapter, not the extension **[guidance until a
   product card adds a check]**.
3. A new browser needs a host adapter and its layers (37.10), never a
   second engine API.

Shipping another browser stays the owner's decision; designing for it is
the default.

What the engine is not: a general language-model runtime. unpolar's work
is one batch-1 prefill of an item's state, a copy of that state per
question, and a read of the option codes' logits. Nothing is generated
([section 34.1](34-inference-optimization.md#341-the-workload-and-the-limits)).
The engine has no sampler, no chat loop and no generation API
**[design choice]**. This keeps its surface small enough to verify.

## 37.2 Why Rust

The owner chose Rust on 2026-12-16 **[user requirement]**, after asking
for a low-level language, functional where possible, with a rich type
system. The table records why it fits this engine **[design choice; each
row is an assumption until PE-01 confirms it on the targets]**.

| Need | Rust | Alternatives weighed |
|---|---|---|
| No garbage collector, a predictable peak (130 MB iOS handler cap) | Ownership and explicit allocation | OCaml, Haskell: a collector and a runtime inside the handler's budget |
| Sum types, exhaustive matching, traits with associated types | `enum`, `match`, traits, const generics | C, Zig: no checked sum types; C++: `std::variant` matching is not checked for exhaustiveness |
| Memory safety where model files are untrusted input (BYOM) | Safe by default; `unsafe` confined to marked blocks | C, C++: any line can corrupt memory |
| One code base for iOS, macOS, Android, Windows, Linux and WebAssembly | A compiler target for each; a C ABI out | Swift: Android and Windows are not its first platforms **[assumption]**; Mojo: a young toolchain **[assumption]** |
| Checks an agent cannot skip | Clippy, Miri, Kani, cargo-fuzz, proptest, cargo-mutants, cargo-deny | Similar tools exist for C and C++, but the compiler does not enforce the same rules |

GPU kernels are not Rust: Metal kernels are MSL, and later backends use
their own kernel language (37.8).

## 37.3 Repository layout

**[design choice]** The Rust workspace lives in `engine/` of
`github.com/bajor/unpolar-inference`, beside DecisionKit, `contract/`,
`decisions` and `bench/`
([ADR-0037](adr/0037-inference-repository.md)). The repository stays one
release unit (REL-02).

```text
Legend: A --> B  crate A may depend on crate B.
        [pure]   forbids unsafe code and OS APIs.
        [mech]   unsafe only in documented blocks.
        [shell]  files, threads, clocks, memory probes.

unpolar-inference/
  contract/             profiles, target layers, VERSION (protected)
  engine/               Rust workspace (from PE-02)
    profile   [pure]    target layers, narrowing
    decision-contract
              [pure]    decision contract and model admission rules,
                        one module versioned by contract/VERSION (Q1)
    core      [pure]    types, GGUF reader, tokenizer, graph, readout,
                        Backend trait, CpuRef, StaticPlanner
    cpu       [mech]    aarch64 kernels; later x86-64
    metal     [mech]    macOS GPU backend, MSL kernels
    host      [shell]   mmap, thread pool, memory probe, clock
    ffi       [mech]    the one C ABI every binding uses
  Sources/DecisionKit   Swift facade: DecisionEngine over engine/ffi
  bench/, decisions     device harness and CLI

  ffi --> host --> cpu, metal --> core --> profile
  ffi --> decision-contract --> profile
```

1. `profile`, `decision-contract` and `core` are pure:
   `#![forbid(unsafe_code)]`, and no file,
   network, clock, thread or randomness API. They compile for every target
   the engine names, including `wasm32-unknown-unknown` (PE-13). They are
   the functional core; everything that touches the OS is the shell.
2. Backends implement the `Backend` trait of `core`. A backend never reads
   a profile file; it receives a resolved plan.
3. `ffi` is the only crate that exports a C ABI. Every binding from
   another language sits on it; a host written in Rust uses the crates
   directly (37.8).
4. A new architecture family, quantization or backend is a reviewed engine
   change, never a configuration value (37.7).
5. **[user requirement, 2026-12-16 UTC, Q1]** The decision contract and
   model admission stay apart from the engine itself, in one versioned
   module: the crate `decision-contract` depends on no engine crate, and
   `DecisionContract` and `ModelAdmission` in Swift become facades over it
   with their public API unchanged (PE-15).

## 37.4 Type-level design

**[design choice; the sketches are illustrative, not normative]** The
engine uses the type system so that a wrong combination fails to compile.
The owner's list of Rust features, mapped to this workload:

| Feature | Use in the engine |
|---|---|
| Sealed traits and marker types | Closed sets of element types (`F32`, `F16`, `Q8` for GGUF `Q8_0`, later more) and memory spaces (`Host`, `Mapped`, `GpuShared`, `GpuPrivate`); no other crate can add one |
| Typestate | `Session<Empty>` to `Session<StateReady>` (the item's state prefilled) to one read per question; a GPU pass `Recording` to `Committed` |
| Newtypes, `NonZeroUsize` | `TokenId`, `LayerIdx`, `ByteOffset`, `ElemCount`, `Stride`; units never mix |
| Const generics, `const` assertions, `offset_of!` | Quantization block sizes; a compile-time proof that a Rust argument struct and its MSL twin share one layout |
| Branded lifetimes | Scratch tensors tied to one forward pass cannot escape it |
| Move semantics | A committed pass or a closed model handle cannot be used again |
| `bytemuck` or `zerocopy` with `#[repr(C)]` | Mapped GGUF headers read without `transmute` |
| `Infallible` | The reference interpreter cannot fail; native backends return their own error |
| Checked arithmetic, drop guards | Header math from untrusted files never overflows; scratch and state are released on every early return |

The workload changes three points of the owner's draft:

1. **No decode loop and no sampler.** The draft's `Session<NeedPrefill>`
   to `Session<Decoding>` and its sampling pipeline become a state prefill
   and a read of option-code logits (37.1).
2. **Metal is macOS-only in R2.** iOS builds link no Metal (PERF-08,
   [section 30.2](30-inference-placement.md#302-shared-design)). GPU
   tensors on iOS stay out until a measurement and the owner allow them
   (37.12, Q6).
3. **Memory-space names are backend-neutral**, so a later Android or
   Windows GPU backend reuses the same type axes.

```rust
pub trait Backend {
    type Tensor<D: DType>;
    type Error;
    fn rms_norm(&mut self, x: &Self::Tensor<F32>, w: &Self::Tensor<F32>)
        -> Result<Self::Tensor<F32>, Self::Error>;
    fn matmul_q8(&mut self, w: &Self::Tensor<Q8>, x: &Self::Tensor<F32>)
        -> Result<Self::Tensor<F32>, Self::Error>;
    // gated_delta_net, attention, rope, ...
}
```

An architecture family's forward pass is written once, generic over
`Backend`, and runs through three interpreters:

| Interpreter | Tensor | Error | Purpose |
|---|---|---|---|
| `CpuRef` | owned `f32` buffers | `Infallible` | The oracle every backend is tested against |
| `StaticPlanner` | symbolic slots with byte sizes | `BudgetExceeded` | Predicts a model's memory ledger on a profile before any weight is read (37.7) |
| Native (`cpu`, `metal`, later others) | backend buffers | the backend's error | Production |

## 37.5 Target profiles

**[design choice]** A target profile is the full set of limits the engine
respects on one target. It is data: resolved when the contract is built,
and checked when a model is opened.

It is composed from layers, and each layer may only narrow what the others
allow:

| Layer | Examples | Typical constraints |
|---|---|---|
| Engine defaults | `engine` | Weights mapped read-only, one sequence per prefill, no weight copy |
| OS family | `os/ios`, `os/macos`; later `os/android`, `os/windows` | Backends allowed or forbidden (iOS: no Metal), file mapping rules |
| OS version | `os-version/ios-26.0` | Minimum deployment target, APIs the build may call |
| Host | `host/safari-app-extension`; later `host/native-messaging`, `host/wasm-in-extension` | Process lifetime, static linking, environment variables, helper processes, how the browser reaches the engine |
| Device class | `device/apple-mobile-gaming-tier`, `device/apple-silicon-mac` | Measured kill limit, guaranteed and optional CPU features, GPU, the floor device that measures it |
| Product | `product/unpolar` | Handler peak cap, artifact cap, latency budget, questions per item, determinism policy |

Narrowing is a lattice meet: a cap takes the minimum, an allowed set the
intersection, a forbidden set the union, a required feature the union. The
meet is commutative, associative and idempotent. So the order of the
layers does not matter, and adding a layer never widens admission
(REQ-USER-MODELS: no producer, fork or report widens admission). PE-03
proves these properties with property tests (ENG-01).

```yaml
# Illustrative only. Values stay in contract/profiles.yaml until PE-03.
layers:
  os/ios:
    backends_forbidden: [metal]        # PERF-08: 74-76 MB fixed charge
  host/safari-app-extension:
    linking: static
    environment_variables: forbidden
    helper_processes: forbidden
  device/apple-mobile-gaming-tier:
    floor_device: floor-mobile
    kill_limit: {value: 180 MiB, cites: M-2026-11-11}
    cpu_features_required: [neon]
    cpu_features_optional: [dotprod, i8mm]   # [assumption] until PE-01
  product/unpolar:
    peak_handler_footprint_mb: 130
    model_artifact_mb: 600
    item_latency_p95_ms: 5000
    questions_per_item: 3
profiles:
  ios-decision: [engine, os/ios, os-version/ios-26.0,
                 host/safari-app-extension,
                 device/apple-mobile-gaming-tier, product/unpolar]
```

1. The R1 profile names `ios-decision` and `macos-decision` stay, because
   the product and the training repository read them. PE-03 resolves both
   from layers and must reproduce the current `contract/profiles.yaml`
   values exactly, so the migration changes no number.
2. Every value cites a measurement record or an owner's design choice
   (BUDGET-03). Raising a cap or adding a target is the owner's decision
   and a contract change (MODEL-08).
3. The product layer holds caps the product owns
   ([section 29.3](29-device-performance.md#293-budgets-and-hard-caps),
   [ADR-0037](adr/0037-inference-repository.md) decision 6). Where it is
   stored is open (37.12, Q5).

## 37.6 One binary per build target

**[design choice]** The engine is compiled once per *build target*: a
Rust target triple, a minimum OS version and the backends linked in. Every
OS version above the minimum runs the same binary. Differences inside one
build target are chosen at run time:

- CPU features. Kernels for `dotprod`, `i8mm` or `sme` are compiled in and
  chosen by feature detection, because some admitted devices lack some
  features
  ([section 34.5](34-inference-optimization.md#345-leads), lead 2).
- GPU capabilities. A backend queries the device (for Metal, its GPU
  family) and refuses to start below the profile's minimum.

A separate binary is needed only when something must be absent at link
time, or the ABI differs:

| Build target | Rust triple | Minimum OS | Linked backends | Package | R2 |
|---|---|---|---|---|---|
| `ios-device` | `aarch64-apple-ios` | 26.0 | cpu | XCFramework slice | Ships |
| `ios-simulator` | `aarch64-apple-ios-sim` | 26.0 | cpu | XCFramework slice | Tests only |
| `macos` | `aarch64-apple-darwin` | 26.0 | cpu, metal | XCFramework slice | Ships |
| `macos-cpu-reference` | `aarch64-apple-darwin` | 26.0 | cpu | Test binary | Reference (PERF-01) |
| `android` | `aarch64-linux-android` | Owner decides | cpu; later vulkan | `.so` in an AAR | Outline |
| `windows` | `x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc` | Owner decides | cpu; later a GPU backend | Native messaging host `.exe` | Outline |
| `linux` | `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu` | Owner decides | cpu | Native messaging host | Outline |
| `web` | `wasm32-unknown-unknown` | None | WebAssembly SIMD; later WebGPU | `.wasm` inside the extension | Outline |

iOS and macOS are separate builds because iOS must link no Metal
(PERF-08), not because their OS versions differ. The minimum OS 26.0 is
the deployment target of REQ-DEVICE-FLOOR. Each shipped binary's SHA-256
is recorded in its profile, as the llama.cpp slices are today
([section 30.2](30-inference-placement.md#302-shared-design)).

## 37.7 Which models the engine admits

**[design choice]** "Model-agnostic" means: any model whose architecture
family and operators the engine implements, whose quantization it
supports, whose predicted and measured costs fit the target profile, and
which follows a declarative decision contract
([section 36](36-custom-model-verification-and-import.md)). It does not
mean arbitrary code. A model is data and never executable (App Review
2.5.2,
[section 36.2](36-custom-model-verification-and-import.md#362-hard-qualification-criteria-unpolar-performance-unpolar-inference-unpolar)).

Admission is a pure function of three inputs:

```text
Legend: --> is an input to.  [admit] is a pure function; it fails closed.

model manifest -----------+  architecture family, tensor shapes and
(model file and release)  |  quantization, vocabulary, decision contract
                          v
capability manifest --> [admit] --> admitted plan, or a refusal
(generated by the build)  ^         that names the rule and the number
                          |         (plan: predicted ledger, kernels,
target profile -----------+         context length)
(resolved layers, 37.5)      caps, allowed families, quantizations,
                             backends
```

1. **Model manifest.** Read from the GGUF metadata and the release
   manifest: architecture family, layer counts, tensor shapes and
   quantizations, vocabulary size, the context it needs, the decision
   contract and its option codes.
2. **Capability manifest.** Generated by each build from what it compiled:
   the architecture families (a closed `enum`), operators, quantizations
   and linked backends. It is generated, never hand-edited, so it cannot
   claim what the binary lacks.
3. **Target profile.** The resolved limits of 37.5 and the profile's own
   allow-lists: families, quantizations, and the largest parameter count,
   vocabulary and context.

`admit` runs `StaticPlanner` over the model's graph to predict the memory
ledger (mapped weights, vocabulary, KV cache, recurrent state, scratch,
outputs) and refuses before any weight is read when a prediction exceeds a
cap. A model that passes is then measured by the on-device qualification
probe of
[BYOM-03](r2-delivery/tasks/BYOM-03-on-device-qualification-probe.md).
The measurement decides; the prediction only refuses early.

Adding a family, for example another transformer layout, is an engine
change: a graph builder, `CpuRef` parity, fixtures and a `contract/VERSION`
raise. It reaches devices only in a new release (REL-02).

**Checking a model before using it [user requirement, 2026-12-16 UTC].**
An agent or a user who wants to know whether a model will run asks the
engine, not a document. The skill of card PE-14 takes a GGUF file and a
profile, runs `admit` with the build's capability manifest, and prints the
admitted plan or the refusal with its rule and number; an optional second
step runs the device probe. The inference repository's README names it.

The seven criteria classes of section 36.2 map onto these inputs: memory
and file size onto the profile and the planner, format and load mode onto
the capability manifest, context and decision semantics onto the model
manifest, and latency and determinism onto the device probe.

## 37.8 Bindings and hosts

**[design choice; the browser facts are assumptions until PE-01 checks
them]** A host written in another language reaches the engine through
the one C ABI of `engine/ffi`; a host written in Rust, such as a desktop
native messaging host or the WebAssembly build, uses the crates directly.
The ABI is coarse: open a model with a profile, prefill an
item's state, read the option probabilities for one question, cancel,
close, and report statistics. Each host adds a thin adapter:

| Host | Who calls the engine | Adapter | When |
|---|---|---|---|
| Safari on iOS/iPadOS and macOS | The Swift extension handler, through DecisionKit | A Swift wrapper over the C ABI: a `DecisionEngine` named `RustRuntime` | R2 |
| Chrome, Edge and Firefox on desktop | The browser starts a native messaging host process **[assumption]** | None: the host is a Rust executable that reads length-prefixed JSON on stdin; TypeScript types for its messages are generated from one schema | Outline |
| Android | An Android app; Firefox for Android extensions have no native messaging **[assumption]** | Kotlin over JNI when an app hosts the engine; otherwise the WebAssembly build | Outline |
| A browser without a native host | The extension's own script or worker | `wasm-bindgen` with generated TypeScript declarations | Outline |

Every host speaks one host message schema: the engine's request and
result types, generated from the Rust types and committed under
`contract/` (PE-09; ENG-01 checks that the two agree). The Safari handler
forwards these messages from `browser.runtime.sendNativeMessage`; a native
messaging host would read the same messages on stdin; the WebAssembly
build would take them as JavaScript objects. This is how the
WebExtensions-first rule of 37.1 reaches the engine.

So R2 needs one binding, Swift. TypeScript appears only as generated
message types or WebAssembly declarations. Java is not needed, because
Kotlin covers an Android app. C# is not needed, because the Windows host
is a Rust executable.

R1 rejected inference inside the extension's script on iOS
([ADR-0037](adr/0037-inference-repository.md), rejected alternatives): the
iOS background is not persistent, a script engine keeps the whole model in
its own memory, and the GPU paths were slower than the CPU on the floor
iPad. A `host/wasm-in-extension` layer measures those limits before any
profile uses it.

Kernel languages: Rust `std::arch` for CPU kernels, MSL for Metal; later
WGSL for WebGPU, SPIR-V for Vulkan and HLSL for Direct3D 12. Whether one
portable GPU path replaces per-platform kernels is open (37.12, Q3).

## 37.9 Guardrails for AI agents

**[design choice; rules 9, 11, 12 and 13: user requirement, 2026-12-16
UTC]** Agents write most of this engine, and every engine PR waits for
the owner's approval (rule 13). These rules make a wrong change fail to
build or fail a gate before the owner reads it. Each rule is its own card
(the table after the list), and all of them merge before the first
implementation card. PE-02 writes the rules into the inference
repository's `AGENTS.md`. Gate ENG-01 enforces the mechanical ones
([section 20.3](20-enforcement.md#eng-01-portable-engine-r2)); the gate
that holds each rule is named after it.

1. **Nothing before approval.** No Rust crate, Cargo manifest or Rust
   toolchain file enters the inference repository before PE-01 and BYOM-01
   close **[guidance; POL-01 protects the files once PE-02 adds them]**.
2. **Crate tiers.** `profile` and `core` are `#![forbid(unsafe_code)]` and
   pure. `unsafe` appears only in `cpu`, `metal`, `host` and `ffi`, one
   operation per block, each block with a `// SAFETY:` comment that states
   its invariant (ENG-01, PURE-01).
3. **Workspace lints, denied.** `unsafe_op_in_unsafe_fn`, and the Clippy
   lints `undocumented_unsafe_blocks`, `multiple_unsafe_ops_per_block`,
   `unwrap_used`, `expect_used`, `panic`, `indexing_slicing`,
   `cast_possible_truncation`, `cast_sign_loss` and `cast_possible_wrap`.
   No `#[allow]`, `#[expect]` or `#[ignore]` is added (LINT-01).
4. **Closed vocabularies.** Element types, memory spaces, architecture
   families, quantizations and backends are sealed traits or `enum`s.
   Adding a member is a contract change that raises `contract/VERSION`
   (MODEL-08), never a configuration value.
5. **No number without a record.** Every value in a layer cites a
   measurement record or an owner's design choice (BUDGET-03). Layers only
   narrow (37.5, ENG-01). An agent never raises a cap, adds a target or
   relaxes a gate; it prepares the evidence and stops.
6. **Tests by change type (ENG-01, PROP-01, MODEL-05):**

   | Change | Required evidence |
   |---|---|
   | Parser or header math | A `cargo-fuzz` corpus, Kani proofs for overflow and bounds, Miri |
   | Kernel or backend | Differential property tests against `CpuRef` over odd shapes; golden readouts within MODEL-05 of the reference build |
   | Profile or layer | The narrowing properties; the R1 profiles resolve to their recorded values |
   | FFI | Layout assertions on every exported struct; Swift tests through DecisionKit |
   | Item path | Zero heap allocations per item after warm-up (a counting allocator) |
   | Performance | A prediction before the run and a before-and-after record (34.4) |

7. **Banned (ENG-01, LIC-01, OSS-01).** `transmute`, `static mut`, loading
   code at run time, build scripts that download, configuration through
   environment variables in engine crates, a dependency that fails
   `cargo-deny` or the license register, and editing a golden file to make
   a test pass.
8. **Determinism by construction (DEC-03).** Fixed reduction order, fixed
   chunk boundaries and no thread split that depends on timing, so the
   Rust engine passes [section 35](35-deterministic-inference.md) without
   rework.
9. **An entry for every merge (HIST-01, PERF-12).** Every merge to
   `main` leaves one entry in `github.com/bajor/unpolar-performance`
   (PE-12). An engine merge records M1 to M3
   ([section 34.2](34-inference-optimization.md#342-metrics)) and the peak
   for its parent and for itself on the floor devices; any other merge
   records that no engine path changed, with no number.
10. **Report what was not verified (ENG-02).** A check that could not run
    is named in the handoff and never reported as passing.
11. **Never weaken a guardrail; a check catches it (ENG-02).** No agent
    raises a cap, widens a layer, silences or removes a lint, ignores or
    deletes a test, edits a golden file or relaxes a gate to get green.
    The `verify-engine-guardrails` skill diffs every change against its
    merge base, runs before every push and in the merge workflow, and
    fails on each of these patterns.
12. **No performance regression on a required configuration (ENG-03).**
    Each required configuration (a shipped profile on its floor device)
    has performance tests that pass before the merge. No metric gets worse
    than the merge base by more than that configuration's measured noise
    band, not even to add a model, a target or a feature.
13. **The owner approves (POL-02, REL-03).** Every engine PR waits on a
    protected environment until the owner approves that run, and so does
    every published version
    ([ADR-0074](adr/0074-owner-approval-of-decisions-engine-changes-and-releases.md)).
    An agent opens the PR, reports its checks and stops.

**[user requirement, 2026-12-16 UTC]** One card per rule, all before
implementation:

| Rule | Card | Gate |
|---|---|---|
| 1. Nothing before approval | The task graph (PE-01, BYOM-01) and PEG-01 | POL-01, POL-02 |
| 2. Crate tiers | PEG-02 | ENG-01, PURE-01 |
| 3. Workspace lints | PEG-03 | LINT-01, ENG-01 |
| 4. Closed vocabularies | PEG-04 | MODEL-08 |
| 5. No number without a record | PEG-05 | BUDGET-03, ENG-01 |
| 6. Tests by change type | PEG-06 | ENG-01, PROP-01 |
| 7. Banned constructs | PEG-07 | ENG-01, LIC-01, OSS-01 |
| 8. Determinism | PEG-08 | DEC-03 |
| 9. An entry for every merge | PE-12 | HIST-01, PERF-12 |
| 10, 11. Report and never weaken | PEG-09 | ENG-02 |
| 12. No performance regression | PEG-10 | ENG-03 |
| 13. The owner approves | PEG-01 | POL-02, REL-03 |

The first implementation cards, PE-03 and PE-04, depend on PEG-01, PEG-09
and PEG-10, which depend on the others, so no engine code lands before
every guardrail holds.

## 37.10 Adding an OS or a browser

**[design choice]** The procedure for a new target after R2:

| Step | Who | Action | Result | Fails when |
|---|---|---|---|---|
| 1 | Owner | Decides to add the target and names its floor device | A scope decision | None |
| 2 | Agent | Measures the host's limits on the floor device: kill limit, process lifetime, threads, file mapping, GPU | A measurement record | A limit cannot be measured |
| 3 | Agent | Adds the OS, version, host and device layers, each value citing step 2 | A resolved profile | A layer widens a product cap, or a value has no record |
| 4 | Agent | Adds the build target: triple, minimum OS, backends | A binary and its digest | The build links a forbidden backend |
| 5 | Agent | Generates the capability manifest and runs `CpuRef` parity and the differential tests on the target | Passing tests on the target's runner or device | Any parity failure |
| 6 | Agent | Adds the host adapter (37.8) | The browser reaches the engine | The adapter needs a widened layer |
| 7 | Agent, then owner | Qualifies a default model on the floor device: PERF-11, MODEL-05, DEC-03 | The owner's approval | Any gate fails |
| 8 | Release | An inference repository release with an asset per build target (REL-02) | Consumers can pin it | REL-02 fails |

Acceptance: the resolved profile is in `contract/`, every gate of step 7
passes on the floor device, and the owner approved the target.

## 37.11 Migration from llama.cpp

**[design choice]**

```text
Legend: | v  then. Each phase closes before the next starts.

R1 (until June 2027)   llama.cpp b12110 only; section 34; Gate G1
  |
  v
PE-01, PE-02           design, empty workspace, the agents' rulebook
  |
  v
PEG-01 to PEG-10,      one card per guardrail, the performance baseline
PE-12                  and owner approval; no engine code
  |
  v
PE-03 to PE-08, PE-13, Rust engine in bench/ and decisions check only;
PE-15
  |                    parity with the llama.cpp reference build
  v
PE-09 to PE-11, PE-14  ships behind DecisionEngine as a second runtime;
  |                    the owner switches each profile's default after
  |                    qualification
  v
Later (outline)        the owner retires llama.cpp from shipped slices;
                       it may stay as a test reference
```

1. **Replace step by step, not in one rewrite.** Both runtimes sit behind
   `DecisionEngine`
   ([ADR-0037](adr/0037-inference-repository.md) decision 4). The
   contract's `runtime` field chooses one per profile, and the product
   switches by moving its pin.
2. **Section 34 and Gate G1 are unchanged.** G1's profile, its adopted
   patches and any Branch B prototype are inputs to track PE and its
   baseline
   ([section 34.6](34-inference-optimization.md#346-gate-g1-patch-llamacpp-or-write-an-engine)).
3. **Determinism.** If
   [DTI-02](r2-delivery/tasks/DTI-02-deterministic-engine.md) lands on
   llama.cpp first, the Rust engine still passes DEC-03 before it becomes
   a default (PE-11).
4. **Section 36.** The capability manifest and `admit` (PE-07) are the
   engine half of
   [BYOM-02](r2-delivery/tasks/BYOM-02-generalized-decision-contract-and-cli.md)'s
   generalized decision contract. BYOM-01 decides how the two align.

## 37.12 Open questions

PE-01 records the owner's answer to each still open. The proposed default is a
**[design choice]**, not a decision.

| # | Question | Proposed default |
|---|---|---|
| Q1 | Do `DecisionContract` and `ModelAdmission` move to Rust (one implementation for every platform, Swift reaches them through the binding) or stay in Swift until a second platform needs them? | **Answered by the owner, 2026-12-16 UTC:** separate from the engine itself, in one versioned module: the crate `decision-contract` (37.3 rule 5, PE-15) |
| Q2 | Binding generator: uniffi, or `cbindgen` with a hand-written Swift wrapper? | `cbindgen` and a hand-written wrapper, the smaller dependency |
| Q3 | macOS GPU: native MSL kernels, or one portable path such as `wgpu` with WGSL? | Native MSL; a portable path is measured when a second GPU platform arrives |
| Q4 | Weight formats: GGUF only, or also safetensors? | GGUF only, as in R1 |
| Q5 | Where is the product layer of a profile stored: a pinned copy in the inference repository, or composed in the product? | Composed in the product; the inference repository holds engine-owned layers only |
| Q6 | May a minimal Metal path on iOS be measured? The 74 to 76 MB charge was measured with llama.cpp's Metal backend ([M-2026-11-24](measurements/2026-11-24-decision-runtime-spike/index.md)); a smaller library is unmeasured **[assumption]** | No; PERF-08 stays until a measurement and the owner change it |
| Q7 | If G1 chooses Branch B, is its prototype written in C or in Rust? | C, as section 34.6 states |
| Q8 | Is `core` `no_std` with `alloc`? | `std`; `no_std` only if a target needs it |
| Q9 | Which non-Apple target comes first after R2? | None scheduled |
| Q12 | How wide is each required configuration's noise band for ENG-03? | The run-to-run spread PE-12 measures on each floor device; no number until measured |

## 37.13 Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Two engines are maintained while both ship | R2 work is slower | Phased replacement; the owner retires llama.cpp once the Rust engine is the default on both profiles |
| Hand-written kernels are slower than llama.cpp's | No speed gain | The adoption rule of 34.4: a default switches only when M1 or M2 improves and nothing regresses |
| Parity drifts where llama.cpp treats an architecture specially (Gated DeltaNet) | MODEL-05 failures | `CpuRef` first, golden readouts against the reference build, one layer at a time |
| Portability stays untested until a second platform ships | Apple assumptions leak into `core` | PE-13 builds and tests the pure crates on a non-Apple target in CI |
| An agent widens a limit to pass a gate | An unqualified model is admitted | Narrow-only layers, protected `contract/**`, caps changed by the owner only, and the guardrail diff check (ENG-02) |
| Owner approval of every engine PR and version slows delivery | Fewer merges per week | Small cards, gates green before the owner reads, one approval per pushed commit (ADR-0074) |

## 37.14 Acceptance of this design

PE-01 closes when:

1. The owner has answered Q2 to Q9 and Q12 (Q1 is answered), and the
   answers are recorded here and in ADR-0073.
2. Section 36 and this section agree on the admission inputs (BYOM-01).
3. Every PE and PEG card fits one change in one repository, every rule of
   37.9 has its card, and the R2 task graph has no cycle.
4. `verify-unpolar-architecture` passes on the final tree.
