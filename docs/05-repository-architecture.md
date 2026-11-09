# 5. Repository Architecture

## 5.1 Recommended repository list

Five public repositories in V1 under **one** Entire project (`unpolar`),
plus one future placeholder. All are Apache-2.0.

| Repo | V1? | One-line purpose |
|---|---|---|
| `unpolar` | V1 | Apple app + Safari extension host; inference, policy, sync, export/import |
| `unpolar-contracts` | V1 | shared schemas, the `SitePlugin` contract, and the canonical taxonomy |
| `unpolar-plugins` | V1 | extensible plugin SDK + `youtube` / `reddit` / `x` modules |
| `unpolar-training` | V1 | self-hosted teacher labeling + `basal-finetune` + datasheet + model cards |
| `unpolar-architecture` | V1 | this blueprint (docs + AGENTS.md templates) |
| `unpolar-cloud` | future | managed Premium training backend (placeholder) |

### Deliberate departure from the brief

The brief required a **separate repository per plugin**. We consolidate YouTube,
Reddit, and X into one `unpolar-plugins` repo at the user's direction. The
trade-off is explicit: we keep **module independence** (each site is its own
isolated, independently testable, runtime-disable-able module) while dropping
**repository** fragmentation. This matches the brief's own warning about excessive
fragmentation and its reminder that independent Git repositories do not imply
independent runtime installation. Adding a new site is a new **module**, not a new
repo. (See ADR-0002.)

### Shared contracts deserve their own repo — recommendation: yes

`unpolar-contracts` is a standalone repo. Reasons: it is the one place a
breaking change is visible; it is depended on by the app, the plugins, and the
training repo; and keeping the **taxonomy** here prevents three-way drift between
what the model predicts, what the policy expects, and what the UI labels. A tiny
taxonomy-only repo was rejected as over-fragmentation (ADR-0002).

## 5.2 Dependency diagram (acyclic)

Legend: `A --> B` means "A depends on B". Contracts depend on nothing internal.

```text
            unpolar-contracts   (schemas + taxonomy; depends on nothing)
                 ^        ^        ^
                 |        |        |
   unpolar   unpolar   unpolar-training
      (app)   |     -plugins             (server)
              |        |
              +--------+   app embeds the plugins package at build time
                 |
                 v
            (ships one signed app + extension)

   unpolar-architecture  -> (references all; depended on by none)
   unpolar-cloud (future) -> unpolar-contracts only
```

```mermaid
flowchart TB
  C[unpolar-contracts\nschemas + taxonomy]
  A[unpolar\napp + extension host]
  P[unpolar-plugins\nSDK + yt/reddit/x]
  T[unpolar-training\nserver]
  D[unpolar-architecture\nthis blueprint]
  CL[unpolar-cloud\nfuture]
  A --> C
  P --> C
  T --> C
  A --> P
  CL -.-> C
  D -.->|documents| A
  D -.->|documents| P
  D -.->|documents| T
  D -.->|documents| C
```

No cycles. `unpolar` is the only repo that depends on another **source**
repo (`unpolar-plugins`, embedded at build time). Everything else depends
only on `unpolar-contracts`.

## 5.3 Per-repository specification

For each repo: purpose, status, modules, owned interfaces, external deps, internal
deps, data ownership, release strategy, testing, agent responsibilities, Entire
integration, and V1/future scope.

### unpolar (V1, public)

- **Purpose:** the Apple application and Safari Web Extension host; integrates all
  modules; owns inference, policy, feedback, categories, sync, export/import.
- **Modules:** Plugin Host, Extraction Normalizer, Classification Service,
  Inference Engine, Policy Engine, Preference/Feedback/Revision Stores, Sync
  Engine, Category/Cluster Manager, Export/Import, SwiftUI UI.
- **Owned interfaces:** none public to other repos (it is the top of the graph).
  It **consumes** contracts and the plugins package.
- **External deps:** Apple SDKs (SafariServices, CloudKit, Core ML/MLX/Metal),
  basal runtime (MLX/GGUF), the base model weights (downloaded once).
- **Internal deps:** `unpolar-contracts`, `unpolar-plugins`.
- **Data ownership:** on-device databases; CloudKit record schema; the local model
  store and activation history.
- **Release:** App Store builds (semantic app version); the extension ships with
  the app. Model/plugin compatibility checked at load.
- **Testing:** unit tests for policy (pure function), classification orchestration,
  sync conflict resolution; contract-conformance tests against
  `unpolar-contracts`; UI snapshot tests kept minimal (behavior, not style).
- **Agent scope:** app modules and UI; must not edit contracts or plugin DOM code.
- **Entire:** capture enabled, private checkpoints, manual push; cross-repo Trails
  for contract-coupled changes.

### unpolar-contracts (V1, public)

- **Purpose:** the single source of truth for cross-repo types and the taxonomy.
- **Modules:** `SitePlugin` contract; `ContentItem`; `ClassificationResult`;
  `FeedbackEvent`; `PresentationInstruction`; `Taxonomy` (category IDs, scale,
  basal question prompts); `ModelArtifactMetadata`; `DatasetMetadata`;
  `TrainingExportSink` / `ModelArtifactSource` interface shapes; compatibility
  rules.
- **Owned interfaces:** all of the above. **This repo owns compatibility.**
- **External deps:** minimal (serialization only). **No internal deps.**
- **Data ownership:** the schemas themselves and their version history; no runtime
  data.
- **Release:** strict **semantic versioning**; a compatibility matrix; additive
  changes are minor, breaking changes are major and require the cross-repo change
  protocol (docs/15).
- **Testing:** schema validation, golden-sample round-trips, and **compatibility
  tests** (old payloads still parse under additive changes).
- **Agent scope:** may define/extend schemas; **must never** make a silent breaking
  change; must open a cross-repo Trail for breaking changes.
- **Entire:** capture enabled, private checkpoints; the hub of cross-repo Trails.

### unpolar-plugins (V1, public)

- **Purpose:** the extensible plugin SDK and the three initial site modules.
- **Modules:** `sdk` (base extractor, dynamic-content observer, presentation
  applier, feedback-control renderer, registry); `youtube`; `reddit`; `x`.
- **Owned interfaces:** the internal SDK API that site modules implement (built on
  the `SitePlugin` contract from contracts).
- **External deps:** browser extension APIs; a test DOM harness.
- **Internal deps:** `unpolar-contracts`.
- **Data ownership:** none persistent; plugins are stateless extractors/renderers.
- **Release:** source-package versioning per module; the app pins a plugins
  version. A module can be marked **disabled** without affecting others.
- **Testing:** per-module extraction tests against **captured DOM fixtures**;
  contract-conformance tests; a resilience suite for site markup drift.
- **Agent scope:** SDK and site modules only; must not add inference, storage, or
  sync.
- **Entire:** capture enabled, private checkpoints; site-module changes are
  independent Trails unless they require a contract change.

### unpolar-training (V1, public)

- **Purpose:** the self-hosted training pipeline and its transparency artifacts.
- **Modules:** `ingest` (receive + validate export bundle); `dedup`; `label`
  (basal-2.0-max teacher); `finetune` (`basal-finetune` LoRA recipe); `eval`;
  `cards` (model cards); `datasets` (the public manifest/datasheet).
- **Owned interfaces:** the export-bundle reader and the artifact writer, both
  conforming to `unpolar-contracts` schemas.
- **External deps:** Python ML stack, basal (`basal[finetune]`), CUDA optional.
- **Internal deps:** `unpolar-contracts` (schemas + taxonomy).
- **Data ownership:** **none persistent and none ours** — it processes the user's
  exported data on the user's machine; it owns only the recipe, manifest, and
  cards. Weights are hosted externally (HF/Releases), not committed.
- **Release:** versioned recipes; each released model card pins dataset revisions
  and the taxonomy version (dataset→model traceability).
- **Testing:** dedup correctness, labeling-schema conformance, a tiny end-to-end
  fine-tune smoke test, eval-metric reproducibility.
- **Agent scope:** pipeline + docs; must not change contracts or inference; must
  respect dataset licenses (ML-specific review applies, docs/17).
- **Entire:** capture enabled, private checkpoints; ML-specific review agent.

### unpolar-architecture (V1, public)

- **Purpose:** this blueprint. No code.
- **Modules:** `docs/`, `agents/`.
- **Release:** versioned documents; changes are reviewed Trails.
- **Testing:** link/diagram lint; a markdown build check; no application tests.
- **Agent scope:** documentation only.
- **Entire:** capture enabled, private checkpoints.

### unpolar-cloud (future, placeholder)

- **Purpose:** managed Premium training backend. **Not implemented in V1.**
- **Only V1 artifact:** a short README stating scope and the two contracts it will
  implement (`TrainingExportSink` ingest, `ModelArtifactSource` delivery). Created
  only when Premium work begins.

## 5.4 Fragmentation assessment

Five repos is near the floor that still gives: a clean public contract surface, a
mandated-style plugin separation (as modules), a server pipeline that must not ship
in the app, and a documentation home. Going finer (per-plugin repos, a taxonomy
repo, a models repo) would multiply cross-repo Trails and version pins for a solo
maintainer with no proportional benefit. Going coarser (a single monorepo) would
force the training server's Python stack and the Apple app into one release and
blur the public contract boundary. (See ADR-0002.)
