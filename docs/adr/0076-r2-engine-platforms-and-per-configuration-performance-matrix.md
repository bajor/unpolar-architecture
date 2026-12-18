---
type: ADR
status: Proposed
amends: "0074 (records why the engine is modular: native builds for other platforms and many device classes; adds the per-configuration performance matrix and gate PERF-13), PERF-R2-01 decision 5 (per-configuration regression tracking moves to card PERF-R2-02)"
---
# ADR-0076: The R2 engine is modular so it can be built natively for other platforms, and every configuration is guarded against regressions on the device pool

## Context

**[user requirement, 2026-12-18 UTC]** The owner stated why the R2 engine
is modular: the engine may later run on platforms other than Apple's, such
as Windows and Android, on many devices with different specifications, and
each platform should get a native build tuned to it. The owner also asked
for performance tests on the pool of devices the project has, with a list
of the supported device configurations, and for a verification skill that,
after a change, tests every configuration of every platform and checks that
no configuration got slower.

Facts:

1. [ADR-0074](0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
   builds each target from a profile of
   [`engine-build-config.example.yaml`](../specs/engine-build-config.example.yaml)
   (`ios-decision`, `macos-decision`, `macos-cpu-ref`, `windows-cuda`,
   `linux-cuda`), and records its reasons as multi-model BYOM, the
   tokenizer and kernel scope. It does not record platform portability as
   the reason **[verified in this repository]**.
2. ADR-0074 decision 6 and card
   [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md)
   item 5 ask that each `(profile × backend × tokenizer)` configuration be
   tracked against its own baseline, but no gate enforces it, no card owns
   the list of configurations, and no skill runs them
   **[verified in this repository]**.
3. The project's device pool is the floor iPad (iPad Air M3, required), the
   floor iPhone (iPhone Air, optional) and the floor Mac (MacBook Air M4
   16 GB, required) of [section 29.5](../29-device-performance.md#295-device-coverage),
   plus rented RunPod GPU pods ([ADR-0050](0050-runpod-training-and-device-tests.md)).
   The pool holds no Windows machine, no Android device and no owned
   NVIDIA GPU **[verified in this repository]**.
4. The standard GitHub-hosted runners that build the CUDA profiles
   (`windows-latest`, `ubuntu-latest`) have no GPU, so they measure nothing
   about CUDA performance **[assumption: GPU runners are a separate class
   the project does not use]**.

## Decision

1. **Why the engine is modular [user requirement].** The engine is built
   so it can run on platforms beyond Apple's (Windows, Android, Linux) and
   on many device classes with different CPUs, GPUs and memory. Each
   platform and device class gets a native build from its own profile:
   its target triple, backend adapters, CPU features or GPU architectures,
   tokenizer engines and memory envelope. The `#![no_std]` core
   (`unpolar-core`, `unpolar-admission`) holds no platform code, so a new
   platform adds a profile, at most a backend adapter over an existing
   kernel library ([ADR-0075](0075-r2-before-the-talk-and-one-rust-engine.md)
   decision 3), and its devices in the pool; it never changes the core.
2. **Portability is a constraint of R2, not R2 scope [design choice].** R2
   ships the Apple app only (iOS, iPadOS, macOS). No Windows or Android
   product, profile or device purchase is part of R2. How one profile
   covers several device classes of one platform (one native build per
   class, or ggml's runtime choice among CPU variants) is decided when that
   platform is added, from measurements on its devices
   **[assumption: ggml's runtime CPU variant selection fits; unmeasured]**.
3. **The configuration matrix and the device pool [user requirement].**
   [`engine-perf-matrix.example.yaml`](../specs/engine-perf-matrix.example.yaml)
   lists the device pool and every supported engine configuration: one
   profile, backend, tokenizer engine, model and device. It is the one
   home of that list; [section 29.5](../29-device-performance.md#295-device-coverage)
   stays the home of each device's identity. Each configuration is
   `required` (a run must exist), optional (a run counts when it exists)
   or `build-only` (no device in the pool, so only `BUILD-01` applies).
   Example: `windows-cuda` is `build-only` until a Windows machine with an
   NVIDIA GPU joins the pool.
4. **No configuration may regress: gate PERF-13 [user requirement].** Every
   change in `github.com/bajor/unpolar-inference` that touches the engine
   (the Rust workspace, an adapter, the ggml pin, the tokenizer, the build
   configurator or a profile) runs every configuration of the matrix whose
   device is in the pool, and compares each with its own baseline only: the
   last passing `main` record of the same profile, backend, tokenizer,
   model, device and, on a GPU, GPU type. The change fails when any measured
   configuration breaks its absolute budget or exceeds `max_regression_pct`
   of [`budgets.example.yaml`](../specs/budgets.example.yaml) in latency,
   model load or peak memory, or exceeds the MODEL-05 tolerance; when a
   required configuration has no run; or when a configuration is compared
   with another configuration's baseline. A slower configuration is never
   averaged away by faster ones. A `build-only` or unrun optional
   configuration is reported as "not measured", never as passing.
5. **The `engine-perf-matrix` skill [user requirement].** The inference
   repository holds a local skill, `engine-perf-matrix`, that runs gate
   PERF-13 before pushing an engine change: it decides scope, builds every
   profile, runs every configuration on its device, compares each with its
   baseline and reports one row per configuration. Its draft is
   [`agents/unpolar-inference/.agents/skills/engine-perf-matrix/SKILL.md`](../../agents/unpolar-inference/.agents/skills/engine-perf-matrix/SKILL.md);
   card [PERF-R2-02](../r2-delivery/tasks/PERF-R2-02-engine-configuration-performance-matrix.md)
   qualifies it, together with the matrix and the `cargo xtask perf-matrix`
   commands. The device-lab workflow runs the same commands on `main`,
   `perf/*`, `bump/*`, nightly and release.
6. **Rented GPUs [design choice].** A CUDA configuration on a RunPod pod is
   optional until the owner approves a standing GPU-hour budget for it
   ([ADR-0050](0050-runpod-training-and-device-tests.md)); the agent never
   starts a pod without one. Its baseline is keyed by GPU type, so a run on
   another GPU type starts a new baseline instead of being compared.

Rejected:

- **One performance number per platform.** It hides a slower configuration
  behind a faster one on the same platform (for example, a tokenizer change
  that slows `ios-decision` while `macos-decision` gets faster).
- **Measuring only the floor devices.** The CUDA profiles would ship
  unmeasured with no record saying so.
- **Simulating missing platforms on hosted runners.** A run without the
  target's hardware measures nothing about it.
- **Adding Windows or Android products to R2.** It enlarges R2 before the
  talk ([ADR-0075](0075-r2-before-the-talk-and-one-rust-engine.md)); the
  owner asked for the engine to be ready for them, not to ship them.

## Consequences

- [Section 20.3](../20-enforcement.md#203-gate-catalog) adds gate PERF-13
  (R2 only); [section 29.5.1](../29-device-performance.md#2951-r2-engine-configurations-and-the-device-pool)
  states the matrix rules; [section 21.5](../21-skills.md#215-application-specific-skills-monorepo-only)
  lists the skill.
- The [R2 backlog](../r2-delivery/README.md) adds card PERF-R2-02 after
  ENG-04 and PERF-R2-01; ENG-05 waits for it, so llama.cpp is replaced only
  with every configuration measured. ENG-04 and ANE-01 add their
  configurations to the matrix. PERF-R2-01 keeps the product's PERF-09 and
  `perf-check`; its item 5 moves to PERF-R2-02.
- `github.com/bajor/unpolar-performance` reports one row per configuration
  (PERF-12, HIST-01), and shows `build-only` configurations as not measured.
- **Risk [assumption].** A platform without a device in the pool ships its
  profile unmeasured; adding the platform as a product requires its devices
  in the pool first ([section 18](../18-risks-and-unknowns.md)).
- **Risk [assumption].** Running every configuration on every engine change
  costs device-lab time; the cost is unmeasured until PERF-R2-02 runs.

## Verification

`verify-unpolar-architecture` on this repository; PERF-R2-02's acceptance:
a seeded slowdown in one configuration fails PERF-13 while every other
configuration passes, a missing required run fails, and a `build-only`
configuration is reported as not measured.
