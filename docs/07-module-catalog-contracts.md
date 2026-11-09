# 7. Module Catalog and Contracts

This section lists internal modules, their inputs/outputs, and the stable
contracts between them. Contracts live in `unpolar-contracts` and are
versioned; everything else is an implementation detail owned by one module.

## 7.1 Contract catalog (owned by unpolar-contracts)

| Contract | Produced by | Consumed by | Purpose |
|---|---|---|---|
| `SitePlugin` | plugin modules | Plugin Host | extraction + presentation + feedback (docs/06) |
| `ContentItem` | Extraction Normalizer | Classification Service | normalized unit of text + identity + metadata |
| `Taxonomy` | contracts (data) | Inference, Policy, UI, Training | the fixed 6 categories, scales, basal prompts |
| `ClassificationResult` | Inference Engine | Policy Engine, Feedback Store | per-category scores + confidence + model version |
| `UserPreferences` | Preference Store | Policy Engine | per-category thresholds, reveal + mode settings |
| `PresentationInstruction` | Policy Engine | Plugin Host → plugin | dim level / reveal / reset for a `ContentId` |
| `FeedbackEvent` | Feedback Store | Sync, Training export | a +/- rating with full provenance |
| `Category` | Category Manager | Policy, Sync, UI | user-facing category identity + versioned edits |
| `DatasetMetadata` | Export/Training | Sync, model cards | dataset revision, counts, source manifest ref |
| `ModelArtifactMetadata` | Training | Inference, Export/Import, Sync | artifact id, base model, taxonomy version, eval |
| `TrainingExportSink` | app | export providers | where the aggregated dataset goes |
| `ModelArtifactSource` | app | import providers | where a model artifact comes from |

## 7.2 Key contract shapes (illustrative, not final)

`ContentItem`
- `id: ContentId` (platform + stable key or content hash)
- `platform: {youtube|reddit|x}`
- `type: {post|comment|reply}`
- `text: string` (normalized; windowed to first N chars, N configurable)
- `languageHint: string?`
- `context: { parentId?, isReplyOrQuote: bool, hasAuthorHandle: bool }`
- `dedupKey: string` (hash of normalized text + platform)

`ClassificationResult`
- `contentId: ContentId`
- `scores: { usVsThem: Level0to3, dehumanization: Level0to3,
  rageBait: Level0to3, fearmongering: Level0to3 }`
- `flags: { spam: Prob, ad: Prob }`
- `confidence: Prob`
- `modelVersion: ModelArtifactId`
- `taxonomyVersion: SemVer`
- `evidenceSufficient: bool` (false for too-short/ambiguous input)

`PresentationInstruction`
- `contentId: ContentId`
- `action: {none | dim(level) | reveal}` (never `remove` in V1)
- `reason: CategoryId[]` (which categories triggered, for the explain UI)

`FeedbackEvent` (see docs/09 for the full provenance list)
- distinguishes **topic dislike**, **opinion disagreement**, **manipulation
  detected**, **reduce-exposure preference** — never collapsed into one label.

## 7.3 Data flow between modules (happy path)

```text
plugin --ContentItem(raw)--> Extraction Normalizer
   --ContentItem(normalized)--> Classification Service
      (cache hit? -> reuse; else) --> Inference Engine
         --ClassificationResult--> Policy Engine <-- UserPreferences
            --PresentationInstruction--> Plugin Host --> plugin (dim/reveal)

user taps +/- on a block
   plugin --FeedbackEvent--> Feedback Store --> Revision Store --> Sync Engine --> iCloud
```

```mermaid
sequenceDiagram
  participant PL as Plugin
  participant EN as Extraction Normalizer
  participant CS as Classification Service
  participant IE as Inference Engine
  participant PE as Policy Engine
  participant PS as Preference Store
  PL->>EN: ContentItem(raw)
  EN->>CS: ContentItem(normalized)
  alt cache hit
    CS-->>PE: cached ClassificationResult
  else miss
    CS->>IE: batch classify
    IE-->>CS: ClassificationResult
    CS-->>PE: ClassificationResult
  end
  PS-->>PE: UserPreferences
  PE-->>PL: PresentationInstruction (dim / reveal / none)
```

## 7.4 Stability tiers

- **Tier 1 (most stable):** `Taxonomy`, `ClassificationResult`, `FeedbackEvent`,
  `ModelArtifactMetadata`. These bind the model, the data, and the training round
  trip; break them rarely and only via a major version + cross-repo Trail.
- **Tier 2:** `SitePlugin`, `PresentationInstruction`, `ContentItem`. Expected to
  evolve additively as new sites and content types appear.
- **Tier 3 (most volatile, still contracted):** `TrainingExportSink`,
  `ModelArtifactSource` provider shapes. Designed to admit a new provider (Premium)
  without touching tiers 1-2.

The guiding rule: **a change to the ML model, a plugin, or a training provider must
each be possible without forcing changes in the others.** The tiering makes that
property explicit and testable (contract-compatibility tests, docs/19 metric).
