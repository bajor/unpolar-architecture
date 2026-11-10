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
                                     decision: runtime path and device floor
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
| [2/8] Static gates and Buildkite | CMT-01, SIZE-01, DEP-01, GEN-01, HYG-01 via shared plugin tag; `pipeline.yml`, `gen-steps`, generated `steps.yml`, policy gate with block step; Buildkite pipeline connected to Entire | A comment, a 1,001-line file and a stale `steps.yml` each fail locally and in Buildkite; a `.buildkite/` change leaves the build blocked |
| [3/8] Apple skeleton | `Package.swift`; Xcode project with iOS, iPadOS and macOS app plus Safari Web Extension; Swift 6 strict settings, warnings as errors, SwiftLint; one empty `Domain` target with a property test using the qualified library (section 27) | A warning fails the build; a `Date()` call in `Domain` fails PURE-01; simulator test runs in Buildkite `macos` queue |
| [4/8] Perf harness and Phase 0 | `perf/` engine benchmark and scroll-session harness; device-lab agent; candidate model and runtime measured on the matrix (section 25.3) | Results recorded; `perf/budgets.yaml` filled; ADR-0021 accepted by a human with the floor and capability key; seeded slowdown fails PERF-01 |
| [5/8] Web extension and contracts | pnpm workspace; strict `tsconfig`; ESLint config; vitest and fast-check; `shared/contracts` golden fixtures with Swift and TypeScript round-trip tests | A fixture field rename fails CON-01 on both sides; an inline `eslint-disable` fails |
| [6/8] Skills | `skills.lock.json`; `make skills-sync`; SKL-01; harness links; local `verify-unpolar` and `add-feature-module` skeletons | Editing a vendored skill fails; a fresh Claude Code session lists the skills |
| [7/8] Harness hooks | Claude Code `PreToolUse` deny list and `Stop` hook; Codex, Pi and OpenCode equivalents where supported | `git commit --no-verify` is denied; the agent cannot stop with a failing check |
| [8/8] Traceability and mutation | TRACE-01 over the REQ table; TINV-01; Stryker incremental and mutmut on changed files; muter qualification for Swift | An untested REQ ID fails; a removed test blocks; a surviving mutant in a changed domain file fails |

## 25.3 Phase 0: feasibility measurement

Answer before any feature PR merges:

1. Does the candidate model, at the chosen quantization, load and classify
   inside the Safari native extension process on each matrix device without
   being terminated? Record peak memory.
2. Per-item latency and model cold-load time per device.
3. Energy and thermal cost of a scroll session, A/B (section 29.3).
4. If question 1 fails: the same measurements for the fallback paths, a smaller
   model, and a JavaScript or WebAssembly runtime inside the extension.
5. Bundle size impact of shipping the model in the app.
6. Which device classes meet all budgets: that is the floor proposal.

Output: `perf/budgets.yaml` values, the selected runtime path, the floor and
App Store capability key, recorded in ADR-0021. If no acceptable path exists,
stop and revise sections 3, 6 and 8 before feature work.

## 25.4 Releases after bootstrap

| Release | Modules | Requirements delivered |
|---|---|---|
| R1 | `model-management` (bundled stock model only), `content-filtering` (small fixed site list), `filter-settings`, `feedback-collection` (local capture and undo) | REQ-AGENCY, REQ-REVEAL-PRECEDENCE, REQ-MINUS-UNDO (local capture), REQ-LOCAL-INFERENCE, REQ-EFFICIENCY, REQ-DEVICE-FLOOR |
| R2 | `device-sync` (CloudKit, export), `model-management` (dataset-tuned model, validated import, rollback) | REQ-MODEL-CHOICE, REQ-MODEL-ATOMIC, REQ-TRANSFER-CONSENT |
| R3 | `local-training` (self-hosted personal training) | REQ-PERSONAL-OPTIN, REQ-SYSTEM-LABELING, REQ-V1-NO-PREMIUM |

**[recommendation]** Start R1 with one site and add sites one at a time, each
with its own fixtures and journeys. Every requirement in section 2 is kept; this
table only orders delivery. User-created topic categories are not scheduled
until a category-membership producer exists (section 7).

## 25.5 Existing shared-infrastructure drafts

The 2026-11-10 drafts in `bajor/tools-configs` (PRs #85, #86, #88 to #92) target
the old skills home. Recommendation: move the four generic Apple skills to
`bajor/skills` as new PRs, then close the `tools-configs` drafts. The
`bajor/buildkite-pipelines` draft PR #15 (request-and-wait verification adapter)
belongs to the replaced trusted-collector design; close it unless a second use
appears. None of these were changed by this review.
