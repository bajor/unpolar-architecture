# R2 and R3: Performance research, Rust engine decision, Apple optimizations, and BYOM

**Updated 2027-01-01 UTC ([ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).**
Post-R1 delivery consists of **exactly two releases** — **R2** and **R3** (no
releases exist after R3). Every release is 100% free and open source
(Apache-2.0) and targets **iOS/iPadOS and macOS Safari only**.

- **R2 — Performance research (immediately after R1 `065` and `065a`; reports,
  library docs, and doc-verification skills only — zero product or engine
  runtime code changes):**
  reuses `O01`–`O04` and `O13` (diagnostic measurement only) under
  `docs/optimization-delivery/tasks/`, adds
  [`R2-01`](tasks/R2-01-open-source-inference-engines-review.md) (review of
  `github.com/bajor/open-source-inference-engines` for `pico-t`, iOS CPU, and
  macOS Metal), adds
  [`R2-03`](tasks/R2-03-plimsoll-library-docs-and-verification-skills.md)
  (deep-dive visual standalone library documentation for `plimsoll`, the
  `optimizations/<NN>-<id>/` folder + meaningful metrics catalog + 5 monochrome
  global SVG charts, and four pre-push verification skills
  `verify-optimization-metrics` / `OPT-METRICS-01`, `verify-optimization-docs`
  / `DOCS-OPT-01`, `verify-docs-code-sync` / `DOCS-SYNC-01`, and
  `verify-docs-visual-and-clarity` / `DOCS-VISUAL-01`), and closes on owner-approved
  [`R2-02`](tasks/R2-02-performance-research-report.md) (`owner_gate: true`:
  ranked optimization areas by expected gain, cost, risk, and `homelab`
  testability, plus an evidence-backed recommendation on whether to build a
  Rust engine). Governed by
  [`r2-delivery-contract.yaml`](../specs/r2-delivery-contract.yaml) and
  [`HANDOFF.md`](HANDOFF.md).
- **R3 — Decision and optimizations (after `R2-02` is owner-approved):**
  1. **Decision & backlog reconciliation (`R3-DEC-01`, `R3-DEC-02`):**
     `R3-DEC-01` (`owner_gate: true`) decides from `R2-02` whether to write a
     Rust engine (**YES**) or optimize `llama.cpp` with upstreamable patches
     (**NO**), recording the decision in a new ADR (rescinding `ADR-0075`'s
     pre-committed Rust engine requirement). `R3-DEC-02` reconciles all R3
     cards, REQs, gates, and docs for the chosen branch.
  2. **Deferred Rust cards until `R3-DEC-01`:** all existing `ENG-*` (`ENG-01`..
     `ENG-06`, `ENG-02a`, `ENG-04b`, `ENG-04c`, `ENG-05b`, `ENG-CLI-01`..`03`)
     and engine `FV-01`..`FV-03` cards stay **without body edits** as
     `Deferred` behind `R3-DEC-02`, alongside R3 engine/quality infrastructure
     (`PERF-R2-01`, `POL-R2-01`, `CI-R2-01`, `DEAD-R2-01`, `BMB-R2-01`,
     `ARCH-SYNC-R2-01`, `PERF-R2-02`, `CLASS-R2-01`, `OPT-GUARD-R2-01`,
     `RULESET-R2-01`, `DEV-REACH-R2-01`, `REL-R2-01`).
  3. **R2-ranked optimization experiments (`O05`–`O08`, `O10`, `O11`,
     conditional Rust `O12a`–`O12d`/`O12`, `O14`, `O15`):** one change at a
     time, pre-run prediction, rejected results kept, `MODEL-05 <= 0.01`
     preserved, screened on `homelab` (`AMD Ryzen 5 2600X x86_64`) and adopted
     **only** after physical Apple (`floor-mobile` / `floor-mac`) measurement,
     feeding the June 2027 Data Science Summit (DSS) talk.
  4. **BYOM & optional Core ML ANE after optimizations (`O15`):** custom dense
     model import (`BYOM-01`..`BYOM-07`, `077`, `077-bdd`, `FV-04`), optional
     Core ML ANE (`ANE-01`), and Safari recheck (`BMB-R5-01`) realize the
     primitives guiding principle without blocking the June 2027 DSS talk.
     (Imported site documents `080`–`082a` already shipped in R1 per
     [ADR-0098](../adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md).)

**Withdrawn completely by [ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md):**
- Former **R4** cross-platform Windows/Linux/Android Chrome & Firefox (`R4-01`..`R4-08`).
- Former **R6** open model tuning & CUDA (`ENG-R6-01`, `L0-01`..`L0-09`, `L1-01`..`L1-05`, `D-01`..`D-03`, plus `066b`..`066j`, `078d` in `docs/r1-delivery/tasks/`).
- Former **R7** opt-in local pair collection, AI attribution & personal fine-tuning (`R7-01`..`R7-07`).
- Former **R8** optional paid automated training & security (`R8-01`..`R8-05`, `R8-SEC-01`..`R8-SEC-07`).
- Former **R3** catalog-after-Rust factory (`R3-00a`, `R3-00b`, `R3-01`..`R3-08`, superseded by `R2-01` + `R2-02` + R3 `O*`) and `O09`.
- Previously withdrawn: `COL-01`..`COL-03`, `P2-01` (`ADR-0081`), `DTI-01`..`DTI-03` (`ADR-0083`), `SITE-R5-01` (`ADR-0098`).

## How to execute

Apply the R1 [agent protocol](../r1-delivery/agent-protocol.md), with these
rules:

1. **R2 starts only after R1 `065` and `065a` are `Done`.** R2 obeys
   `no_runtime_code_changes: true` in
   [`docs/specs/r2-delivery-contract.yaml`](../specs/r2-delivery-contract.yaml)
   (reports, measurement records, standalone `plimsoll` library docs, and
   verification skills only — zero changes to product or engine runtime code).
   Track progress in [`docs/r2-delivery/HANDOFF.md`](HANDOFF.md) under
   [`docs/specs/r2-delivery-contract.yaml`](../specs/r2-delivery-contract.yaml).
2. **R3 starts only after `R2-02` is owner-approved.** `R3-DEC-01` stops at the
   owner's decision (recorded in a new ADR); `R3-DEC-02` then reconciles the
   backlog for **YES** (Rust) or **NO** (`llama.cpp` upstreamable patches).
3. **`homelab` vs Apple hardware:** run correctness, parity, allocation audits,
   and CPU microbenchmarks on `homelab` (`linux-opt-host`, Ryzen 5 2600X
   `x86_64` `AVX2`/`FMA`), treating `homelab` latency/memory strictly as a
   hypothesis. Adopt optimizations **only** after physical Apple device
   measurement (`floor-mobile` / `floor-mac`).
4. **No BYOM implementation starts before `O15` and `BYOM-01` close.** BYOM
   and `ANE-01` never block the June 2027 DSS talk.

## Trail grouping

| Trail | Release | Tasks | Target repository |
|---|---|---|---|
| `R2-RES` | R2 | `R2-01` (OSIE review), `R2-03` (`plimsoll` library docs + `DOCS-OPT-01`/`DOCS-SYNC-01` skills), `R2-02` (final research report, owner gate) | `unpolar-architecture`, `unpolar-inference` |
| `O` (R2) | R2 | `O01`, `O02`, `O03`, `O04`, `O13` (measurement/diagnostic only) | `github.com/bajor/unpolar-inference` |
| `R3-DEC` | R3 | `R3-DEC-01` (Rust vs `llama.cpp` owner gate), `R3-DEC-02` (backlog reconciliation) | `github.com/bajor/unpolar-architecture` |
| `R2` (ops in R3) | R3 | Common: `PERF-R2-01`, `POL-R2-01`, `CI-R2-01`, `DEAD-R2-01`, `BMB-R2-01`; Conditional Rust: `ARCH-SYNC-R2-01`, `PERF-R2-02`, `OPT-GUARD-R2-01`, `RULESET-R2-01`, `DEV-REACH-R2-01` | `unpolar`, `unpolar-inference`, `unpolar-architecture` |
| `ENG` | R3 (conditional on `R3-DEC-01 = YES`) | `ENG-01`, `ENG-02`, `ENG-02a`, `ENG-03`, `ENG-04`, `ENG-04b`, `ENG-04c`, `ENG-05`, `ENG-05b`, `ENG-06`, `ENG-CLI-01`..`03` | `unpolar-inference`, `unpolar` |
| `FV` (engine) | R3 (conditional on `R3-DEC-01 = YES`) | `FV-01`, `FV-02`, `FV-03`, `CLASS-R2-01` | `github.com/bajor/unpolar-inference` |
| `O` (R3) | R3 | `O05`–`O08`, `O10`, `O11`, conditional Rust `O12a`–`O12d`/`O12`, `O14`, `O15` | `unpolar-inference`, `unpolar` |
| `R2-REL` | R3 (conditional on `R3-DEC-01 = YES`) | `REL-R2-01` (Rust cutover closure, owner gate) | `github.com/bajor/unpolar` |
| `BYOM` / `ANE` / `FV` | R3 (post-`O15`) | `BYOM-01`..`BYOM-07`, `077`, `077-bdd`, `FV-04`, `ANE-01`, `BMB-R5-01` | `unpolar-architecture`, `unpolar-inference`, `unpolar` |

## Ordered tasks

```text
Legend: --> must merge before.

R2 (Performance research -- reports, library docs & skills; zero runtime code):
[065] (R1 released) -> [065a] (R1 baseline) + [078a]
   |
   +--> [O01 B0] --+--> [O02 profile] --> [O03 bounds] --+
   |               +--> [O04 memory] --------------------+
   |               +--> [O13 cold vs warm (diag only)] --+
   +--> [R2-01 OSIE review] -----------------------------+
   +--> [R2-03 plimsoll docs + DOCS-OPT/SYNC skills] ----+
                                                         v
                                               [R2-02 final report] (owner)
                                                         |
R3 (Decision and optimizations):                         v
                                               [R3-DEC-01 Rust?]    (owner)
                                                         |
                                                         v
                                               [R3-DEC-02 reconcile]
                                                         |
   Common R3 start gates & experiments:                  |
   +--> [PERF-R2-01] [POL-R2-01] [CI-R2-01] [DEAD-R2-01] [BMB-R2-01]
   +--> [O05] [O06 -> O07 -> O10] [O08] [O11]
   |
   Conditional on R3-DEC-01 = YES (Deferred without body edits until decision):
   +--> [ARCH-SYNC-R2-01] [ENG-06]
   +--> [ENG-01] -> [FV-01] -> [ENG-02] -> [ENG-02a] -> [FV-02]
                                              |            |
                                          [ENG-03]     [ENG-04]
                                              \          /
                                               [ENG-04b] -> [ENG-04c]
        [PERF-R2-02] -> [FV-03] & [DEV-REACH-R2-01] -> [CLASS-R2-01]
        -> [ENG-05] -> [ENG-05b] & [O12a..O12d -> O12]
        -> [OPT-GUARD-R2-01] -> [RULESET-R2-01]
        Dev CLI (non-blocking): [ENG-CLI-01] -> [ENG-CLI-02] -> [ENG-CLI-03]
   |
   Final DSS talk evidence:
   +--> [O14 user view] --> [O15 final run] --> [REL-R2-01 (if YES)]
                                  |
   R3 post-optimization BYOM & ANE (never blocks June 2027 DSS talk):
   +--> [BYOM-01] (owner, <- [O15]) -> [BYOM-02] -> [BYOM-03] -> [BYOM-04]
                                          |                        (<- [077])
                                      [BYOM-06]                    | -> [FV-04]
                                          \                        /
                                           +--> [BYOM-05] & [BYOM-07]
                                  --> [ANE-01] (owner) & [BMB-R5-01]
```

## R2 — Performance research and `plimsoll` library docs (zero runtime code changes)

- [O01 Record `B0-078` and fit the cost model on `floor-mobile`](../optimization-delivery/tasks/O01-baseline-and-cost-model.md)
- [O02 Profile where the time of one item goes](../optimization-delivery/tasks/O02-time-profile.md)
- [O03 Decide what bounds each part: compute, memory traffic or overhead](../optimization-delivery/tasks/O03-bound-analysis.md)
- [O04 Account for the peak in the real handler, step by step](../optimization-delivery/tasks/O04-memory-by-step.md)
- [O13 Diagnose fresh vs warm handler cost (measurement only)](../optimization-delivery/tasks/O13-fresh-and-warm.md)
- [R2-01 Review `open-source-inference-engines` for `pico-t`, iOS CPU, and macOS Metal](tasks/R2-01-open-source-inference-engines-review.md)
- [R2-03 Comprehensive `plimsoll` library documentation and pre-push docs/optimization verification skills (`DOCS-OPT-01`, `DOCS-SYNC-01`)](tasks/R2-03-plimsoll-library-docs-and-verification-skills.md)
- [R2-02 Final R2 performance research report: ranked optimization areas and Rust engine recommendation](tasks/R2-02-performance-research-report.md) **(owner gate)**

## R3 — Decision and backlog reconciliation

- [R3-DEC-01 Owner decision gate: build a Rust engine or optimize `llama.cpp`](tasks/R3-DEC-01-rust-engine-decision-gate.md) **(owner gate)**
- [R3-DEC-02 Post-decision backlog, REQ, gate, and documentation reconciliation](tasks/R3-DEC-02-post-decision-backlog-reconciliation.md)

## R3 — Start gates and operational checks

Common across both `R3-DEC-01` branches:
- [PERF-R2-01 Enforce merge-blocking performance regressions in `PERF-09` and `perf-check`](tasks/PERF-R2-01-blocking-regression-gate.md) **(owner gate)**
- [POL-R2-01 Re-enable manual maintainer approval on GitHub Environment `protected-paths`](tasks/POL-R2-01-reenable-protected-paths-manual-approval.md) **(owner gate)**
- [CI-R2-01 Restore mandatory `macos-26` CI checks (`check-swift` and `check-apple`) in GitHub Actions](tasks/CI-R2-01-restore-mandatory-macos-ci-checks.md) **(owner gate)**
- [DEAD-R2-01 Find and remove dead code with a `verify-dead-code` skill](tasks/DEAD-R2-01-dead-code-verification-skill.md)
- [BMB-R2-01 Check Bombadil's Safari support and plan its tests where they fit](tasks/BMB-R2-01-bombadil-safari-check-and-test-plan.md)

Conditional on `R3-DEC-01 = YES` (Rust engine; withdrawn in `R3-DEC-02` if **NO**):
- [ARCH-SYNC-R2-01 Add `verify-engine-arch-sync` skill synchronizing engine architecture to `unpolar-performance`](tasks/ARCH-SYNC-R2-01-engine-architecture-sync-skill.md)
- [PERF-R2-02 Engine configuration matrix, device pool and `engine-perf-matrix` skill (`PERF-13`)](tasks/PERF-R2-02-engine-configuration-performance-matrix.md) **(owner gate)**
- [OPT-GUARD-R2-01 Autonomous performance hill-climbing guardrails (`OPT-GUARD-01`)](tasks/OPT-GUARD-R2-01-autonomous-perf-hillclimbing-guardrails.md)
- [RULESET-R2-01 Configure GitHub Branch Rulesets for `OPT-GUARD-01` and Linux cgroups v2](tasks/RULESET-R2-01-opt-guard-branch-rulesets-and-linux-cgroups.md) **(owner gate)**
- [DEV-REACH-R2-01 Cross-host physical device reachability preflight gate (`DEV-REACH-01`)](tasks/DEV-REACH-R2-01-cross-host-device-reachability-preflight.md)
- [REL-R2-01 Engine cutover release sign-off and closure](tasks/REL-R2-01-r2-release-signoff-and-cutover-closure.md) **(owner gate)**

## R3 — Deferred Rust engine & formal verification cards (blocked by `R3-DEC-01`/`R3-DEC-02`)

Body text preserved unchanged as `Deferred` until `R3-DEC-01` decides **YES**
(refresh) or **NO** (withdraw in `R3-DEC-02`):

- [ENG-01 Physical iOS Safari Extension memory spike for Rust `staticlib` and Single Vocab Ownership](tasks/ENG-01-ios-rust-staticlib-and-tokenizer-memory-spike.md) **(owner gate)**
- [ENG-02 Shared Rust core workspace, declarative build configurator and `BUILD-01` checks](tasks/ENG-02-rust-core-and-declarative-build-configurator.md)
- [ENG-02a Pragmatic Rust type-level design and typestates in `unpolar-core` and `unpolar-admission`](tasks/ENG-02a-rust-type-level-design-and-typestates.md)
- [ENG-03 Independent selectable Rust tokenizer (`tok-bpe-bytelevel`), Single Vocab Ownership and 3-tier deterministic checks (`TOK-02`)](tasks/ENG-03-independent-tokenizer-and-deterministic-checks.md)
- [ENG-04 GGUF v3 `mmap` loader, `unpolar-ggml-runtime`, Apple backend adapters, threadpool/QoS, and Linux portability check](tasks/ENG-04-pluggable-backend-adapters-apple-and-cuda.md)
- [ENG-04b Qwen3.5 hybrid forward graph, 2-slot GDN+KV state layout, sliced `lm_head`, `GraphProvider`, `DebugTap`, `TelemetrySink`, and raw-logit parity](tasks/ENG-04b-qwen35-hybrid-graph-and-sliced-lm-head.md)
- [ENG-04c Layer-by-layer `DebugTap` tensor parity verification before engine switchover](tasks/ENG-04c-debug-tap-layer-by-layer-parity-verification.md)
- [ENG-CLI-01 Dev CLI (`unpolar-dev`): toolchain `doctor`, synthetic `gen-fixture`, zero-weight `inspect-gguf`, and Static Arena `plan-arena`](tasks/ENG-CLI-01-dev-cli-doctor-fixtures-gguf-and-arena-planner.md)
- [ENG-CLI-02 Dev CLI (`unpolar-dev`): `.uvocab` v1 inspector, interactive tokenizer tracer / HF-diff, and EN+PL `prompt-fit` debugger](tasks/ENG-CLI-02-dev-cli-uvocab-tokenizer-tracer-and-prompt-fit.md)
- [ENG-CLI-03 Dev CLI (`unpolar-dev`): `ggml` graph & placement inspector (`inspect-graph`), pure-Rust `eval`, 7-phase `profile`, and standalone `debug-tap-diff`](tasks/ENG-CLI-03-dev-cli-graph-inspector-eval-profiler-and-debug-tap-diff.md)
- [ENG-05 Replace `llama.cpp` with the project's own Rust engine on existing kernels](tasks/ENG-05-replace-llama-cpp-with-the-rust-engine.md) **(owner gate)**
- [ENG-05b Product cutover in `unpolar`: MAJOR `DecisionKit` bump, `BasalRuntime` removal, macOS XPC & `.uvocab` v1 provisioning](tasks/ENG-05b-unpolar-rust-engine-cutover-and-uvocab.md) **(owner gate)**
- [ENG-06 Engine release holds no `llama.cpp` (`REL-01` fixture)](tasks/ENG-06-r2-release-holds-no-llama-cpp.md)
- [FV-01 Pin formal verification skills, `formal/hardware-tcb.yaml` schema, and `FORM-02` CI wiring](tasks/FV-01-formal-verification-adr-tcb-schema-and-skills.md)
- [FV-02 Static Arena `verify_plan`, `unpolar-arena`, `TrackingSystemAlloc` (`0 B` hot path), and `FORM-02` Kani/Miri for FFI and Arena](tasks/FV-02-static-arena-verify-plan-zero-alloc-and-ffi-kani.md)
- [FV-03 `.uvocab` v1 `Kani`/`Miri`/`cargo-fuzz`, `EngineSessionIsolation.tla`, blocking `TCB-01`, and `verify-engine-formal` skill](tasks/FV-03-uvocab-kani-fuzz-dti-tla-tcb01-and-engine-skill.md)
- [CLASS-R2-01 Formal same-model engine classification parity gate (`CLASS-01`) and `verify-engine-classification` skill](tasks/CLASS-R2-01-formal-engine-classification-parity-skill-and-gate.md)

## R3 — Optimization experiments (`docs/optimization-delivery/tasks/`)

- [O05 Choose the thread count and try a persistent thread pool](../optimization-delivery/tasks/O05-threads-and-pool.md)
- [O06 Find which ARM instructions the iOS build may use](../optimization-delivery/tasks/O06-arm-target.md)
- [O07 Compare an int8 product with dequantize-and-SGEMM](../optimization-delivery/tasks/O07-int8-matmul.md)
- [O08 Measure the Gated DeltaNet prefill paths on the CPU](../optimization-delivery/tasks/O08-gated-deltanet-path.md)
- [O10 Spend freed memory: larger micro-batch vs longer state](../optimization-delivery/tasks/O10-spend-the-margin.md)
- [O11 State and KV cache precision inside the drift budget](../optimization-delivery/tasks/O11-state-precision.md)
- [O12a ARM ISA (`O06`), `ggml-blas` scratch elimination (`O07`), and `n_ubatch` reinvestment on Rust engine (conditional on `R3-DEC-01 = YES`)](../optimization-delivery/tasks/O12a-arm-isa-and-blas-scratch-elimination.md)
- [O12b Data-driven `BucketedGraphCacheProvider` (conditional on `R3-DEC-01 = YES`)](../optimization-delivery/tasks/O12b-bucketed-graph-cache-provider.md)
- [O12c 37-token `SystemPrefix3Slot` on `macos-decision` only (conditional on `R3-DEC-01 = YES`)](../optimization-delivery/tasks/O12c-macos-system-prefix-3slot.md)
- [O12d Rust cold-start warmup and bounded prefetch (conditional on `R3-DEC-01 = YES`)](../optimization-delivery/tasks/O12d-rust-cold-start-warmup-and-prefetch.md)
- [O12 Consolidated Rust-engine optimization integration (conditional on `R3-DEC-01 = YES`)](../optimization-delivery/tasks/O12-branch-work.md)
- [O14 Measure what the user sees: arrival rate, latency budget, energy, and the Mac](../optimization-delivery/tasks/O14-user-view.md)
- [O15 Final Apple device comparison against `B0-R1-065a` for the June 2027 DSS talk](../optimization-delivery/tasks/O15-final-run.md)

## R3 — Post-optimization BYOM and Core ML ANE (after `O15`, non-blocking for DSS talk)

Realizes the primitives guiding principle after optimization work closes
(`O15`). Imported site documents (`080`–`082a`) already live in R1
([ADR-0098](../adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)).

- [BYOM-01 Complete and approve the custom-model verification and import architecture](tasks/BYOM-01-custom-model-verification-architecture.md) **(owner gate)**
- [BYOM-02 Generalized non-basal decision contract, static validator and `decisions qualify` CLI](tasks/BYOM-02-generalized-decision-contract-and-cli.md)
- [BYOM-03 Isolated crash-safe on-device qualification probe](tasks/BYOM-03-on-device-qualification-probe.md)
- [BYOM-04 Custom model import UX, provenance disclosure, filter fit check and atomic rollback](tasks/BYOM-04-custom-model-import-ui-and-rollback.md) (builds on [077](../r1-delivery/tasks/077-model-import-and-rollback.md))
- [BYOM-05 Floor-device qualification of reference non-basal custom models and negative suites](tasks/BYOM-05-qualify-reference-non-basal-models.md)
- [BYOM-06 Dense-only admission: refuse mixture-of-experts (MoE) models](tasks/BYOM-06-dense-only-admission.md)
- [BYOM-07 Models UI: "Copy AI instructions to create your own model" button and URL freshness check (`URL-01`)](tasks/BYOM-07-models-ui-copy-ai-instructions-and-url-check.md)
- [FV-04 Product TLA+ state machines (`ByomJetsamProbe`, `ModelActivationRollback`) and `verify-product-formal` skill](tasks/FV-04-product-tla-jetsam-probe-activation-sync-and-skill.md)
- [ANE-01 Core ML / ANE (`MLState`) fallback backend](tasks/ANE-01-coreml-ane-mlstate-backend.md) **(owner gate)**
- [BMB-R5-01 Check Bombadil's Safari support again](tasks/BMB-R5-01-bombadil-safari-recheck-and-test-plan.md)

## Withdrawn cards (historical archive)

<a id="dti-deterministic-free-inference"></a>
<a id="one-pass-of-the-loop"></a>
<a id="why-the-first-loops-publish-runs-not-releases"></a>

All cards below carry `status: Withdrawn` and no active card depends on them:
- **ADR-0101 (2027-01-01):** `R3-00a`, `R3-00b`, `R3-01`..`R3-08` (former catalog-after-Rust factory), `R4-01`..`R4-08` (non-Apple Chrome/Firefox/Windows/Linux/Android), `ENG-R6-01` (Windows/Linux CUDA), `L0-01`..`L0-09`, `L1-01`..`L1-05`, `D-01`..`D-03` (open model tuning), `R7-01`..`R7-07` (local pair collection & personal fine-tuning), `R8-01`..`R8-05` & `R8-SEC-01`..`R8-SEC-07` (paid automated training), `O09` (former pre-decided Gate G1).
- **ADR-0098 (2026-12-30):** `SITE-R5-01` (folded into R1 `081`).
- **ADR-0083 (2026-12-24):** `DTI-01`..`DTI-03` (deterministic inference).
- **ADR-0081 (2026-12-21):** `COL-01`..`COL-03`, `P2-01` (legacy collection and Premium).
