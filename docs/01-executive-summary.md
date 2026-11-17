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

1. **The user defines the filter.** Content stays revealable
   ([section 2.0](02-product-business-architecture.md#20-product-intent-and-user-control)).
2. **Local and private.** No browsing data leaves the device without explicit
   consent ([section 31](31-privacy-consent-and-legal-notices.md)).
3. **Performance is correctness.** Hard memory and size caps per platform,
   checked from pre-commit to the device lab and enforced again at runtime
   ([section 29](29-device-performance.md)).
4. **Mechanical enforcement.** Every rule has a gate that agents cannot weaken
   without a human unblock ([section 20](20-enforcement.md)).
5. **Few features, rock solid.** A release adds capability only after the
   previous one passes its gates.

## Decisions

| Decision | Result | Where |
|---|---|---|
| Repository structure | One product monorepo `et/unpolar/unpolar`; generic skills and CI checks pinned from two shared GitHub repositories | [5](05-monorepo.md), [ADR-0019](adr/0019-product-monorepo.md) |
| Impact analysis | The `modules.yaml` registry drives `make impact`, git hooks and Buildkite `if_changed` | [5.5](05-monorepo.md#55-affected-closure), [24](24-buildkite-automation.md) |
| Threat model | Agents are careless, not malicious: standard gates plus protected paths that a human unblocks | [20](20-enforcement.md), [ADR-0020](adr/0020-careless-agent-threat-model.md) |
| Local and CI parity | The same `make` targets run in harness hooks, pre-commit, pre-push and Buildkite | [20.2](20-enforcement.md#202-layers) |
| Code style | Feature colocation; pure immutable domain in Swift; thin TypeScript adapters; zero source comments | [4](04-component-architecture.md), [27](27-functional-core-verification.md) |
| Performance | Hard caps, a memory ledger, deterministic work counts, host and device benchmarks, a runtime governor | [29](29-device-performance.md), [ADR-0024](adr/0024-performance-as-correctness.md) |
| Devices | Restricted only by App Store settings, to Apple silicon Macs and gaming-tier iPhones and iPads; no in-app device check. Tested on iPhone Air, iPad Air M3 and MacBook Air M4 | [29.5](29-device-performance.md#295-device-coverage), [ADR-0026](adr/0026-app-store-device-restriction.md) |
| Inference profiles | Both run in the Safari extension handler with weights mapped read-only. iPhone and iPad: a compact multilingual encoder on Core ML CPU. Mac: basal-omni-pico on llama.cpp CPU, with the encoder as screen and fallback | [30](30-inference-placement.md), caps in [29.3](29-device-performance.md#293-budgets-and-hard-caps), [ADR-0022](adr/0022-inference-placement.md) |
| Request budget | The Mac model receives no prompt: training bakes its task in. Each Mac model ships a request budget, and no budget number is set before a measurement spike | [30.10](30-inference-placement.md#3010-request-budget-post-limit-request-size-and-parallelism), [ADR-0031](adr/0031-baked-classifier-no-prompt.md) |
| Training | Only the Mac model is trained or fine-tuned; the iPhone and iPad model is distilled, pruned and quantized from it, never trained on labels | [8.10](08-ml-architecture.md#810-one-training-derived-ios-model), [ADR-0025](adr/0025-one-training-derived-ios-model.md) |
| Model quality | Not evaluated or compared, and nobody labels data; every model passes the same device checks, and the user can reveal, roll back or remove it | [8.2](08-ml-architecture.md#82-what-replaces-evaluation), [ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md) |
| Price and openness | Free, permanently; Premium managed fine-tuning is the only paid offer. Apache-2.0 except Premium code, which is closed and built only after R1 to R3. Users can train models themselves and import them | [2.1](02-product-business-architecture.md#21-the-two-operating-modes), [ADR-0027](adr/0027-free-app-closed-premium-service.md) |
| Privacy and consent | The developer receives no user data; captured text is redacted on the device before storage; one mandatory agreement before first use; every export and upload is confirmed | [31](31-privacy-consent-and-legal-notices.md) |
| Sites | One bundled site plugin per website, X and YouTube first; every site starts off and the user turns each one on or off in the extension popup or the app | [6](06-plugin-architecture.md), [ADR-0028](adr/0028-site-plugins-and-site-choice.md) |
| Licensing | Only inputs usable commercially without anybody's approval | [14](14-licensing-strategy.md#commercial-use-register) |

## Releases

| Release | Scope |
|---|---|
| R1 | Apps and local collection only: consent, X/YouTube site controls, minus/undo, redaction, storage, viewing, removal and statistics |
| R2 | Local inference, dim/reveal, compatible prebuilt bundled defaults, validated model import, choice and rollback |
| R3 | Optional sync, consented export, dataset-tuned models and the complete self-hosted training/derivation framework |

The releases order delivery so that each can be solid before the next starts;
every requirement in [section 2](02-product-business-architecture.md) is kept.
Modules and requirements per release:
[section 25.4](25-roadmap.md#254-releases-after-bootstrap).

## Top risks

Compatible prebuilt defaults are an unresolved R2 prerequisite, not a reason to
move training into R1 or R2 ([release boundary](25-roadmap.md#254-releases-after-bootstrap)).

1. Device evidence is partial: both profile models ran in the handler within
   the caps, with synthetic inputs. Follow-up runs, energy and real text remain
   ([section 30.9](30-inference-placement.md#309-measurements-and-decisions-still-needed)).
2. macOS reports a handler memory limit that it did not enforce in the test;
   the Mac cap assumes it can be enforced.
3. Model quality is never measured, by the owner's decision.
4. The App Store also admits Apple silicon devices weaker than the tested
   ones. They are unmeasured and rely on the caps, the governor and fail-open
   behavior ([section 29.5](29-device-performance.md#295-device-coverage)).

Full register: [section 18](18-risks-and-unknowns.md).

**Status:** documentation only. No product code, CI pipeline, device lab or
benchmark harness exists yet.
