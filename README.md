# unpolar architecture

Architecture for unpolar: an open-source, privacy-preserving Safari extension
and Apple app that lets each person reduce content they themselves find
polarizing or unwanted. The user defines the filter; the authors do not.
[Product requirements](docs/02-product-business-architecture.md#20-product-intent-and-user-control)
are authoritative.

**Status (2026-11-10):** proposed architecture, under review. No product code
exists. Nothing is merged. After approval this content moves into the product
monorepo `et/unpolar/unpolar` as `docs/architecture/` ([roadmap](docs/25-roadmap.md)).

## Start here

1. [Executive summary](docs/01-executive-summary.md): decisions, releases, top risks.
2. [Product requirements](docs/02-product-business-architecture.md): REQ IDs.
3. [Monorepo](docs/05-monorepo.md): repositories, layout, module registry, impact analysis.
4. [Enforcement](docs/20-enforcement.md): every gate, hook and protected path.
5. [Inference profiles](docs/30-inference-placement.md) and [performance engineering](docs/29-device-performance.md): which model runs where, caps, gates, device coverage.
6. [Roadmap](docs/25-roadmap.md): Phase 0 measurement and bootstrap PRs.

## Index

| Area | Documents |
|---|---|
| Product and context | [01](docs/01-executive-summary.md), [02](docs/02-product-business-architecture.md), [03](docs/03-system-context.md) |
| Structure | [04 features](docs/04-component-architecture.md), [05 monorepo](docs/05-monorepo.md), [06 site plugins](docs/06-plugin-architecture.md), [07 contracts](docs/07-module-catalog-contracts.md) |
| Model and data | [08 model assurance](docs/08-ml-architecture.md), [09 data and privacy](docs/09-data-architecture.md), [31 privacy, consent and legal notices](docs/31-privacy-consent-and-legal-notices.md), [32 secure training transfer and model delivery](docs/32-secure-training-model-delivery.md), [10 flows](docs/10-critical-data-flows.md), [11 versions](docs/11-versioning-architecture.md) |
| Decisions | [12 technology](docs/12-technology-decisions.md), [14 licensing](docs/14-licensing-strategy.md), [ADRs](docs/adr/) |
| Agents and verification | [17 Entire](docs/17-entire-architecture.md), [20 enforcement](docs/20-enforcement.md), [21 skills](docs/21-skills.md), [22 Apple tooling](docs/22-apple-verification.md), [23 feature map and formal checks](docs/23-feature-maps-and-formal-verification.md), [24 Buildkite](docs/24-buildkite-automation.md), [27 functional core](docs/27-functional-core-verification.md) |
| Performance and plan | [30 inference profiles](docs/30-inference-placement.md), [29 performance engineering](docs/29-device-performance.md), measurements [M-2026-11-10](docs/measurements/2026-11-10-extension-memory-probe/index.md) and [M-2026-11-11](docs/measurements/2026-11-11-extension-model-load/index.md), [research](docs/research/2026-11-11-local-inference-profiles.md), [25 roadmap](docs/25-roadmap.md), [18 risks](docs/18-risks-and-unknowns.md) |
| Reference | [glossary](docs/context/glossary.md), [config examples](docs/specs/index.md) |
| Reviews | [2026-11-14 architecture review](docs/research/2026-11-14-architecture-review.md): inconsistencies and blocking gaps, open |

Agent instruction templates for the product monorepo are in
[agents/unpolar/](agents/unpolar/AGENTS.md); their paths mirror where they will
live in `unpolar`.

## Conventions

- **[verified]**: backed by a linked source or an executed check.
- **[design choice]**: proposed architecture.
- **[assumption]**: unmeasured; needs an experiment before it is relied on.

One home per fact; requirement IDs only in docs/02; text diagrams at most 80
columns with a legend; no invented benchmark numbers; files under 1,000 lines.
