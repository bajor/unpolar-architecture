---
type: Architecture View
status: Proposed
---
# 1. Executive summary

**[design choice]** unpolar is a reversible, user-controlled filter for
polarizing, radicalizing, propagandistic and manipulative content in Safari on
iPhone, iPad and Mac. The user defines what to reduce; the authors impose no
universal censor. Inference runs on the device.

**[user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
The project's goal is **technical reputation earned through the best achievable
local inference performance on iOS/iPadOS and macOS**; revenue is not a goal.
The core story for the project and the June 2027 Data Science Summit (DSS) talk
is: *"A decision model inside a Safari extension on iPad, within the 124 MiB
limit, with every optimization measured."*

Exactly **three** releases exist (**R1**, **R2**, **R3**; no releases exist
after R3):
- **R1 (unchanged):** local inference filtering on iOS/iPadOS and macOS Safari
  plus uniform removable site defaults (`x`, `instagram`) and user-pasted
  declarative site documents with `(i)` AI authoring instructions
  ([ADR-0055](adr/0055-inference-only.md),
  [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md),
  [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)).
- **R2 — Performance research:** reports only (zero product or engine code
  changes), measuring where time and memory go (`O01`–`O04`, `O13`), auditing
  `github.com/bajor/open-source-inference-engines` (`R2-01`), and delivering an
  owner-approved final ranking report with an evidence-backed recommendation on
  whether to write a Rust engine (`R2-02`).
- **R3 — Decision and optimizations:** opens with owner gate `R3-DEC-01`
  (deciding from `R2-02` whether to write a Rust engine or optimize `llama.cpp`
  with upstreamable patches, recorded in an ADR — rescinding `ADR-0075`'s
  pre-committed Rust requirement) and `R3-DEC-02` (reconciling the backlog for
  the chosen branch), runs the R2-ranked Apple optimization experiments
  (`O05`–`O15`; screened on `homelab`, adopted only after physical Apple
  measurement), and adds custom dense model import (`BYOM-01`..`BYOM-07`,
  `077`, `FV-04`) and optional Core ML ANE (`ANE-01`) **after** optimizations
  (`O15`) so they never block the June 2027 DSS talk.

All releases are 100% free and open source (Apache-2.0). No release has paid or
Premium features, subscriptions, user data collection or telemetry, iCloud
sync, model training or fine-tuning, or non-Apple product platforms (no CUDA,
Windows, Android, Chrome, Firefox, or Linux product builds; Linux `homelab`
remains a test/CI/tooling host only)
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

All production code is written by coding agents. Humans approve requirements
and decisions and review evidence. The architecture therefore puts correctness
in mechanisms that fail on their own: compilers in strict modes, linters,
tests, a module registry, and CI gates that agents cannot weaken without a
human unblocking the build.

## Core principles

1. **The user writes the filters.** Each filter is a question for the model,
   the answers that hide an item and a threshold; content stays revealable
   ([section 2.0](02-product-business-architecture.md#20-product-intent-and-user-control)).
2. **Local and private.** Zero user data leaves the device in any release; the
   app stores no browsed content beyond the decision cache
   ([section 31](31-privacy-consent-and-legal-notices.md)).
3. **Performance is correctness.** Hard memory and size caps per Apple
   platform, checked from pre-commit to the device lab and enforced again at
   runtime ([section 29](29-device-performance.md)).
4. **Primitives and extensibility (guidance, no gate).** Small primitives with
   clear contracts (site, filter, model, engine behind `DecisionEngine` /
   `DecisionKit`); performance wins on conflict
   ([section 2.0](02-product-business-architecture.md#20-product-intent-and-user-control)).
5. **Mechanical enforcement.** Every mandatory rule has a gate that agents
   cannot weaken without a human unblock ([section 20](20-enforcement.md)).
6. **Few features, rock solid.** A release adds capability only after the
   previous one passes its gates.

## Decisions

| Decision | Result | Where |
|---|---|---|
| Repository structure | One product monorepo `github.com/bajor/unpolar`; the live architecture orchestrator `github.com/bajor/unpolar-architecture` (pinned by `architecture.lock.json`, [ADR-0067](adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)); the decision engine and model import contract in `github.com/bajor/unpolar-inference` (pinned by tag with public HTTPS assets); bundled R1 site plugins (`x` and `instagram`) plus the R1 `format: 1` site-document contract, `documents/`, and `site-document-engine` ([ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)) in `github.com/bajor/unpolar-sites` (pinned in `pnpm-lock.yaml`, [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md)); `github.com/bajor/unpolar-post-training` used strictly for R1 weight-preserving BF16 vocab trim + single-step Q4 quantization ([ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md); post-R1 training withdrawn by [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)); generic skills and CI checks pinned from two shared GitHub repositories; and the open limits/performance page at `github.com/bajor/unpolar-performance` (`PERF-12`) | [5](05-monorepo.md), [ADR-0019](adr/0019-product-monorepo.md), [ADR-0037](adr/0037-inference-repository.md), [ADR-0038](adr/0038-site-plugins-repository.md), [ADR-0067](adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md), [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md), [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md) |
| Impact analysis | The `modules.yaml` registry drives `make impact`, git hooks and the GitHub Actions `plan` job | [5.5](05-monorepo.md#55-affected-closure), [24](24-github-actions-automation.md) |
| Threat model | Agents are careless, not malicious: standard gates plus protected paths that a human unblocks | [20](20-enforcement.md), [ADR-0020](adr/0020-careless-agent-threat-model.md) |
| Local and CI parity | The same `make` targets run in harness hooks, pre-commit, pre-push and GitHub Actions; Linux-testable checks offload to `homelab` over Rex ([ADR-0100](adr/0100-mac-free-rust-and-rex-linux-offload.md)) | [20.2](20-enforcement.md#202-layers), [ADR-0100](adr/0100-mac-free-rust-and-rex-linux-offload.md) |
| Code style | Feature colocation; pure immutable domain in Swift; thin TypeScript adapters; no inline lint/type suppressions (`LINT-01`, [ADR-0064](adr/0064-architecture-review-hardening.md)) | [4](04-component-architecture.md), [27](27-functional-core-verification.md) |
| Performance | Hard caps, a memory ledger, deterministic work counts, host and device benchmarks, a runtime governor; `homelab` screens hypotheses, Apple hardware decides adoption | [29](29-device-performance.md), [34](34-inference-optimization.md), [ADR-0024](adr/0024-performance-as-correctness.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md) |
| Devices | Restricted only by Apple distribution settings (TestFlight in R1, App Store post-R1; [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)), to Apple silicon Macs and gaming-tier iPhones and iPads; no in-app device check. Required physical floor devices: `floor-mobile` (`iPhone Air` first, `iPad Air M3` fallback per [ADR-0099](adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md)) plus `floor-mac` (`MacBook Air M4`) | [29.5](29-device-performance.md#295-device-coverage), [ADR-0026](adr/0026-app-store-device-restriction.md), [ADR-0065](adr/0065-single-mobile-floor-device.md), [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md), [ADR-0099](adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md) |
| Models and engine | R1 runs basal defaults (`basal-omni-pico` on macOS, `pico-t` on iOS/iPadOS) using prompt-format-2 in a Swift runtime over `llama.cpp` (`DecisionKit` behind `DecisionEngine`). R2 researches performance without changing code; R3 opens with `R3-DEC-01` deciding whether to build a Rust engine or optimize `llama.cpp`, then runs Apple optimizations (`O05`–`O15`) and adds custom dense BYOM (`BYOM-01`..`BYOM-07`, `077`) and optional Core ML ANE (`ANE-01`) after `O15` | [30](30-inference-placement.md), [34](34-inference-optimization.md), [36](36-custom-model-verification-and-import.md), [ADR-0032](adr/0032-basal-runtime-prompts.md), [ADR-0037](adr/0037-inference-repository.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md) |
| Inference profiles | Weights mapped read-only on `llama.cpp` with Accelerate in R1: on iPhone and iPad, CPU-only inside `SafariWebExtensionHandler` (`pico-t`, `124 MiB` cap, `< 115 MiB` real-load gate); on macOS, Metal inside a persistent XPC service (`app.unpolar.macos.inference-xpc`, stock `basal-omni-pico`, `730 MiB` cap) behind unchanged `InferencePort` / `DecisionEngine` ([ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)). Optional Core ML / ANE (`MLState`) backend stays in R3 after `O15` | [30](30-inference-placement.md), caps in [29.3](29-device-performance.md#293-budgets-and-hard-caps), [ADR-0022](adr/0022-inference-placement.md), [ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md) |
| Filters and prompts | The user writes at most one filter for each registrable domain (`www.example.com` and `example.com` share one), and a new one replaces it; each domain's filter holds up to **three** questions on iPhone and iPad and up to **nine** on the Mac ([ADR-0066](adr/0066-three-ios-nine-macos-questions.md)), each with 2 to 5 answers they edit, one or several of which hide an item; each item is asked those questions in order at run time (stopping early on first cover), and each device keeps its own filters, never synced. No prompt is baked into a model and nothing is shortened for speed | [30.5](30-inference-placement.md#305-filters-at-inference), [ADR-0033](adr/0033-user-filters-with-gates.md), [ADR-0042](adr/0042-site-filters-with-answer-choices.md), [ADR-0045](adr/0045-one-filter-per-domain.md), [ADR-0056](adr/0056-filters-stay-on-their-device.md), [ADR-0066](adr/0066-three-ios-nine-macos-questions.md) |
| Dim threshold in the editor | Keep the summed dim-answer probabilities, not the highest-answer rule; the user sets each question's threshold beside accessible help, and every question must have a dim and a non-dim answer | [ADR-0060](adr/0060-summed-dim-probability-and-threshold-help.md), [card 074](r1-delivery/tasks/074-filter-editor-and-try-it.md) |
| Training | **Withdrawn permanently ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).** No release trains or fine-tunes models. R1's weight-preserving BF16 vocab trim + single-step Q4 quantization (`071c`–`071g`, [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)) is not training and stays unchanged in R1 | [8.10](08-ml-architecture.md#810-one-training-derived-ios-model), [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md) |
| Price and openness | 100% free and open source (Apache-2.0) in every release (R1–R3), with zero paid/Premium features, zero subscriptions, zero accounts, and zero private build dependencies | [2.1](02-product-business-architecture.md#21-one-free-product), [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md) |
| Privacy and consent | Zero user data collection, zero telemetry, and zero iCloud sync in any release (`Data Not Collected`); one mandatory agreement before first use | [31](31-privacy-consent-and-legal-notices.md), [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md) |
| Sites | Uniform removable site adapters from R1 ([ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)): bundled X and Instagram defaults ([ADR-0062](adr/0062-r1-bundles-x-and-instagram.md)) plus the `format: 1` site-document contract, `documents/`, and `site-document-engine`, authored in `github.com/bajor/unpolar-sites` and pinned in `pnpm-lock.yaml` ([ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md)). Users can remove any site (including bundled defaults), paste a declarative JSON site document for any domain (at most one active adapter per `RegistrableDomain`, with `(i)` AI authoring instructions under `URL-01`), or click **Restore defaults**; the app downloads and executes nothing | [6](06-plugin-architecture.md), [ADR-0028](adr/0028-site-plugins-and-site-choice.md), [ADR-0035](adr/0035-imported-site-plugins.md), [ADR-0038](adr/0038-site-plugins-repository.md), [ADR-0041](adr/0041-sites-on-by-default.md), [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md), [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md) |
| Licensing | Only inputs usable commercially without anybody's approval | [14](14-licensing-strategy.md#commercial-use-register) |

## Releases

| Release | Scope |
|---|---|
| R1 | Apps and local filtering plus primitive imported sites ([ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)): the agreement, uniform removable X and Instagram defaults with **Restore defaults** ([ADR-0062](adr/0062-r1-bundles-x-and-instagram.md)), user-pasted declarative site documents with `(i)` AI authoring instructions (`080`–`082a`, `SITE-02`, `URL-01`), local inference, user filters with their filter gates and "Try it" on typed text, dim/reveal and compatible prebuilt bundled defaults (plus late-R1 weight-preserving BF16 vocab trim + Q4 quantization `071c`–`071g`, [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)), concluding with an authorized **TestFlight external beta** release and static testing invitations on `https://unpolar.app/` ([ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)) and frozen baseline `065a` |
| R2 | **Performance research ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)):** reports only (zero product or engine code changes) — baseline & cost model (`O01`), time profile (`O02`), bound analysis (`O03`), handler memory map (`O04`), cold-vs-warm diagnostic (`O13`), `open-source-inference-engines` review (`R2-01`), and owner-approved final report ranking areas and recommending whether to build a Rust engine (`R2-02`) |
| R3 | **Decision and optimizations — plus BYOM/ANE after optimizations ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)):** owner decision on Rust vs `llama.cpp` (`R3-DEC-01`, ADR) and backlog reconciliation (`R3-DEC-02`); R2-ranked Apple optimization experiments (`O05`–`O15`; with conditional `ENG-*`/`FV-01..03` if Rust is chosen, or upstreamable `llama.cpp` patches otherwise), screened on `homelab` and accepted only after physical Apple measurement; followed after `O15` (non-blocking for the June 2027 DSS talk) by custom dense model import (`BYOM-01`..`BYOM-07`, `077`, `FV-04`) and optional Core ML ANE (`ANE-01`). No releases exist after R3 |

Modules and requirements per release:
[section 25.4](25-roadmap.md#254-releases-after-bootstrap).

## Top risks

Compatible prebuilt defaults are an unresolved R1 prerequisite
([release boundary](25-roadmap.md#254-releases-after-bootstrap)).

1. Device evidence is partial: every floor device has app-process rows
   ([M-2026-11-27](measurements/2026-11-27-floor-iphone/index.md)), Mac Metal
   measured `337.1 ms` / `224.9 MiB` for 3 filters, and **experiment `33.4` inside
   the real `SafariWebExtensionHandler` passed on `iPad Air M3`** (`107.89 MiB`
   peak vs `124 MiB` product cap and `180.00 MiB` Jetsam limit,
   [M-2026-12-09](measurements/2026-12-09-review-measurements/index.md), **[measured]**).
   Still open in R1: `071b` quant/vocab benchmark, `078`/`072m` production
   qualification, `078p` real-load Jetsam/`mmap` gate, `079` energy, and `33.6`
   scroll arrival rate
   ([section 30.10](30-inference-placement.md#3010-the-decision-runtime-spike)).
2. Each item costs its state prefill once plus each asked question of its
   domain's filter (up to **3** on iOS/iPadOS and up to **9** on macOS,
   [ADR-0066](adr/0066-three-ios-nine-macos-questions.md)): `967.08 ms` prefill
   + `192.51 ms`/question on the floor iPad Safari handler (`~1,545 ms` for 3
   questions, **[computed from measured `M-2026-12-09`]**) and `~47 ms`/marginal
   question on floor Mac Metal (`~620–720 ms` for 9 questions, **[computed]**)
   against the owner's 5 s target ([ADR-0057](adr/0057-five-seconds-per-post.md)).
3. macOS reports a handler memory limit that it did not enforce in the test;
   the Mac cap assumes it can be enforced.
4. `homelab` (`x86_64` Ryzen 5 2600X) cannot measure ARM `dotprod`/`i8mm`/`sme`,
   Apple Accelerate/AMX, or Apple Metal; every `homelab` timing is a hypothesis
   until verified on physical Apple hardware.
5. Store and TestFlight settings also admit Apple silicon devices weaker than
   the tested ones. They are unmeasured and rely on the caps, the governor and
   fail-open behavior ([section 29.5](29-device-performance.md#295-device-coverage)).

Full register: [section 18](18-risks-and-unknowns.md).

**Status:** active R1 delivery in progress ([r1-delivery/README.md](r1-delivery/README.md));
`github.com/bajor/unpolar-architecture` stays permanently live as the
project-wide orchestrator per
[ADR-0067](adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md).
