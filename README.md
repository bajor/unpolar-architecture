# unpolar architecture

Architecture for unpolar: an open-source, privacy-preserving Safari extension
and Apple app that lets each person reduce content they themselves find
polarizing or unwanted. The user defines the filter; the authors do not.
[Product requirements](docs/02-product-business-architecture.md#20-product-intent-and-user-control)
are authoritative.

**Status (2026-12-11 UTC):** proposed architecture; R1 delivery in progress
([ADR-0067](docs/adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)
keeps `github.com/bajor/unpolar-architecture` permanently live as the
project-wide orchestrator, synced read-only into `github.com/bajor/unpolar`
`docs/architecture/` via `architecture.lock.json` and `tools/repo sync-architecture`;
[ADR-0070](docs/adr/0070-github-hosting-and-github-actions-cicd.md) hosts all
repositories on GitHub with GitHub Actions CI/CD and daily development through
GitHub-backed Entire Trails under `gh/bajor`). **Until the owner's talk at
Data Science Summit AI Edition in June 2027 the project ships R1 and then R2,
and the talk shows the project's own engine** **[user requirement,
2026-12-17]** ([ADR-0075](docs/adr/0075-r2-before-the-talk-and-one-rust-engine.md)).
R1 bundles the X and Instagram plugins
([ADR-0062](docs/adr/0062-r1-bundles-x-and-instagram.md)).
R1 is inference only, and collection, imported sites, model import, iCloud
sync, export and training are deferred to R2
([ADR-0055](docs/adr/0055-inference-only-until-dss-2027.md)), which starts
after R1's authorized release and ships before the talk; after R1 the
[optimization program](docs/34-inference-optimization.md) measures and
improves the engine on the required mobile floor device (`floor-mobile`,
defaulting to iPad Air M3 per [ADR-0065](docs/adr/0065-single-mobile-floor-device.md)), card by card
([optimization backlog](docs/optimization-delivery/README.md)), with the
owner's weekly plan and the measured trajectory published at
<https://bajor.github.io/unpolar-performance/plan.html>. The history below
records how the deferred scope evolved. Originally (`ADR-0058`) collection and
fine-tuning were scoped to Premium; since 2026-12-11
([ADR-0071](docs/adr/0071-r2-custom-model-import-and-free-local-collection-export.md))
R2 is **100% Free & Open Source** (BYOM custom model import, explicit opt-in
collection with minus/undo, optional private-iCloud capture sync of collected
records only, and local self-export), while all paid Premium features (managed
cloud personal training and delivered-model history) moved to **R3 or later**.
Since 2026-11-20 only basal decision models run, asked the
user's own filters at run time
([ADR-0032](docs/adr/0032-basal-runtime-prompts.md),
[ADR-0033](docs/adr/0033-user-filters-with-gates.md),
[evaluation](docs/research/2026-11-20-basal-on-apple-devices.md)). Since
2026-11-25 the user can also add a site unpolar ships no plugin for, by
pasting one declarative site document
([ADR-0035](docs/adr/0035-imported-site-plugins.md)), and the training
framework is its own repository, pinned to the product repository's published
model import contract
([ADR-0036](docs/adr/0036-separate-training-repository.md)). Since 2026-11-26
the decision engine and that contract are their own repository,
`github.com/bajor/unpolar-inference`, and the site plugins and published site
documents are `github.com/bajor/unpolar-sites`, both pinned by the app by tag
([ADR-0038](docs/adr/0038-site-plugins-repository.md)); the model is still
basal pico, the one basal model that fits the size caps and the license rule,
and R1 runs it on llama.cpp with Apple's Accelerate, with Metal on the Mac and
none on iPhone and iPad, because no Apple-native runtime can run a basal
model yet
([ADR-0037](docs/adr/0037-inference-repository.md)). Since 2026-11-30 the
training pipeline measures every model it trains against the original it was
trained from and releases only a model it can show to be no worse, and a
Premium user can go back to any release Premium delivered
([ADR-0047](docs/adr/0047-measured-training-and-premium-model-history.md),
[research](docs/research/2026-11-30-measuring-trained-models.md)). On the
same test pairs it reports whether a new model is better, worse or not
distinguishable from the user's previous and best earlier release
([ADR-0048](docs/adr/0048-compare-with-earlier-releases.md)). Since
2026-12-01 the release after R1 is R2, which holds the export and the
training framework ([ADR-0049](docs/adr/0049-training-ships-in-r2.md)); the
project trains on rented RunPod GPUs and tests the models it releases on a
Mac, an iPhone and an iPad ([ADR-0050](docs/adr/0050-runpod-training-and-device-tests.md)).
Since 2026-12-01 collecting marks is the user's choice, asked in onboarding: a
user who does not collect has no minus control and uses the model as it is
([ADR-0051](docs/adr/0051-collection-is-the-users-choice.md)).
Since 2026-12-01 the project website is live (moved to
<https://bajor.github.io/unpolar-website/> in `github.com/bajor/unpolar-website`
by [ADR-0070](docs/adr/0070-github-hosting-and-github-actions-cicd.md) so
`github.com/bajor/unpolar` hosts the product monorepo,
[section 5.1](docs/05-monorepo.md#51-repository-set)), and R1 card
[061b](docs/r1-delivery/tasks/061b-shared-house-style.md) gives it and the
Safari extension one house style.
Since 2026-12-05 R1 is built for English and Polish, and filters are written
in those two languages and limited in characters
([ADR-0053](docs/adr/0053-english-and-polish-filters.md)); distillation stays
open, including from larger open models
([ADR-0054](docs/adr/0054-distillation-stays-open.md)). Since 2026-12-06 R1
supports only English and Polish, filters stay on the device they were
written on and never sync
([ADR-0056](docs/adr/0056-filters-stay-on-their-device.md)), and the p95 target
for a post decision is 5 s. The visible posts are decided first and the
three posts below the screen right after them, so those scroll in already
dimmed or not; the user sets the admission
timeout, the window of posts below the screen and the bounded cache
([ADR-0057](docs/adr/0057-five-seconds-per-post.md)). Where each limit sits
and why is explained at <https://bajor.github.io/unpolar-performance/>.
Since 2026-12-09 R1 has no iCloud sync at all, and from R2 iCloud carries
only opted-in collected data (free in R2 per [ADR-0071](docs/adr/0071-r2-custom-model-import-and-free-local-collection-export.md)): no setting syncs, and the collection choice
and retention policy stay on each device
([ADR-0063](docs/adr/0063-icloud-syncs-only-collected-data.md)).
Later on 2026-12-09 [ADR-0064](docs/adr/0064-architecture-review-hardening.md)
hardened the architecture from the full review: `blas-scratch` marked steady
with headroom-based governor thresholds, model load decoupled from per-post
timeouts, atomic R1 file persistence (no SQLite WAL in extension handlers),
`PreparationStamp` without OS/app build and read-only bundled weights,
visual `boundingClientRect` ordering and `Window` piggybacking, X canonical
domain aliasing and Instagram `EmptyText` separation, R1/Free vs Premium
legal split, `unpolar-sites` folded into `unpolar` for R1, and streamlined
R1 gates with native Swift Testing/Vitest instead of external Swift Gherkin.
On 2026-12-10 [ADR-0065](docs/adr/0065-single-mobile-floor-device.md),
[ADR-0066](docs/adr/0066-three-ios-nine-macos-questions.md), and
[ADR-0067](docs/adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)
finalized the two-device floor (`floor-mobile` + `floor-mac`), per-domain
question caps (`3` on iOS/iPadOS, `9` on macOS), HTTPS XCFramework and GitHub
Releases distribution, the locked `1,200`-char / `2,400`-B storage window
(`min_post_token_allowance: 600`), and the permanent live orchestrator role of
`unpolar-architecture` (which `github.com/bajor/unpolar` imports read-only into
`docs/architecture/` via `architecture.lock.json`, [roadmap](docs/25-roadmap.md)).
Later on 2026-12-10 [ADR-0068](docs/adr/0068-sites-repository-in-r1-and-github-releases.md)
restored `unpolar-sites` as a separate repository from the start of
R1 strictly for bundled `x` and `instagram` plugins (reversing only that
folding sub-clause of `ADR-0064`), publishing immutable `vMAJOR.MINOR.0`
GitHub Releases while keeping imported site
documents, `documents/`, and YouTube deferred to R2+.
And [ADR-0069](docs/adr/0069-r1-testflight-beta-and-website-invitations.md)
scoped R1 completion to an authorized **Apple TestFlight external beta**
release and static testing invitations on the project website
(<https://bajor.github.io/unpolar-website/>), deferring public App Store publication
until after R1.
On 2026-12-11 [ADR-0070](docs/adr/0070-github-hosting-and-github-actions-cicd.md)
removed Buildkite completely, moved every project repository to canonical GitHub
hosting (`github.com/bajor/*`) with GitHub Actions CI/CD, consolidated native
GitHub Releases directly into `github.com/bajor/unpolar-inference` and
`github.com/bajor/unpolar-sites`, moved the project website to
`github.com/bajor/unpolar-website`, introduced shared `github.com/bajor/github-workflows`,
and kept daily development on GitHub-backed Entire Trails (`--project gh/bajor`),
adding migration track `M01`–`M06` at the start of R1.

On 2026-12-18 [ADR-0074](docs/adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
and [ADR-0075](docs/adr/0075-r2-before-the-talk-and-one-rust-engine.md)
defined the R2 **modular on-device inference engine** in
`github.com/bajor/unpolar-inference` as the centerpiece of the June 2027 Data
Science Summit AI Edition talk (leaving R1 strictly untouched): a shared Rust
core with compile-time-selectable pluggable backend adapters (existing kernels
only, removing `llama.cpp`'s model layer in `ENG-05`/`ENG-06`), an independent
selectable tokenizer enforcing Single Vocab Ownership and 3-tier deterministic
compatibility checks (`TOK-02`), a declarative build configurator with
post-build `forbidden_links` verification (`BUILD-01`), a mandatory physical
`floor-ipad` Rust memory spike gate (`ENG-01`), and
`github.com/bajor/unpolar-performance` serving as the performance and
potential-degradation companion for R1 optimizations and (from R2) every
engine configuration of the device pool (`PERF-R2-02`, gate `PERF-13`,
[ADR-0076](docs/adr/0076-r2-engine-platforms-and-per-configuration-performance-matrix.md)).
On 2026-12-21 [ADR-0080](docs/adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md)
added Static Arena execution (`verify_plan` + `TrackingSystemAlloc` `0 B`
hot-path allocation), the calibrated TCB residual contract
(`contract/hardware-tcb.yaml`, blocking gate `TCB-01`), `FORM-02` (`Kani` +
`Miri` + `cargo-fuzz`), expanded 4-model `FORM-01` (`TLA+` via `/statechart`),
and anti-drift formal verification skills (`FV-01`..`FV-04`), keeping R1
untouched.

R1 inference gate: the [decision-runtime spike](docs/30-inference-placement.md#3010-the-decision-runtime-spike)
and its [physical-device protocol](docs/research/pico-mobile-protocol.md) for basal models inside Safari.
Its feasibility tier has passed on the floor Mac (`M-2026-12-09` Metal `2.49x–3.12x`),
the floor iPhone (`M-2026-11-27`), and inside the real `SafariWebExtensionHandler`
on the required mobile floor iPad Air M3 (`33.4` PASSED at `107.89 MiB` peak vs
`124 MiB` cap [`cap_headroom_mib = 16.11 MiB`] and `180.00 MiB` Jetsam limit
[`jetsam_headroom_mib = 72.11 MiB`], `0.00` diff vs app,
[M-2026-12-09](docs/measurements/2026-12-09-review-measurements/index.md),
[ADR-0072](docs/adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md));
the `pico-t` quantization/vocab benchmark (`071b`), production Swift `BasalRuntime`
qualifying tier (`078`), 6 GB RAM iPhone real-load Jetsam/`mmap` gate (`078p`),
and persistent macOS XPC service (`072m`) remain to execute in Group I.

## Start here

1. [Executive summary](docs/01-executive-summary.md): decisions, releases, top risks.
   The plan until June 2027: [ADR-0055](docs/adr/0055-inference-only-until-dss-2027.md), amended by [ADR-0075](docs/adr/0075-r2-before-the-talk-and-one-rust-engine.md).
2. [Product requirements](docs/02-product-business-architecture.md): REQ IDs.
3. [Repositories](docs/05-monorepo.md): the repository set, layout, module registry, impact analysis.
4. [Enforcement](docs/20-enforcement.md): every gate, hook and protected path.
5. [Inference profiles](docs/30-inference-placement.md) and [performance engineering](docs/29-device-performance.md): which model runs where, caps, gates, device coverage.
6. [Roadmap](docs/25-roadmap.md): free inference in R1; free imports in R2; collection and fine-tuning only in Premium, R2 or later ([ADR-0058](docs/adr/0058-premium-collection-and-training.md)).
7. [R1 agent backlog](docs/r1-delivery/README.md): ordered task cards grouped into small trail changes, from the monorepo and verification workflow to release, with inline behavioral specs (`<ID>-bdd`) verified inside each card via Swift Testing `@Test`, Vitest, and XCUITest ([inline test protocol](docs/r1-delivery/bdd-follow-ups.md)).
8. [R1 experiments](docs/33-r1-experiments.md): what to measure before the backlog builds on it, and what each failure changes in R1.
9. [Inference optimization program](docs/34-inference-optimization.md) and its [backlog](docs/optimization-delivery/README.md): from the baseline B0 on the stock engine to the talk, one measured experiment at a time.
10. [R2 agent backlog](docs/r2-delivery/README.md), after R1 and before the talk: the training framework in loops, from one run on a rented RunPod GPU to scheduled runs, with every released model tested on the two required floor devices (`floor-mobile` — iPad or iPhone — plus `floor-mac`, [ADR-0050](docs/adr/0050-runpod-training-and-device-tests.md), [ADR-0065](docs/adr/0065-single-mobile-floor-device.md)).
11. [Deterministic inference pipeline](docs/35-deterministic-inference.md), planned for free R2: the same inputs on one device repeat exactly; different devices/models may differ ([ADR-0061](docs/adr/0061-deterministic-inference-in-r2.md), [research](docs/research/0001-inference-nondeterminism.md), [track DTI](docs/r2-delivery/README.md#dti-deterministic-free-inference)).
    All evidence snapshots are listed in the [research index](docs/research/index.md).

## Index

| Area | Documents |
|---|---|
| Product and context | [01 summary](docs/01-executive-summary.md), [02 requirements](docs/02-product-business-architecture.md), [03 system context](docs/03-system-context.md) |
| Structure | [04 features](docs/04-component-architecture.md), [05 monorepo](docs/05-monorepo.md), [06 site plugins](docs/06-plugin-architecture.md), [07 contracts](docs/07-module-catalog-contracts.md) |
| Model and data | [08 models and training](docs/08-ml-architecture.md), [09 data and privacy](docs/09-data-architecture.md), [10 flows](docs/10-critical-data-flows.md), [11 versions](docs/11-versioning-architecture.md), [31 privacy, consent and legal notices](docs/31-privacy-consent-and-legal-notices.md), [32 secure training transfer and model delivery](docs/32-secure-training-model-delivery.md) |
| Decisions | [12 technology](docs/12-technology-decisions.md), [14 licensing](docs/14-licensing-strategy.md), [ADRs](docs/adr/) |
| Agents and verification | [17 Entire](docs/17-entire-architecture.md), [20 enforcement](docs/20-enforcement.md), [21 skills](docs/21-skills.md), [22 Apple tooling](docs/22-apple-verification.md), [23 feature map and formal checks](docs/23-feature-maps-and-formal-verification.md), [24 GitHub Actions](docs/24-github-actions-automation.md), [27 functional core](docs/27-functional-core-verification.md) |
| Performance and plan | [29 performance engineering](docs/29-device-performance.md), [30 inference profiles](docs/30-inference-placement.md), [18 risks](docs/18-risks-and-unknowns.md), [25 roadmap](docs/25-roadmap.md), [33 R1 experiments](docs/33-r1-experiments.md), [34 inference optimization](docs/34-inference-optimization.md) |
| Evidence | Measurements [M-2026-11-10](docs/measurements/2026-11-10-extension-memory-probe/index.md), [M-2026-11-11](docs/measurements/2026-11-11-extension-model-load/index.md) and [M-2026-11-24](docs/measurements/2026-11-24-decision-runtime-spike/index.md); research on [inference profiles](docs/research/2026-11-11-local-inference-profiles.md), [commercial use](docs/research/2026-11-11-commercial-use-legal-review.md), [basal on Apple devices](docs/research/2026-11-20-basal-on-apple-devices.md) and [measuring trained models](docs/research/2026-11-30-measuring-trained-models.md) |
| Reference | [glossary](docs/context/glossary.md), [config examples](docs/specs/index.md) |
| Reviews | [2026-11-14 architecture review](docs/research/2026-11-14-architecture-review.md): inconsistencies and blocking gaps, open. [2026-11-24 review](docs/research/2026-11-24-architecture-review.md): the decision runtime against measurement, open |

Agent instruction templates are in [agents/unpolar/](agents/unpolar/AGENTS.md)
for the product monorepo,
[agents/unpolar-inference/](agents/unpolar-inference/AGENTS.md) for the
inference repository ([ADR-0037](docs/adr/0037-inference-repository.md)),
[agents/unpolar-sites/](agents/unpolar-sites/AGENTS.md) for the sites
repository ([ADR-0038](docs/adr/0038-site-plugins-repository.md), [ADR-0068](docs/adr/0068-sites-repository-in-r1-and-github-releases.md)) and
[agents/unpolar-training/](agents/unpolar-training/AGENTS.md) for the training
repository (deferred to R2+, [ADR-0036](docs/adr/0036-separate-training-repository.md), [ADR-0055](docs/adr/0055-inference-only-until-dss-2027.md)); their
paths mirror where they will live.

## Conventions

Claims carry a tag:

- **[verified]**: backed by a linked source or an executed check.
- **[measured]**, **[computed]**: from a recorded measurement, or derived from
  one with the formula shown.
- **[design choice]**: proposed architecture.
- **[assumption]**: unmeasured; needs an experiment before it is relied on.
- **[user requirement]**: decided by the product owner.

Editing rules are in [AGENTS.md](AGENTS.md).
