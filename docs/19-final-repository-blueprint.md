# 19. Final Repository Blueprint

A concise, decision-complete summary of the selected repositories and modules. This
is a repository-organization blueprint, not a schedule.

## 19.1 Repository blueprint table

| Repo | V1? | Scope | Public contracts | Main deps | AGENTS.md | Entire | Independent dev? |
|---|---|---|---|---|---|---|---|
| **unpolar** | V1 | Apple app + Safari extension host; inference, policy, sync, export/import | consumes all contracts (owns none public) | contracts, plugins, Apple SDKs, basal runtime | agents/unpolar.AGENTS.md | on, private ckpt, manual push | yes, once contracts + plugins are pinned |
| **unpolar-contracts** | V1 | shared schemas + canonical taxonomy; owns compatibility | `SitePlugin`, `ContentItem`, `Taxonomy`, `ClassificationResult`, `UserPreferences`, `PresentationInstruction`, `FeedbackEvent`, `Category`, `Dataset`/`ModelArtifactMetadata`, `TrainingExportSink`, `ModelArtifactSource` | none internal | agents/unpolar-contracts.AGENTS.md | on, private ckpt, manual push | yes (hub) |
| **unpolar-plugins** | V1 | extensible SDK + `youtube`/`reddit`/`x` modules | internal SDK API (impl of `SitePlugin`) | contracts | agents/unpolar-plugins.AGENTS.md | on, private ckpt, manual push | yes, per module |
| **unpolar-training** | V1 | teacher labeling + `basal-finetune` + datasheet + cards | export-bundle reader, artifact writer (conform to contracts) | contracts, basal, Python ML | agents/unpolar-training.AGENTS.md | on, private ckpt, manual push, ML review | yes |
| **unpolar-architecture** | V1 | this blueprint (docs + AGENTS templates) | none (docs) | none | agents/unpolar-architecture.AGENTS.md | on, private ckpt, manual push | yes |
| **unpolar-cloud** | future | managed Premium training backend (placeholder) | will implement `TrainingExportSink` ingest + `ModelArtifactSource` delivery | contracts | (added when built) | inherits policy | yes, later |

## 19.2 Module summary per repo

- **unpolar:** Plugin Host · Extraction Normalizer · Classification Service ·
  Inference Engine (basal-2.0-mini MLX/GGUF) · Policy Engine · Preference Store ·
  Feedback Store · Revision Store · Sync Engine · Category/Cluster Manager ·
  Export/Import · SwiftUI UI.
- **unpolar-contracts:** schema modules + taxonomy + compatibility rules +
  compatibility matrix/tests.
- **unpolar-plugins:** SDK (extractor, DOM observer, presentation applier,
  feedback UI, registry) · youtube · reddit · x.
- **unpolar-training:** ingest · dedup · label (basal-2.0-max teacher) ·
  finetune (`basal-finetune` LoRA) · eval · cards · datasets (manifest/datasheet).
- **unpolar-architecture:** docs/ · agents/.

## 19.3 The whole system on one page

```text
Legend: [repo]  ( ) module  ==> runtime  --> build/offline

  [unpolar-contracts]  (schemas)(Taxonomy)(compat rules)
        ^ depend              ^ depend             ^ depend
        |                     |                    |
  [unpolar] <-- build [unpolar-plugins]   [unpolar-training]
    (Plugin Host)              (SDK)(youtube)(reddit)(x)   (ingest)(dedup)
    (Normalizer)                                           (label: basal-max teacher)
    (Classification)==>(Inference: basal-mini)             (finetune: LoRA)
    (Policy pure fn)                                        (eval)(cards)(datasets)
    (Stores)==>(Sync)==> iCloud/CloudKit                         |
    (Export)-- TrainingExportSink --> user endpoint ==> [training] --> LoRA adapter
    (Import)<-- ModelArtifactSource <-- file/iCloud/HF <----------------+

  [unpolar-architecture] --> documents all of the above
  [unpolar-cloud] (future) --> contracts only; opt-in Premium provider
```

```mermaid
flowchart TB
  C[unpolar-contracts\nschemas + taxonomy]
  A[unpolar\napp: inference, policy, sync, export/import]
  P[unpolar-plugins\nSDK + yt/reddit/x]
  T[unpolar-training\nteacher + finetune + datasheet]
  D[unpolar-architecture]
  CL[unpolar-cloud future]
  A --> C
  P --> C
  T --> C
  A -->|build| P
  A -->|TrainingExportSink| T
  T -->|ModelArtifactSource| A
  A ==> IC[(iCloud)]
  D -.-> A & P & T & C
  CL -.-> C
```

## 19.4 Build order implied by dependencies (not a schedule)

The acyclic graph implies only a dependency order, which repos may be built in
parallel by different agents once contracts exist:
1. `unpolar-contracts` (taxonomy + schemas) — unblocks everyone.
2. In parallel: `unpolar-plugins`, the `unpolar` app shell, and
   `unpolar-training`.
3. Integrate in `unpolar`; ship the initial fine-tuned model from
   `unpolar-training`.
4. `unpolar-cloud` only when Premium work begins.

This is a dependency statement, not an implementation plan: the brief explicitly
excludes schedules and backlogs.
