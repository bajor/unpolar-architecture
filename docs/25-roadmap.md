---
type: Plan
status: Proposed
---
# 25. Bootstrap roadmap

**[design choice]** Build the gates needed for each release before its features.
Each PR below is one Entire trail change in `github.com/bajor/unpolar`, readable in
under 15 minutes, numbered by merge order. R1 implementation is actively in
progress ([r1-delivery/README.md](r1-delivery/README.md)); **R2** (performance
research) and **R3** (decision and optimizations, plus BYOM/ANE after
optimizations) remain planned behind the R1 release (`065`) and frozen baseline
(`065a`). No releases exist after R3.

**[user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
The project's goal is technical reputation earned through the best local
inference performance on **iOS/iPadOS and macOS** (DSS June 2027 talk:
*"A decision model inside a Safari extension on iPad, within the 124 MiB limit,
with every optimization measured"*); revenue is not a goal.
- **R1 (unchanged):** inference-only filtering on iOS/iPadOS and macOS Safari
  plus uniform removable site defaults and user-pasted imported site documents
  with `(i)` AI instructions ([ADR-0055](adr/0055-inference-only.md),
  [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md),
  [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)).
- **R2 — Performance research:** reports, standalone `plimsoll` library docs,
  and pre-push verification skills (zero product or engine runtime code
  changes), reusing `O01`–`O04` and `O13` (measurement only), reviewing
  `github.com/bajor/open-source-inference-engines` (`R2-01`), adding
  comprehensive deep-dive visual `plimsoll` library docs,
  `optimizations/<NN>-<id>/` folder + metrics catalog + 5 monochrome global SVG
  charts, and `verify-optimization-metrics` (`OPT-METRICS-01`),
  `verify-optimization-docs` (`DOCS-OPT-01`), `verify-docs-code-sync`
  (`DOCS-SYNC-01`), and `verify-docs-visual-and-clarity` (`DOCS-VISUAL-01`)
  (`R2-03`), and
  closing with owner approval of the final ranking and Rust-engine
  recommendation report (`R2-02`).
- **R3 — Decision and optimizations:** opens with owner gate `R3-DEC-01`
  (deciding from `R2-02` whether to build a Rust engine or optimize `llama.cpp`
  with upstreamable patches, recorded in an ADR — rescinding `ADR-0075`'s
  pre-committed Rust requirement until decided) and `R3-DEC-02` (reconciling
  the R3 backlog, REQs, gates, and docs for the chosen branch). Existing
  `ENG-*` and engine `FV-01`..`FV-03` cards stay unchanged in body as `Deferred`
  behind `R3-DEC-02`. Next run the R2-ranked Apple optimization experiments
  (`O05`–`O08`, `O10`, `O11`, `O12a`–`O12d`, `O12`, `O14`, `O15`; screened on
  `homelab`, accepted only after physical Apple device measurement). Custom
  dense model import (`BYOM-01`..`BYOM-07`, `077`, `FV-04`) and optional Core
  ML ANE (`ANE-01`) stay in R3 **after** optimizations (`O15`) so they realize
  the primitives guiding principle without blocking the June 2027 DSS talk.
- **Withdrawn permanently:** all Premium/paid features, subscriptions, user
  data collection/telemetry, iCloud sync, model training and fine-tuning
  (former R6/R7/R8), and all non-Apple product platforms (former R4
  Windows/Linux/Android/Chrome/Firefox and CUDA engine builds). Linux `homelab`
  remains active strictly as a test/CI/tooling host ([ADR-0100](adr/0100-mac-free-rust-and-rex-linux-offload.md)).

## 25.1 Order

```text
Legend: --> must merge before.

[1/8 skeleton] --> [2/8 static gates + GHA] --> [3/8 Apple skeleton]
                                                           |
                                                           v
[5/8 web extension + contracts] --> [6/8 skills] --> [7/8 harness hooks]
                                                           |
                                                           v
                                            [8/8 traceability + nightly]
                                                           |
                                                           v
           R1: Apple Safari inference + primitive imported sites (065, 065a)
                                       |
                                       v
         R2: Research + plimsoll docs (O01-O04, O13, R2-01, R2-03 -> R2-02)
                                       |
                                       v
           R3: Decision (R3-DEC-01/02) -> Apple optimizations (O05..O15)
                                       |
                                       v
               R3 post-talk: BYOM custom dense models + optional Core ML ANE
```

## 25.2 PRs

The [R1 agent backlog](r1-delivery/README.md) proposes review-sized tasks within
these bootstrap areas and through the R1 release. It is a delivery plan, not
evidence that a prerequisite is resolved. Its first group sets up the monorepo,
the verification workflow and the delivery pipelines; the R1 contract gaps are
reconciled next, before feature implementation, with the executable mapping and
bootstrap gate introduction sequence locked in
[r1-delivery-contract.md](r1-delivery/r1-delivery-contract.md) and
[r1-delivery-contract.yaml](specs/r1-delivery-contract.yaml) (task `001`).
Host-only checks (`[1/8]`/`[2/8]`/`[6/8]`/`[7/8]`/`[8/8]` repo gates) start
from `P01`–`016`; target-bound checks (`[3/8]`, `[5/8]`, `DEV-01`, `TYPE-01`,
`TEST-01`, `CON-01`, `APL-01`, `SMK-01`, `SITE-01`, `MODEL-01/02/03/04/08`)
wait for real compiled targets; and physical-canary checks (`[4/8]`, `PERF-01`,
`PERF-02`, `PERF-08`, `PERF-09`, `PERF-10`, `PERF-11`, `DEC-01` Metal,
`MODEL-05` on-device) wait for verified `floor-mobile` (`iPhone Air` first,
`iPad Air M3` fallback per [ADR-0099](adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md))
and `floor-mac` hardware (`017a`/`017b`). Passing a foundation bootstrap build
never claims complete R1 release readiness (`063`). Its suffixed prerequisite
cards include isolated Safari fixture access and R1 pre-publication performance
comparison. The performance rule is owned by
[section 29.8.1](29-device-performance.md#2981-r1-pre-publication-regression-check).
The backlog's cards are the authoritative decomposition of this work: where a
row below disagrees with a card, the card governs, and a PR label below names
a bootstrap area, not a separate unit of work.

The [post-R1 agent backlog](r2-delivery/README.md) splits delivery across **R2**
(performance research + `plimsoll` library docs/skills: `O01`–`O04`, `O13`,
`R2-01`, `R2-03`, `R2-02`) and **R3**
(decision `R3-DEC-01`/`R3-DEC-02`, conditional `ENG-*`/`FV-01..03`, R2-ranked
experiments `O05`–`O15`, and post-optimization BYOM/ANE `BYOM-01`..`BYOM-07`,
`077`, `FV-04`, `ANE-01`, `BMB-R5-01`).

| PR | Scope | Acceptance (each needs a seeded failure that the new gate catches) |
|---|---|---|
| [1/8] Skeleton | Create `github.com/bajor/unpolar`; pin `github.com/bajor/unpolar-architecture` via protected `architecture.lock.json` and sync read-only `docs/architecture/` offline reference (`ADR-0067`; `unpolar-architecture` stays permanently alive as orchestrator and is never archived); root `AGENTS.md`, `CLAUDE.md`; `Makefile`; empty `modules.yaml`; `tools/repo` with `affected`, `impact`, `changed-files`, `sync-architecture`, ownership check and tests; `.githooks` installed by `make bootstrap` | An unowned file fails `make check-fast`; `make impact` explains a selection; `unpolar-architecture` remains live as the project orchestrator |
| [2/8] Static gates and GitHub Actions | `LINT-01` (including suppression bans, replacing `CMT-01`, ADR-0064), `SIZE-01`, `DEP-01`, `GEN-01`, `HYG-01` via shared `github-workflows` tag; inference `PERF-03`, `PERF-04`, `PERF-05` and `BUDGET-04`; `gen-steps`, generated `.github/workflows/ci.yml`, protected release scope and `policy-gate` + `policy-approval`; GitHub Branch Ruleset requiring `ci-gate` | An inline lint suppression, a 1,001-line file and stale workflow fail; no release can select collection, sync, paid, training, or export dependencies; a `.github/workflows/` change holds `policy-approval` in `waiting` on Environment `protected-paths` |
| [3/8] Apple skeleton | `Package.swift`; Xcode project with iOS, iPadOS and macOS app plus Safari Web Extension; Swift 6 strict settings, warnings as errors, SwiftLint; one empty `Domain` target with native Swift Testing behavioral/property tests (section 27) | A warning fails the build; a `Date()` call in `Domain` fails `PURE-01`; simulator test runs on GitHub-hosted `macos-26` |
| [4/8] Performance harness | Device-lab agent, Safari scroll and battery harness; R1 nightly and release inference checks (no collection redaction or storage benchmarks, ADR-0081) | Measure inference memory, latency, responsiveness and energy on the floor devices in group I of the [R1 backlog](r1-delivery/README.md) |
| [5/8] Web extension and contracts | pnpm workspace; strict `tsconfig`; ESLint config; vitest and fast-check; `shared/contracts` golden fixtures with Swift and TypeScript round-trip tests; `tools/repo gen-sites` reading the pinned `@unpolar/sites` release (`github.com/bajor/unpolar-sites`) for the site catalog and manifest entries; a recorded simulator and device check of the R1 Safari assumptions in section 6 (popup on iOS, `permissions.contains`, `visibilitychange`/focus/tab-activation return to Safari, plus `optional_host_permissions: ["https://*/*"]` and `scripting.registerContentScripts` persistence for R1 imported site documents in `082a`, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)), owned by backlog cards 020a, 023, and 082a | A fixture field rename fails `CON-01` on both sides; an inline `eslint-disable` fails; `<all_urls>` in required permissions or an `optional_host_permissions` entry other than `https://*/*` fails `SITE-01` |
| [6/8] Skills | `skills.lock.json`; `make skills-sync`; `SKL-01`; harness links; local `verify-unpolar` skeleton (`add-feature-module` remains an optional post-R1 draft per [section 21](21-skills.md)); R1 `perf-check` adapted and qualified in task P09, which absorbed task 026b, not copied unchanged from the full-V1 draft | Editing a vendored skill fails; a fresh session discovers the skills; R1 performance qualification rejects missing/degraded physical evidence |
| [7/8] Harness hooks | Claude Code `PreToolUse` deny list and `Stop` hook; Codex, OpenCode and Antigravity CLI equivalents where supported | `git commit --no-verify` is denied; the agent cannot stop with a failing check |
| [8/8] Traceability and nightly mutation | `TRACE-01` over the REQ table; `TINV-01`; Stryker incremental and mutmut on changed files in nightly (`MUT-01` nightly/R3 per [ADR-0064](adr/0064-architecture-review-hardening.md)); muter qualification for Swift | An untested REQ ID fails; a removed test blocks; nightly mutation detects surviving mutants in domain files |

## 25.3 Phase 0: feasibility measurement

**[design choice]** R1 measures and verifies its state window, lifecycle and
store eligibility before it ships, including the floor-iPad TestFlight install
in section 29.5; no release has a collection path or on-device redaction. Since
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
into R1 (ADR-0034). **Status 2026-12-10:** `33.4` inside the real `SafariWebExtensionHandler`
passed on the required mobile floor (`iPad Air M3`,
[ADR-0065](adr/0065-single-mobile-floor-device.md)) at `107.89 MiB` peak vs
`124 MiB` cap (`cap_headroom_mib = 16.11 MiB`) and `180.00 MiB` Jetsam limit
(`jetsam_headroom_mib = 72.11 MiB`), and Mac Metal (`n_gpu_layers = -1`)
measured `337.1 ms` / `224.9 MiB` for 3 filters ([M-2026-12-09](measurements/2026-12-09-review-measurements/index.md),
[ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)).
Still open in R1: `pico-t` quantization/vocab benchmark (`071b`), production
Swift `BasalRuntime` qualifying tier (`078`), mandatory admitted >= 8 GB mobile
floor real-load Jetsam/`mmap` gate (`078p`), persistent macOS XPC service
(`072m`), energy (`079`), and scroll arrival rate (`33.6`). Before R1 ships
inference, add the inference harness, model-artifact pipeline and its skills:

1. Energy and thermal cost of a scroll session with the questions a page
   asks, up to three on iPhone and iPad and up to nine on the Mac
   ([ADR-0045](adr/0045-one-filter-per-domain.md),
   [ADR-0066](adr/0066-three-ios-nine-macos-questions.md)),
   A/B (section 29.7).
2. The vocabulary trim that produces `pico-t`, the iOS default (8.10), and
   the app bundle size with it. **[measured 2026-11-24]** The trim is done and
   the artifact is 575,619,136 bytes; the bundle size with it is unmeasured.
3. **The decision-runtime spike**
   ([section 30.10](30-inference-placement.md#3010-the-decision-runtime-spike)):
   conformance with the basal engine, `pico-t` memory and latency on the floor
   devices, state reuse on pico, per-item latency with 1 and 3 questions on
   `floor-mobile` and 1, 3 and 9 on `floor-mac` ([ADR-0066](adr/0066-three-ios-nine-macos-questions.md)),
   and qualification of `n_ctx`, `n_ubatch` and the 5,000 ms latency target
   ([ADR-0057](adr/0057-five-seconds-per-post.md)).
   It is a release blocker for both profiles.

The experiments to run first, and what each failure changes in R1, are in
[section 33](33-r1-experiments.md).

Output: `perf/budgets.yaml` and `perf/memory-ledger.yaml` here, and the
inference contract's `profiles.yaml` (caps, envelope, engine ledger), from
measurements under the section 29.8 protocol, the confirmed profile models and
runtimes (ADR-0022), and caps confirmed or lowered (ADR-0023).

## 25.4 Releases after bootstrap

**[user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
This is the authoritative delivery order. Exactly **three** releases exist
(**R1**, **R2**, **R3**); no releases exist after R3. Every release is 100%
free and open source (Apache-2.0) and targets **iOS/iPadOS and macOS Safari**
only. No release has paid/Premium features, subscriptions, user data collection
or telemetry, iCloud sync, model training/fine-tuning, or non-Apple product
platforms (CUDA, Windows, Android, Chrome, Firefox, or Linux product builds).

| Release | Scope | Requirement coverage added |
|---|---|---|
| R1 | **Inference only + primitive imported sites [user requirement, 2026-12-06; amended 2026-12-30 by [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)] ([ADR-0055](adr/0055-inference-only.md)):** Apple apps and Safari extension; `consent` for the mandatory agreement; `filter-settings` and `content-filtering` for extraction and uniform removable site controls (bundled `x` and `instagram` defaults with **Restore defaults** plus user-pasted declarative JSON site documents `080`–`082a`, one adapter per registrable domain, in-app `(i)` AI authoring sheet with `URL-01`, authored in `github.com/bajor/unpolar-sites` and pinned over HTTPS, [ADR-0062](adr/0062-r1-bundles-x-and-instagram.md), [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md), [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)); `content-filtering` inference and dim/reveal ([ADR-0034](adr/0034-inference-ships-in-r1.md)); `filter-settings` user filters with the editor, "Try it" on text the user types or pastes, and the starter library; `model-management` with the decision engine pinned from `github.com/bajor/unpolar-inference` ([ADR-0037](adr/0037-inference-repository.md)), bundled prebuilt platform defaults (`basal-omni-pico-Q8_0` on macOS and `pico-t` on iOS/iPadOS, with late-R1 weight-preserving BF16 vocab trim + single-step Q4 quantization `071c`–`071g` per [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)), provenance and the atomic activation of a prepared default. **Executable delivery contract:** [r1-delivery-contract.md](r1-delivery/r1-delivery-contract.md) and [r1-delivery-contract.yaml](specs/r1-delivery-contract.yaml) map every R1 portion below to its owner, acceptance case, gate, and task card. **Website [user requirement, 2026-12-01; amended 2026-12-10]:** a static project website, built from the release's own files, that says plainly where the code is, how unpolar works, which licenses apply, how it uses data through the Privacy Policy as shipped, and publishes form-free testing invitations (static Apple TestFlight links in `065`, [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)). **Release channel [user requirement, 2026-12-10]:** R1 concludes with an owner-authorized **Apple TestFlight external beta** release rather than public App Store submission ([ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)); public App Store publication moves after R1 | REQ-AGENCY (filters and site controls), REQ-SITE-CHOICE (bundled defaults and imported documents), REQ-IMPORTED-SITES, REQ-EFFICIENCY, REQ-DEVICE-FLOOR, REQ-NO-COLLECTION, REQ-SENSITIVE-BY-DEFAULT (filters and imported sites), REQ-INFORMED-CONSENT, REQ-FREE and REQ-OPEN-SOURCE for shipped functionality, REQ-LOCAL-INFERENCE, REQ-REVEAL-PRECEDENCE, REQ-USER-FILTERS, REQ-MODEL-ATOMIC (prepared defaults), REQ-MODEL-CHOICE (stock defaults), REQ-ONE-TRAINING (derived iOS default), REQ-BASAL-MODELS, REQ-RUNTIME-PROMPTS (state window and inference), REQ-COMMERCIAL-USE (bundled assets), REQ-CONFIG-SYNC (nothing syncs) |
| R2 | **Performance research and `plimsoll` library documentation (immediately after R1 `065` and `065a`; zero product or engine runtime code changes)** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md), [section 34](34-inference-optimization.md)): **100% Free & Open Source (Apache-2.0)** — measures and explains where time and memory actually go on Apple hardware before committing to an implementation path: reuses baseline and cost model (`O01`), item time profile (`O02`), roofline/bound analysis (`O03`), step-by-step Safari handler memory map (`O04`), and cold-vs-warm diagnostic measurement (`O13`, measurement only); adds the review of `github.com/bajor/open-source-inference-engines` (`R2-01`: which techniques fit `pico-t`, iOS CPU, and macOS Metal, with analysis links and commit SHAs); adds comprehensive deep-dive visual public-library documentation for `plimsoll`, the `optimizations/<NN>-<id>/` folder + metrics catalog + 5 monochrome global SVG charts, and four repo-local `pre-push`/CI verification skills (`R2-03`: `verify-optimization-metrics` / `OPT-METRICS-01`, `verify-optimization-docs` / `DOCS-OPT-01`, `verify-docs-code-sync` / `DOCS-SYNC-01`, and `verify-docs-visual-and-clarity` / `DOCS-VISUAL-01`); and closes with the owner-approved final research report (`R2-02`, `owner_gate: true`) ranking candidate optimization areas by expected gain, cost, risk, and `homelab` testability with an evidence-backed recommendation on whether to build a Rust engine. Governed by [`r2-delivery-contract.yaml`](specs/r2-delivery-contract.yaml) and [`r2-delivery/HANDOFF.md`](r2-delivery/HANDOFF.md) | REQ-EFFICIENCY (measured profile, bounds, and memory map), REQ-ENGINE-OPT-CATALOG (pinned OSIE review, `plimsoll` library docs/skills `OPT-METRICS-01`/`DOCS-OPT-01`/`DOCS-SYNC-01`/`DOCS-VISUAL-01`, and ranked optimization report) |
| R3 | **Decision and optimizations — plus BYOM/ANE after optimizations (final planned release; gated by `R3-DEC-01`)** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md), [section 34](34-inference-optimization.md), [section 36](36-custom-model-verification-and-import.md)): **100% Free & Open Source (Apache-2.0)** — opens with owner gate `R3-DEC-01` (deciding from `R2-02` whether to write a Rust engine or optimize `llama.cpp` with upstreamable patches, recorded in an ADR; rescinding `ADR-0075`'s pre-committed Rust decision) and `R3-DEC-02` (reconciling backlog, REQs, gates, and docs for the chosen branch). Until `R3-DEC-01` is decided, existing `ENG-*` and engine `FV-01`..`FV-03` cards stay unchanged in body as `Deferred` behind `R3-DEC-02`. Next executes the R2-ranked Apple optimization experiments (`O05`–`O08`, `O10`, `O11`, `O12a`–`O12d`, `O12`, `O14`, `O15`; one change, prediction first, negative results kept, `MODEL-05 <= 0.01` preserved, screened on `homelab` and accepted **only** after physical Apple `floor-mobile`/`floor-mac` measurement), feeding the June 2027 DSS talk. After `O15` (never blocking the talk), delivers **Bring Your Own Model (`BYOM-01`..`BYOM-07`, `077`, `FV-04`)** for any compliant dense model on iOS/iPadOS and macOS (dense-only per [ADR-0082](adr/0082-dense-models-only-no-moe.md)) and optional **Core ML / ANE (`ANE-01`)** + Safari recheck (`BMB-R5-01`). Imported site documents (`080`–`082a`) already shipped in R1 (`ADR-0098`) | REQ-EFFICIENCY (measured Apple speed/memory improvements under `OPT-01`), REQ-ENGINE-OPT-CATALOG (adopted/rejected Apple trials), REQ-USER-MODELS (R3 post-optimization BYOM), REQ-MODEL-CHOICE (imported dense models), REQ-FREE, REQ-OPEN-SOURCE |

**Release names [user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)].**
The release identifiers are **R1**, **R2**, and **R3** (no releases exist
after R3):
- **R1:** free Apple Safari local inference plus primitive removable site
  defaults and user-pasted imported site documents with `(i)` AI authoring
  instructions (`ADR-0055`, `ADR-0077`, `ADR-0098`).
- **R2:** performance research and `plimsoll` library documentation (`O01`–`O04`,
  `O13` measurement only, `R2-01` OSIE review, `R2-03` standalone `plimsoll`
  library docs + `optimizations/<NN>-<id>/` folder + `verify-optimization-metrics`
  / `OPT-METRICS-01` + `verify-optimization-docs` / `DOCS-OPT-01` +
  `verify-docs-code-sync` / `DOCS-SYNC-01` + `verify-docs-visual-and-clarity` /
  `DOCS-VISUAL-01`, `R2-02` final ranked report and Rust
  recommendation, `owner_gate: true`). Zero product or engine runtime code
  changes.
- **R3:** decision and optimizations — `R3-DEC-01` (owner decision on Rust vs
  `llama.cpp`, recorded in an ADR), `R3-DEC-02` (backlog reconciliation),
  conditional `ENG-*`/`FV-01..03` (if Rust is chosen) or upstreamable
  `llama.cpp` patches (if `llama.cpp` is chosen), R2-ranked Apple optimization
  experiments (`O05`–`O15`), and post-optimization BYOM (`BYOM-01`..`BYOM-07`,
  `077`, `FV-04`) + optional Core ML ANE (`ANE-01`) that never block the June
  2027 DSS talk.

**How to read historical "R2"–"R8" labels in older ADRs, measurements, and
`Done`/`Merged` cards [design choice]:** historical records keep their original
text and card IDs (no card IDs are renamed):
- **Pre-2026-12-01 (`ADR-0001`..`0048`, unless amended later):** "R2" meant
  scope now in R1; "R3" meant legacy export/training.
- **2026-12-01..2026-12-23 (`ADR-0049`..`0083`):** "R2" combined engine + BYOM
  + ANE + imported sites; "R3" meant open model tuning (or earlier Premium).
- **2026-12-24..2026-12-31 (`ADR-0084`..`0100`):** "R2" meant the
  pre-committed own Rust engine; "R3" meant Apple-first catalog optimization
  (after ADR-0095) or cross-platform browsers (ADR-0089..0093) or BYOM
  (ADR-0084..0088); "R4" meant cross-platform browsers (after ADR-0095) or
  catalog optimization (ADR-0091..0094); "R5" meant BYOM + ANE; "R6" meant open
  model tuning + CUDA; "R7" meant opt-in local pair collection + personal
  fine-tuning; "R8" meant optional one-time paid automated training.
- **From 2027-01-01 onward (`ADR-0101`):** **R1** = Apple Safari inference +
  primitive imported sites; **R2** = Performance research, `plimsoll` library
  docs, and verification skills (zero runtime code changes);
  **R3** = Decision on Rust engine + Apple optimizations + post-optimization
  BYOM/ANE. Former R4, R6, R7, and R8 are permanently `Withdrawn`.

**[design choice]** Each release retains earlier protections. Partial coverage
above is not a claim that the complete requirement ships early. No release has
model training or fine-tuning. Runtime preparation of a prebuilt artifact is
not training, and neither is the project's weight-preserving vocabulary trim
and single-step quantization of `pico` that produces the iOS default, which
runs outside the app and outside the product repository: early R1 (`071`)
produces the `Q8_0` trim in `unpolar-inference`, and late R1 (`071c`–`071f`,
[ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md))
uses `github.com/bajor/unpolar-post-training` solely for deterministic
weight-preserving BF16 vocab trim + single-step Q4 quantization; cards `071a`
and `072a` fetch and validate it inline in `unpolar` and `unpolar-release`
(`MODEL-02`, `decisions check`), and it is referenced by digest, never
committed (`HYG-01`).

**[assumption / R1 blocker]** Compatible prebuilt defaults exist for both
profiles. The Mac default is stock `pico`. The iOS default `pico-t` is trimmed,
and its artifact and footprint are measured
([M-2026-11-24](measurements/2026-11-24-decision-runtime-spike/index.md)), but
it must still pass the device checks and the qualifying tier of the spike
before R1 ships inference. Until an iOS default qualifies, R1 TestFlight
external beta ships **macOS only** (never submit a non-functional iOS/iPadOS
binary without filtering, which violates Apple Beta App Review / App Review
Guidelines 2.1 and 4.2;
[ADR-0064](adr/0064-architecture-review-hardening.md),
[ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)).
Release boundaries are enforced by `REL-01` in [section 20](20-enforcement.md).

**[user requirement, 2026-12-08 UTC]** R1 bundles `x` and `instagram`, with
independent per-site switches and Safari access; YouTube is not planned for R1
([ADR-0062](adr/0062-r1-bundles-x-and-instagram.md)). Imported site documents
shipped into R1 via [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md).
Every active requirement in section 2 is kept; this table only orders delivery.

## 25.5 Existing shared-infrastructure drafts

The 2026-11-10 drafts in `bajor/tools-configs` (PRs #85, #86, #88 to #92) target
the old skills home. Recommendation: move the four generic Apple skills to
`bajor/skills` as new PRs, then close the `tools-configs` drafts. The
`bajor/github-workflows` draft PR #15 (request-and-wait verification adapter)
belongs to the replaced trusted-collector design; close it unless a second use
appears.
