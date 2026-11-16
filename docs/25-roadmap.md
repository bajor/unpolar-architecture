---
type: Plan
status: Proposed
---
# 25. Bootstrap roadmap

**[design choice]** Build the smallest set of gates that makes agent work safe,
measure the one risk that can invalidate the architecture, then build features.
Each PR below is one Entire trail change in `et/unpolar/unpolar`, readable in
under 15 minutes, numbered by merge order. Nothing here is implemented yet.

## 25.1 Order

```text
Legend: --> must merge before.

[1/8 skeleton] --> [2/8 static gates + Buildkite] --> [3/8 Apple skeleton]
                                                           |
                                                           v
                                              [4/8 perf harness + Phase 0]
                                                           |
                                    decision: profile models and caps
                                                           |
                                                           v
[5/8 web extension + contracts] --> [6/8 skills] --> [7/8 harness hooks]
                                                           |
                                                           v
                                            [8/8 traceability + mutation]
                                                           |
                                                           v
                                                   R1 feature work
```

## 25.2 PRs

| PR | Scope | Acceptance (each needs a seeded failure that the new gate catches) |
|---|---|---|
| [1/8] Skeleton | Create `et/unpolar/unpolar`; import this repository into `docs/architecture/`; root `AGENTS.md`, `CLAUDE.md`; `Makefile`; empty `modules.yaml`; `tools/repo` with `affected`, `impact`, `changed-files`, ownership check and tests; `.githooks` installed by `make bootstrap` | An unowned file fails `make check-fast`; `make impact` explains a selection; archive `unpolar-architecture` with a pointer |
| [2/8] Static gates and Buildkite | CMT-01, SIZE-01, DEP-01, GEN-01, HYG-01 via shared plugin tag; MODEL-01, PERF-03, PERF-04, PERF-05, BUDGET-03 with `perf/budgets.yaml` caps and `perf/memory-ledger.yaml`; `pipeline.yml`, `gen-steps`, generated `steps.yml`, policy gate with block step; Buildkite pipeline connected to Entire | A comment, a 1,001-line file and a stale `steps.yml` each fail locally and in Buildkite; a `.buildkite/` change leaves the build blocked |
| [3/8] Apple skeleton | `Package.swift`; Xcode project with iOS, iPadOS and macOS app plus Safari Web Extension; Swift 6 strict settings, warnings as errors, SwiftLint; one empty `Domain` target with a property test using the qualified library (section 27) | A warning fails the build; a `Date()` call in `Domain` fails PURE-01; simulator test runs in Buildkite `macos` queue |
| [4/8] Perf harness and Phase 0 | `perf/` engine benchmark, scroll-session harness and handler probe; device-lab agent; `make perf-engine`, `perf-scroll`, `perf-sustained`, `handler-probe`, `check-artifact`, `artifact-load-delta`; nightly, release and model-artifact pipelines and the `device-perf`, `handler-limit-probe` and `model-artifact-check` skills from their drafts; candidate model and runtime measured on the matrix (section 25.3) | Probe v2 and model loads recorded; `perf/budgets.yaml` (every `request_budget` value citing its record) and ledger filled with measurements; ADR-0022 and ADR-0023 accepted by a human; seeded slowdown fails PERF-01; a model one byte over the cap fails MODEL-01 |
| [5/8] Web extension and contracts | pnpm workspace; strict `tsconfig`; ESLint config; vitest and fast-check; `shared/contracts` golden fixtures with Swift and TypeScript round-trip tests; `tools/repo gen-sites` for the site catalog and manifest entries; `tools/repo check-extension` (WASM-01); a recorded simulator and device check of the five Safari assumptions in section 6 (popup on iOS, `permissions.contains`, optional host permissions, `visibilitychange` on return to Safari, persistent registered content scripts) | A fixture field rename fails CON-01 on both sides; an inline `eslint-disable` fails; `<all_urls>` in the manifest fails SITE-01; a `.wasm` file or `wasm-unsafe-eval` in the extension fails WASM-01 |
| [6/8] Skills | `skills.lock.json`; `make skills-sync`; SKL-01; harness links; local `verify-unpolar` and `add-feature-module` skeletons; `perf-check` from its draft | Editing a vendored skill fails; a fresh Claude Code session lists the skills |
| [7/8] Harness hooks | Claude Code `PreToolUse` deny list and `Stop` hook; Codex, Pi and OpenCode equivalents where supported | `git commit --no-verify` is denied; the agent cannot stop with a failing check |
| [8/8] Traceability and mutation | TRACE-01 over the REQ table; TINV-01; Stryker incremental and mutmut on changed files; muter qualification for Swift | An untested REQ ID fails; a removed test blocks; a surviving mutant in a changed domain file fails |

## 25.3 Phase 0: feasibility measurement

Answer before any feature PR merges. The inference questions are owned by
[section 30.9](30-inference-placement.md#309-measurements-and-decisions-still-needed).
**Status 2026-11-11:** [M-2026-11-11](measurements/2026-11-11-extension-model-load/index.md)
measured the real limit, mapped against copied weights, Core ML compute units
and pico in the handler on the three floor devices, and set the caps and the
runtime envelope (sections 29.3 and 30.2). Still open: iPhone and Mac
follow-up runs, energy, real tokenized text and quality. In addition:

1. Energy and thermal cost of a scroll session, A/B (section 29.7).
2. Bundle size of the one encoder artifact with both batch shapes, and of
   pico if bundled.
3. A TestFlight build with `iphone-performance-gaming-tier` installs on the
   floor iPad (section 29.5).
4. **The request-budget spike** ([section 30.10.5](30-inference-placement.md#30105-the-spike-measure-first-then-set-numbers)):
   last-token pooling with a LoRA adapter, wrapper tokens, latency by sequence
   count and request length, memory, bytes per token and the decision of every
   `request_budget` value. It runs before the Mac profile or any feature that
   depends on a request length, and it is a release blocker for the Mac model.
5. **The iOS tokenizer measurement** ([section 30.11.5](30-inference-placement.md#30115-ios-tokenizer-measurement-r1-independent-of-wasm)):
   library, footprint, token parity and no network access. It is a release
   blocker for the iOS model.
6. **The WebAssembly spike** ([section 30.11.4](30-inference-placement.md#3011-webassembly-evaluated-not-adopted-in-r1)),
   only if the owner schedules it. It blocks no release; until it is recorded
   and adopted, WASM-01 keeps WebAssembly out of the extension.

Output: `perf/budgets.yaml` (caps, envelope, budgets) and
`perf/memory-ledger.yaml` from measurements under the section 29.8 protocol,
the confirmed profile models and runtimes (ADR-0022), and caps confirmed or
lowered (ADR-0023).

## 25.4 Releases after bootstrap

| Release | Modules | Requirements delivered |
|---|---|---|
| R1 | `model-management` (bundled profile models), `consent` (the agreement and its record), `content-filtering` (site plugins `x`, then `youtube`), `filter-settings` (including per-site on/off in the popup and the app), `feedback-collection` (local capture with on-device redaction, undo, and the Collected data screen with removal and statistics), `local-training` (`scrub` and `derive`, run by the project to produce the bundled iOS model from stock pico) | REQ-AGENCY, REQ-REVEAL-PRECEDENCE, REQ-MINUS-UNDO (local capture), REQ-LOCAL-INFERENCE, REQ-EFFICIENCY, REQ-REQUEST-BUDGET, REQ-DEVICE-FLOOR, REQ-ONE-TRAINING, REQ-COMMERCIAL-USE, REQ-FREE, REQ-OPEN-SOURCE, REQ-PII-REDACTION, REQ-NO-COLLECTION, REQ-SENSITIVE-BY-DEFAULT, REQ-INFORMED-CONSENT, REQ-DATA-VISIBILITY, REQ-SITE-CHOICE |
| R2 | `device-sync` (CloudKit, export with preview), `model-management` (dataset-tuned model, validated import of user models, rollback), `local-training` (public training framework with `scrub`, `train`, `derive`, `check` and `package`, and the app's guide to it, section 8.11) | REQ-MODEL-CHOICE, REQ-MODEL-ATOMIC, REQ-TRANSFER-CONSENT, REQ-USER-MODELS |
| R3 | `local-training` (self-hosted personal training: `cluster` names the user's collected rows as categories with the local naming LLM, section 8.8; the app's guide adds the step) | REQ-PERSONAL-OPTIN, REQ-SYSTEM-LABELING |
| Premium | Closed Premium service and in-app package in `et/unpolar/unpolar-premium`: managed fine-tuning and derivation of the user's models. Starts only after R1 to R3 are complete | REQ-PREMIUM-SAME-TOOLS; built under REQ-FREE, REQ-OPEN-SOURCE, REQ-TRANSFER-CONSENT and REQ-INFORMED-CONSENT |

**[user requirement, 2026-11-12]** R1 focuses on the apps and on collecting
data legally: on-device redaction before storage (section 31.2) and consent
before first use (section 31.5). Premium comes only after R1 to R3.

**[recommendation]** Start R1 with the `x` plugin and the per-site switches,
then add `youtube`, and later sites one at a time, each with its own fixtures
and journeys ([section 6](06-plugin-architecture.md#site-plugins)). The switches
ship with the first plugin, so adding a site never changes the settings model.
Every requirement in section 2 is kept; this
table only orders delivery. User-created topic categories are not scheduled
until a category-membership producer exists (section 7).

## 25.5 Existing shared-infrastructure drafts

The 2026-11-10 drafts in `bajor/tools-configs` (PRs #85, #86, #88 to #92) target
the old skills home. Recommendation: move the four generic Apple skills to
`bajor/skills` as new PRs, then close the `tools-configs` drafts. The
`bajor/buildkite-pipelines` draft PR #15 (request-and-wait verification adapter)
belongs to the replaced trusted-collector design; close it unless a second use
appears. None of these were changed by this review.
