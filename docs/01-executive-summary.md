---
type: Architecture View
status: Proposed
---
# 1. Executive summary

**[design choice]** unpolar is a reversible, user-controlled filter for
polarizing, radicalizing, propagandistic and manipulative content in Safari on
iPhone, iPad and Mac. The user defines what to reduce; the authors impose no
universal censor. Inference runs on the device. Premium cloud training is
excluded from V1.

All production code will be written by coding agents. Humans approve
requirements and decisions and review evidence. The architecture therefore puts
correctness in mechanisms that fail on their own: compilers in strict modes,
linters, tests, a module registry, and CI gates that the agent cannot weaken
without a human unblocking the build.

## Core principles

1. **The user defines the filter.** Authors impose no universal censor; content
   stays revealable (section 2).
2. **Local and private.** Inference runs on the device; no browsing data
   leaves it without explicit consent.
3. **Performance is correctness.** Hard memory and size caps per platform,
   checked at every layer from pre-commit to the device lab and enforced again
   at runtime ([section 29](29-device-performance.md), [ADR-0024](adr/0024-performance-as-correctness.md)).
4. **Mechanical enforcement.** Every rule has a gate that agents cannot weaken
   without a human unblock ([section 20](20-enforcement.md)).
5. **Few features, rock solid.** Releases add capability only after the
   previous one passes its gates.

## Decisions

| Decision | Result | Where |
|---|---|---|
| Repository structure | One product monorepo `et/unpolar/unpolar`; generic skills and CI checks pinned from two shared GitHub repositories | [5](05-monorepo.md), [ADR-0019](adr/0019-product-monorepo.md) |
| Impact analysis | `modules.yaml` registry drives `make impact`, git hooks and Buildkite `if_changed` | [5.5](05-monorepo.md#55-affected-closure), [24](24-buildkite-automation.md) |
| Threat model | Agents are careless, not malicious: standard gates plus human-unblocked protected paths, no custom trusted-collector service | [20](20-enforcement.md), [ADR-0020](adr/0020-careless-agent-threat-model.md) |
| Local and CI parity | Same `make` targets in harness hooks, pre-commit, pre-push and Buildkite | [20.2](20-enforcement.md#202-layers) |
| Code style | Feature colocation; pure immutable domain in Swift; thin TypeScript adapters; zero source comments | [4](04-component-architecture.md), [27](27-functional-core-verification.md) |
| Performance | Hard caps, memory ledger, deterministic work counts, host and device benchmarks, runtime governor | [29](29-device-performance.md) |
| Devices | Restricted only at the App Store: Apple silicon Macs, and iPhones and iPads at Apple's gaming tier (iPhone 15 Pro class, M1 iPads and later); no in-app device check. Tested on iPhone Air, iPad Air M3 and MacBook Air M4 | [29.5](29-device-performance.md#295-device-coverage), [ADR-0026](adr/0026-app-store-device-restriction.md) |
| Inference profiles | iOS: compact multilingual encoder on Core ML CPU (cap 32 MB artifact, 130 MB peak; measured peak 11.7 MB). Mac: basal-omni-pico on llama.cpp CPU (cap 900 MB artifact, 730 MB peak; measured peak 414 MB) with the encoder as screen and fallback. Both in the Safari extension handler, weights mapped read-only |
| WebAssembly | Not adopted in R1: tokenization and inference stay native, because WASM cannot map weights, the extension's JavaScript process has no measured limit and policy needs the native handler anyway. A gated candidate for the iOS encoder is specified; a spike decides it | [30.11](30-inference-placement.md#3011-webassembly-evaluated-not-adopted-in-r1), [ADR-0032](adr/0032-wasm-candidate-backend.md), WASM-01 |
| Request budget | Each Mac model ships a budget bound to its tokenizer and wrapper: a post token limit, the request size and the parallel sequences. The model receives no prompt: its task is baked in by training ([ADR-0031](adr/0031-baked-classifier-no-prompt.md)). The item text is cut to its first tokens in training and inference, no request exceeds the limit, and no number is set before a measurement spike | [30.10](30-inference-placement.md#3010-request-budget-post-limit-request-size-and-parallelism), [ADR-0031](adr/0031-baked-classifier-no-prompt.md), BUDGET-01 to BUDGET-03 |
| Training | Only the Mac model is trained or fine-tuned; the iOS model is distilled, pruned and quantized from it, never trained on labels | [8.10](08-ml-architecture.md#810-one-training-derived-ios-model), [ADR-0025](adr/0025-one-training-derived-ios-model.md) | [30](30-inference-placement.md), [ADR-0022](adr/0022-inference-placement.md) |
| Price and openness | Free, permanently; Premium managed fine-tuning is the only paid offer. Apache-2.0 open source except all Premium code, which is closed and built only after R1 to R3. Users can fine-tune pico-based models themselves and import them | [2.1](02-product-business-architecture.md#21-the-two-operating-modes), [30.4](30-inference-placement.md#decision-contract-and-user-imported-models), [ADR-0027](adr/0027-free-app-closed-premium-service.md) |
| Privacy and consent | The developer receives no user data; captured text is redacted on the device before storage; the user accepts one mandatory agreement before first use that explains everything, including that marks can reveal political views; exports and uploads are confirmed each time | [31](31-privacy-consent-and-legal-notices.md) |
| Sites | One bundled site plugin per website, X and YouTube first; the user turns each site on or off in the extension popup or the app, every site starts off, and Safari's own per-site access stays separate | [6](06-plugin-architecture.md), [ADR-0028](adr/0028-site-plugins-and-site-choice.md) |
| Model quality | Not evaluated or compared, and nobody labels data; every model passes the same device checks, and the user can reveal, roll back or remove it | [8](08-ml-architecture.md), [ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md) |
| Licensing | Only inputs approved for commercial use: pico, basal-omni naming LLM, e5-small, MIT/BSD/Apache tools, CC0 and CC BY data; basal-2.0 (Bielik terms) and non-commercial datasets excluded | [14](14-licensing-strategy.md#commercial-use-register), LIC-01 |

## Releases

| Release | Scope |
|---|---|
| R1 | Safari extension on iOS, iPadOS and macOS; site plugins for X and YouTube, each turned on or off by the user; bundled profile models (pico on Mac, its derived encoder on iOS); dim and reveal; local minus/undo capture |
| R2 | CloudKit sync, export, dataset-tuned starting model, validated model import and rollback |
| R3 | Self-hosted personal training: categories from LLM-named clusters of the user's collected rows |

All requirements in [section 2](02-product-business-architecture.md) are kept;
the release table orders delivery so each release can be solid before the next
starts. Details: [section 25.4](25-roadmap.md#254-releases-after-bootstrap).

## Top risks

1. Device evidence is partial: the iOS encoder shape and pico on Mac ran in
   the handler within the caps, with synthetic inputs; iPhone and Mac
   follow-up runs, energy and real text remain
   ([section 30.9](30-inference-placement.md#309-measurements-and-decisions-still-needed)).
2. macOS reports a 1,000 MiB handler limit that was not enforced in the test;
   the Mac cap assumes it can be.
3. Model quality on the six supplied dimensions is unmeasured.
4. The App Store also admits Apple silicon devices weaker than the tested
   ones (iPhone 15 Pro and 16, M1 and M2 iPads, M1 to M3 Macs); they are
   unmeasured and rely on the caps, the governor and fail-open behavior
   ([section 29.5](29-device-performance.md#295-device-coverage)).

Full register: [section 18](18-risks-and-unknowns.md).

**Status:** documentation only. No product code, CI pipeline, device lab or
benchmark exists yet. No PR is merged.
