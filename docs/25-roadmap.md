---
type: Plan
status: Proposed
---
# 25. Bootstrap roadmap

**[design choice]** Build the gates needed for each release before its features.
Each PR below is one Entire trail change in `et/unpolar/unpolar`, readable in
under 15 minutes, numbered by merge order. Nothing here is implemented yet.

**[user requirement, 2026-12-06]** Until the owner's talk at Data Science
Summit AI Edition in June 2027, R1 is inference only and the
[optimization program](34-inference-optimization.md) follows it; collection,
imported sites, model import, iCloud sync, export and training wait for R2,
the release after the talk ([ADR-0055](adr/0055-inference-only-until-dss-2027.md)).
The bootstrap rows below that serve only collection, in [2/8] and [4/8], are
deferred with their backlog cards.

## 25.1 Order

```text
Legend: --> must merge before.

[1/8 skeleton] --> [2/8 static gates + Buildkite] --> [3/8 Apple skeleton]
                                                           |
                                                           v
                                              [4/8 collection perf baseline]
                                                           |
                                                           v
[5/8 web extension + contracts] --> [6/8 skills] --> [7/8 harness hooks]
                                                           |
                                                           v
                                            [8/8 traceability + mutation]
                                                           |
                                                           v
           R1 inference --> optimization program (34) --> talk, June 2027
                                                           |
                                                           v
         after the talk: collection, imports, sync; R2 export, training
```

## 25.2 PRs

The [R1 agent backlog](r1-delivery/README.md) proposes review-sized tasks within
these bootstrap areas and through the R1 release. It is a delivery plan, not
evidence that a prerequisite is resolved. Its first group sets up the monorepo,
the verification workflow and the delivery pipelines; the R1 contract gaps are
reconciled next, before feature implementation. Its suffixed prerequisite cards
include isolated Safari fixture access and R1 pre-publication performance
comparison. The
performance rule is owned by [section 29.8.1](29-device-performance.md#2981-r1-pre-publication-regression-check).
The backlog's cards are the authoritative decomposition of this work: where a
row below disagrees with a card, the card governs, and a PR label below names
a bootstrap area, not a separate unit of work.

The [R2 agent backlog](r2-delivery/README.md) plans the training framework
as loops, from one run end to end to runs on a schedule. Its first loops
publish runs, not releases, because `measure` waits for the constants study
(8.9).

| PR | Scope | Acceptance (each needs a seeded failure that the new gate catches) |
|---|---|---|
| [1/8] Skeleton | Create `et/unpolar/unpolar`; import this repository into `docs/architecture/`; root `AGENTS.md`, `CLAUDE.md`; `Makefile`; empty `modules.yaml`; `tools/repo` with `affected`, `impact`, `changed-files`, ownership check and tests; `.githooks` installed by `make bootstrap` | An unowned file fails `make check-fast`; `make impact` explains a selection; archiving `unpolar-architecture` needs the owner's separate authorization, which task 005 and the backlog do not grant |
| [2/8] Static gates and Buildkite | CMT-01, SIZE-01, DEP-01, GEN-01, HYG-01 via shared plugin tag; collection PERF-03, PERF-04, PERF-05 and BUDGET-04; `pipeline.yml`, `gen-steps`, generated `steps.yml`, protected release scope and policy gate; Buildkite connected to Entire | A comment, a 1,001-line file and stale steps fail; R1 cannot select export or training dependencies; a `.buildkite/` change leaves the build blocked |
| [3/8] Apple skeleton | `Package.swift`; Xcode project with iOS, iPadOS and macOS app plus Safari Web Extension; Swift 6 strict settings, warnings as errors, SwiftLint; one empty `Domain` target with a property test using the qualified library (section 27) | A warning fails the build; a `Date()` call in `Domain` fails PURE-01; simulator test runs in Buildkite `macos` queue |
| [4/8] Collection performance baseline | Device-lab agent, capture tokenizer/window, redaction and storage benchmarks, Safari scroll and battery harness; R1 nightly and release checks | Measure collection memory, latency, responsiveness and energy on the floor devices; close BUDGET-04, PRIV-01 and applicable collection PERF gates. This baseline needs no model asset or inference runtime; inference baselines come with group I of the [R1 backlog](r1-delivery/README.md) |
| [5/8] Web extension and contracts | pnpm workspace; strict `tsconfig`; ESLint config; vitest and fast-check; `shared/contracts` golden fixtures with Swift and TypeScript round-trip tests; `tools/repo gen-sites` for the site catalog and manifest entries; a recorded simulator and device check of the five Safari assumptions in section 6 (popup on iOS, `permissions.contains`, optional host permissions, `visibilitychange` on return to Safari, persistent registered content scripts), owned by backlog cards 020a and 023 | A fixture field rename fails CON-01 on both sides; an inline `eslint-disable` fails; `<all_urls>` in the manifest fails SITE-01 |
| [6/8] Skills | `skills.lock.json`; `make skills-sync`; SKL-01; harness links; local `verify-unpolar` and `add-feature-module` skeletons; R1 `perf-check` adapted and qualified in task P09, which absorbed task 026b, not copied unchanged from the full-V1 draft | Editing a vendored skill fails; a fresh session discovers the skills; R1 performance qualification rejects missing/degraded physical evidence |
| [7/8] Harness hooks | Claude Code `PreToolUse` deny list and `Stop` hook; Codex, OpenCode and Antigravity CLI equivalents where supported | `git commit --no-verify` is denied; the agent cannot stop with a failing check |
| [8/8] Traceability and mutation | TRACE-01 over the REQ table; TINV-01; Stryker incremental and mutmut on changed files; muter qualification for Swift | An untested REQ ID fails; a removed test blocks; a surviving mutant in a changed domain file fails |

## 25.3 Phase 0: feasibility measurement

**[design choice]** R1 measures and verifies its state window, lifecycle and
store eligibility before it ships, including the floor-iPad TestFlight install
in section 29.5; the collection path and redaction wait with collection
([ADR-0055](adr/0055-inference-only-until-dss-2027.md)). Since
[ADR-0034](adr/0034-inference-ships-in-r1.md) the inference work below blocks
R1 as well, because inference ships in it. The inference questions are owned by
[section 30.9](30-inference-placement.md#309-measurements-and-decisions-still-needed).
**Status 2026-11-11:** [M-2026-11-11](measurements/2026-11-11-extension-model-load/index.md)
measured the real limit, mapped against copied weights, Core ML compute units
and pico in the handler on the three floor devices, and set the caps and the
runtime envelope (sections 29.3 and 30.2). **Status 2026-11-20:** the owner
chose basal models only, asked at run time
([ADR-0032](adr/0032-basal-runtime-prompts.md)); pico as published does not fit
iOS, and its iOS model is not measured. **Status 2026-11-24:** the feasibility
tier of the spike ran on the floor Mac and the floor iPad
([M-2026-11-24](measurements/2026-11-24-decision-runtime-spike/index.md)):
`pico-t` exists and fits the iOS cap, and that answer is why inference moved
into R1 (ADR-0034). **Status 2026-11-27:** the floor iPhone ran
([M-2026-11-27](measurements/2026-11-27-floor-iphone/index.md)), so every
floor device has engine rows. Still open: the extension handler, the
production runtime, energy and the qualifying tier. No quality measurement
is added here: the stock models R1 ships are not measured, and the pipeline
measures the models it trains from R2 (8.9). Before R1 ships inference,
add the inference harness, model-artifact pipeline and its skills:

1. Energy and thermal cost of a scroll session with the questions a page
   asks, one on iPhone and iPad and three on the Mac
   ([ADR-0045](adr/0045-one-filter-per-domain.md)),
   A/B (section 29.7).
2. The vocabulary trim that produces `pico-t`, the iOS default (8.10), and
   the app bundle size with it. **[measured 2026-11-24]** The trim is done and
   the artifact is 575,619,136 bytes; the bundle size with it is unmeasured.
3. **The decision-runtime spike**
   ([section 30.10](30-inference-placement.md#3010-the-decision-runtime-spike)):
   conformance with the basal engine, `pico-t` memory and latency on the floor
   devices, state reuse on pico, per-item latency with no filter and with one, and
   the decision of `n_ctx`, `n_ubatch` and the latency budget (a page asks at
   most one filter, [ADR-0045](adr/0045-one-filter-per-domain.md)).
   It is a release blocker for both profiles.

The experiments to run first, and what each failure changes in R1, are in
[section 33](33-r1-experiments.md).

Output: `perf/budgets.yaml` and `perf/memory-ledger.yaml` here, and the
inference contract's `profiles.yaml` (caps, envelope, engine ledger), from
measurements under the section 29.8 protocol,
the confirmed profile models and runtimes (ADR-0022), and caps confirmed or
lowered (ADR-0023).

## 25.4 Releases after bootstrap

**[user requirement, 2026-11-17]** This is the authoritative delivery order.
V1 remains the complete free product across R1 and R2, not a synonym for R1.

| Release | Scope | Requirement coverage added |
|---|---|---|
| R1 | **Inference only [user requirement, 2026-12-06] ([ADR-0055](adr/0055-inference-only-until-dss-2027.md)):** Apple apps and Safari extension; `consent` for the mandatory agreement; `filter-settings` and `content-filtering` for extraction and site controls (`x` only, [ADR-0044](adr/0044-r1-bundles-only-x.md)), with the plugin from `et/unpolar/unpolar-sites` ([ADR-0038](adr/0038-site-plugins-repository.md)); `content-filtering` inference and dim/reveal ([ADR-0034](adr/0034-inference-ships-in-r1.md)); `filter-settings` user filters with the editor, "Try it" on text the user types or pastes, and the starter library; `model-management` with the decision engine pinned from `et/unpolar/unpolar-inference` ([ADR-0037](adr/0037-inference-repository.md)), bundled prebuilt platform defaults (stock pico, and `pico-t`, which the inference repository produces), provenance and the atomic activation of a prepared default. **Website [user requirement, 2026-12-01]:** a static project website, built from the release's own files, that says plainly where the code is, how unpolar works, which licenses apply and how it uses data, through the Privacy Policy as shipped | REQ-AGENCY (filters and site controls), REQ-SITE-CHOICE (bundled plugins), REQ-EFFICIENCY, REQ-DEVICE-FLOOR, REQ-NO-COLLECTION, REQ-SENSITIVE-BY-DEFAULT (filters), REQ-INFORMED-CONSENT, REQ-FREE and REQ-OPEN-SOURCE for shipped functionality, REQ-LOCAL-INFERENCE, REQ-REVEAL-PRECEDENCE, REQ-USER-FILTERS, REQ-MODEL-ATOMIC (prepared defaults), REQ-MODEL-CHOICE (stock defaults), REQ-BASAL-MODELS, REQ-RUNTIME-PROMPTS (state window and inference), REQ-COMMERCIAL-USE (bundled assets) |
| R2 | **The release after the talk ([ADR-0055](adr/0055-inference-only-until-dss-2027.md)). Deferred from R1 on 2026-12-06:** `feedback-collection` for the user's collection choice ([ADR-0051](adr/0051-collection-is-the-users-choice.md)) and local minus/undo with paired OK samples, redaction, durable storage, viewing, removal and statistics; imported site documents with the site-document engine ([ADR-0035](adr/0035-imported-site-plugins.md)); `model-management` validated user imports, independent platform choice and rollback; `device-sync` for CloudKit sync of the captures and of the configuration with its restorable history ([ADR-0043](adr/0043-icloud-sync-ships-in-r1.md), [ADR-0040](adr/0040-configuration-sync-and-history.md)). **Export and training:** `training-export` for consented export with preview, from the cloud-confirmed snapshot of the sync deferred into this release ([ADR-0043](adr/0043-icloud-sync-ships-in-r1.md)); in `et/unpolar/unpolar-training` ([ADR-0036](adr/0036-separate-training-repository.md)) the public `scrub`, `cluster`, `train`, `derive`, `measure`, `check`, `package` and the app guide that links them; dataset-tuned starting models, self-hosted personal training, the measurement of every trained model against its original ([ADR-0047](adr/0047-measured-training-and-premium-model-history.md)), its comparison with the user's earlier releases ([ADR-0048](adr/0048-compare-with-earlier-releases.md)) and suggested filters. **[user requirement, 2026-12-01]** Every model the app bundles, from R1's stock pico and `pico-t` on, is public on Hugging Face byte for byte and linked from the project website ([R2 track D](r2-delivery/README.md#d-bundled-models-on-hugging-face)) | REQ-MEASURED-RELEASE, REQ-MODEL-COMPARISON, REQ-TRANSFER-CONSENT, REQ-ENCRYPTED-TRANSIT (export), REQ-MINUS-UNDO (export check), REQ-DATA-VISIBILITY (preview), REQ-MODEL-CHOICE (dataset-tuned), REQ-USER-MODELS (framework), REQ-PERSONAL-OPTIN, REQ-SYSTEM-LABELING (matching and suggestions), REQ-ONE-TRAINING, REQ-BASAL-MODELS (training), REQ-PII-REDACTION and REQ-COMMERCIAL-USE (training inputs), and from R1's deferred scope REQ-COLLECTION-CHOICE, REQ-MINUS-UNDO, REQ-DATA-VISIBILITY, REQ-PII-REDACTION, REQ-IMPORTED-SITES, REQ-SITE-CHOICE (imported documents), REQ-USER-MODELS (import), REQ-CONFIG-SYNC, REQ-ENCRYPTED-TRANSIT (model delivery) |
| Premium | Closed Premium service and in-app package in `et/unpolar/unpolar-premium`: managed fine-tuning, derivation and measurement of the user's models, their comparison with every release it keeps, and the history of the releases it delivered. Starts only after R1 and R2 are complete | REQ-PREMIUM-SAME-TOOLS, REQ-PREMIUM-MODEL-HISTORY; built under REQ-MEASURED-RELEASE, REQ-MODEL-COMPARISON, REQ-FREE, REQ-OPEN-SOURCE, REQ-TRANSFER-CONSENT and REQ-INFORMED-CONSENT |

**Release names [user requirement, 2026-12-01].** The free product has two
releases, R1 and R2 ([ADR-0049](adr/0049-training-ships-in-r2.md)). The name
R2 first held inference, user filters and model management, which moved into
R1 on 2026-11-24 ([ADR-0034](adr/0034-inference-ships-in-r1.md)); the export
and training scope was then called R3, and it is R2 since 2026-12-01.
**[design choice]** In ADR-0001 to ADR-0048, apart from amendment notes
dated 2026-12-01 or later, and in a document or trail dated before
2026-12-01, "R2" therefore means scope now listed under R1, and
"R3" means scope now listed under R2, except iCloud sync, which
[ADR-0043](adr/0043-icloud-sync-ships-in-r1.md) moved into R1 on 2026-11-29.
These records keep their text; this paragraph is how to read them.

When collection ships after the talk, its local removal includes
user-controlled [retention](09-data-architecture.md#retention-policy),
disabled by default. R2 adds the [indexed batch export](32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol).

**[design choice]** Each release retains earlier protections. Partial coverage
above is not a claim that the complete requirement ships early. R1 has no
export, training, distillation or dataset-tuning code, and no clustering or
suggested filters. Runtime preparation of a prebuilt artifact is not training,
and neither is the project's one-time vocabulary trim of pico that produces the
iOS default, which runs outside the app and outside the product repository:
since [ADR-0055](adr/0055-inference-only-until-dss-2027.md) the inference
repository produces that artifact for R1 (card 071), because R1 creates no
training repository; the model-artifact pipeline validates it, and it is
referenced by digest, never committed (HYG-01).

**[assumption / R1 blocker]** Compatible prebuilt defaults exist for both profiles.
The Mac default is stock pico. The iOS default `pico-t` is trimmed, and its
artifact and footprint are measured
([M-2026-11-24](measurements/2026-11-24-decision-runtime-spike/index.md)), but it
must still pass the device checks and the qualifying tier of the spike before R1
ships inference. If it fails, the iOS default is
a distilled student: that is an early training step, which needs a product-owner
decision before it is built; do not build it silently or relax the import
contract to make the milestone pass, and until then iPhone and iPad ship
without filtering, with a status that says why. The R2 pipeline may later
produce defaults.
R1 validation owns its checks; R2 training tools reuse them, not the reverse.
Release boundaries are enforced by REL-01 in [section 20](20-enforcement.md).

**[user requirement, 2026-11-29]** R1 bundles one plugin, `x`, with the
per-site switches; YouTube is not planned for R1
([ADR-0044](adr/0044-r1-bundles-only-x.md)).
**[recommendation]** Later releases add bundled sites one at a time, each with
its own fixtures and journeys ([section 6](06-plugin-architecture.md#site-plugins)).
The switches ship with the first plugin, so adding a site never changes the
settings model. Imported sites come after the `x` plugin, because the
site-document engine implements the contract that plugin establishes.
Every requirement in section 2 is kept; this table only orders delivery.

## 25.5 Existing shared-infrastructure drafts

The 2026-11-10 drafts in `bajor/tools-configs` (PRs #85, #86, #88 to #92) target
the old skills home. Recommendation: move the four generic Apple skills to
`bajor/skills` as new PRs, then close the `tools-configs` drafts. The
`bajor/buildkite-pipelines` draft PR #15 (request-and-wait verification adapter)
belongs to the replaced trusted-collector design; close it unless a second use
appears.
