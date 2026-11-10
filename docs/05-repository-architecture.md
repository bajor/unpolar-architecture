---
type: Architecture View
status: Proposed
---
# 5. Repository architecture

**[design choice]** Use one product repository, the existing architecture
repository, and existing shared infrastructure repositories. Repository boundaries
follow ownership and trust, not programming language. The active decision is
[ADR-0013](adr/0013-repository-boundaries.md).

## Inventory and selected boundaries

**[verified, 2026-11-09 UTC snapshot]** `entire repo list --project unpolar
--json` returned only `unpolar-architecture`. The product repositories described
by the earlier blueprint have not been created. GitHub inspection confirmed
[bajor/tools-configs](https://github.com/bajor/tools-configs) and
[bajor/buildkite-pipelines](https://github.com/bajor/buildkite-pipelines).
See the [audit record](26-audit-and-evidence.md) for evidence limits.

| Repository | Status | Owns | Must exclude |
|---|---|---|---|
| `et/unpolar/unpolar-architecture` | Existing | Requirements, ADRs, architecture, acceptance specifications, repository policy templates | Product implementation, operational credentials |
| `et/unpolar/unpolar` | Future bootstrap | Apple apps and Safari targets, browser adapters, contracts, local inference, self-hosted training, application verification | Premium services in V1, shared pipeline implementations |
| `bajor/tools-configs` | Existing; proposed skills source | Generic versioned engineering skills and their provenance | Application-specific scenarios and feature maps |
| `bajor/buildkite-pipelines` | Existing; selected pipeline source | Reusable Buildkite pipelines, check modules, trusted verification policy and evidence interfaces | Product behavior and app-specific test expectations |

Generic skills stay in the previously selected tools-configs source; reusable CI
stays in the explicitly selected buildkite-pipelines source. Only one canonical
implementation of each shared artifact may be promoted.
No new repository is required solely for contracts, site plugins, collection,
training, model weights, or taxonomy. Premium remains future scope, with no
placeholder service or repository created now.

## Product tree and independent release units

```text
Legend: / directory; --> permitted dependency; generated = reproducible output

unpolar/
  features/
    content-filtering/       domain/application/ui/adapters/contracts/tests
    feedback-collection/     domain/application/ui/adapters/contracts/tests
    filter-settings/         domain/application/ui/adapters/contracts/tests
    model-management/        domain/application/ui/adapters/contracts/tests
    device-sync/             domain/application/ui/adapters/contracts/tests
    local-training/          domain/application/ui/adapters/contracts/tests
  shared/                    owned, justified protocol/runtime primitives
  platforms/                 Apple/browser/trainer composition and manifests
  .engineering/              repository metadata and approved policy references
  .agents/skills/             pinned shared skills + verify-unpolar (local)
  .claude/skills/             generated links to canonical skill directories
  .buildkite/pipeline.yml     pinned reference + repository configuration only

feature domain --> its contracts + approved immutable shared primitives
feature adapters --> its application/domain + approved platform APIs
platform composition --> feature public contracts and construction surfaces
```

```mermaid
flowchart TB
  P[Platform composition] --> F[Feature public construction surface]
  F --> A[Feature application]
  A --> D[Pure feature domain]
  A --> C[Feature contracts]
  AD[Feature adapters] --> A
  D --> S[Owned immutable shared primitives]
```

A feature may contain Swift, TypeScript and Python subtargets beneath its single
root. Its tests, fixtures, UI, state-transition logic, data migrations and adapters
remain there. Build manifests outside the root enumerate target membership;
they contain composition metadata rather than business rules. There is no second
`src/ui`, `services`, `hooks`, or global test tree containing feature behavior.

Independent release manifests identify app/extension, browser package, contract
package, trainer and model artifacts. Each has its own version, dependency lock,
source closure and compatibility matrix. One Git repository does not require
one version, one build environment or one release date. Apple artifacts must
exclude trainer executables, Python environments, datasets and development secrets.
A native app release must succeed without running a training job.

## Dependencies and replacement

1. Define wire schemas and immutable domain types at their owning feature.
2. Publish only the contracts needed by another runtime or external consumer.
3. Generate bindings into an explicitly generated subtree inside that owner.
4. Wire features at platform composition roots; never import sibling internals.
5. Package cross-repository contracts as immutable, independently versioned
   artifacts. Consumers pin version and digest, not a floating branch.

Replace a site adapter, inference runtime, local store or training implementation
by passing its published contract-conformance suite. Do not introduce a plugin
framework, provider registry service or cross-repository runtime dependency merely
to permit a future replacement.

**Trade-offs:** the monorepo increases the importance of complete dependency
analysis, isolated build inputs and small reviews. Training runs on a separate
worker pool and receives no app-signing authority. Shared pipeline and skill
updates require independent promotion; product agents cannot alter their own gates.

**Acceptance:** [ownership and dependency gates](20-enforcement-matrix.md) detect
unregistered source, cross-feature access, cycles, trainer code in an Apple bundle
and a missing pinned external contract. The product repository is not bootstrapped
until [section 25](25-infrastructure-roadmap.md) prerequisites pass.
