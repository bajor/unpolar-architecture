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

## Decisions

| Decision | Result | Where |
|---|---|---|
| Repository structure | One product monorepo `et/unpolar/unpolar`; generic skills and CI checks pinned from two shared GitHub repositories | [5](05-monorepo.md), [ADR-0019](adr/0019-product-monorepo.md) |
| Impact analysis | `modules.yaml` registry drives `make impact`, git hooks and Buildkite `if_changed` | [5.5](05-monorepo.md#55-affected-closure), [24](24-buildkite-automation.md) |
| Threat model | Agents are careless, not malicious: standard gates plus human-unblocked protected paths, no custom trusted-collector service | [20](20-enforcement.md), [ADR-0020](adr/0020-careless-agent-threat-model.md) |
| Local and CI parity | Same `make` targets in harness hooks, pre-commit, pre-push and Buildkite | [20.2](20-enforcement.md#202-layers) |
| Code style | Feature colocation; pure immutable domain in Swift; thin TypeScript adapters; zero source comments | [4](04-component-architecture.md), [27](27-functional-core-verification.md) |
| Performance | Measured latency, memory and energy budgets on physical devices; PR, nightly and release tiers | [29](29-device-performance.md) |
| Device floor | Oldest device class meeting the budgets; enforced with App Store capability keys before the first external build | [29.5](29-device-performance.md#295-supported-device-floor-and-app-store-gating), [ADR-0021](adr/0021-device-floor-and-energy-budgets.md) |
| Inference placement | Small student model distilled from basal-2.0-max runs in the Safari extension process; the containing app only prepares it; basal models stay off-device | [30](30-inference-placement.md), [ADR-0022](adr/0022-inference-placement.md) |
| Model quality | Independent evaluation is a separate release gate | [8](08-ml-architecture.md) |

## Releases

| Release | Scope |
|---|---|
| R1 | Safari extension on iOS, iPadOS and macOS; small fixed site list; bundled starting student model; dim and reveal; thresholds; local minus/undo capture |
| R2 | CloudKit sync, export, dataset-tuned starting model, validated model import and rollback |
| R3 | Self-hosted personal training against confirmed criteria |

All requirements in [section 2](02-product-business-architecture.md) are kept;
the release table orders delivery so each release can be solid before the next
starts. Details: [section 25.4](25-roadmap.md#254-releases-after-bootstrap).

## Top risks

1. The device must run a student small enough for the Safari extension process
   (basal-2.0-mini needs at least 1.1 GB); whether such a student is accurate
   enough is unmeasured. Phase 0 measures this before feature work.
2. The device floor cannot be tightened after the first App Store release.
3. Model quality on the six supplied dimensions is unmeasured.

Full register: [section 18](18-risks-and-unknowns.md).

**Status:** documentation only. No product code, CI pipeline, device lab or
benchmark exists yet. No PR is merged.
