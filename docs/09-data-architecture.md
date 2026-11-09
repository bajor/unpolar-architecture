# 9. Data Architecture

Logical data models for content, feedback, categories, configuration, datasets,
models, and revisions. These are **logical shapes**; storage mapping (local DB +
CloudKit records) is in docs/10 and docs/13.

## 9.1 Entities and relationships

```text
Legend: 1--* one-to-many,  (rev) carries revision history

  ContentItem (transient)
      |1
      |*
  ClassificationResult --* references --> ModelArtifact
      |
  FeedbackEvent (rev) --* references --> ContentId, ModelArtifact, Category
      |*
      |1
  Category (rev) --* governed by --> FilterPolicy (rev)
                                         |
  Configuration (rev) --------------------+
  Dataset (rev) --* exported from --> FeedbackEvent set
      |1
      |*
  ModelArtifact --* trained from --> Dataset revision   (traceability)
      |
  ModelActivation (rev) --* selects --> ModelArtifact
```

```mermaid
erDiagram
  ContentItem ||--o{ ClassificationResult : classified
  ModelArtifact ||--o{ ClassificationResult : produced
  FeedbackEvent }o--|| Category : labelled
  FeedbackEvent }o--|| ModelArtifact : "at model version"
  Category ||--|| FilterPolicy : governs
  Dataset }o--o{ FeedbackEvent : "snapshot of"
  ModelArtifact }o--|| Dataset : "trained from (revision)"
  ModelActivation }o--|| ModelArtifact : selects
```

## 9.2 FeedbackEvent (the feedback and personalization model)

Each rating is stored with full provenance so future, more precise feedback is
possible without a migration (V1 UI exposes only `+` / `-`):

- `id`, `timestamp`
- `contentId`, `platform`
- `contentRepresentation` (available text window; may be truncated)
- `userDecision: {plus | minus}`
- `modelVersion: ModelArtifactId`
- `classificationResult` (what the model thought at rating time)
- `context` (parent id, is-reply/quote, language hint)
- `feedbackKind` (reserved, defaulted in V1): one of
  **topicDislike | opinionDisagreement | manipulationDetected |
  reduceExposurePreference** — **never collapsed into one label** (brief §10)
- `supersedes: FeedbackEventId?` (update/revoke by appending, not mutating)

**Guardrail:** negative feedback on a comment does **not** imply the **topic**
should be filtered, and does **not** redefine political disagreement as
manipulation. The detector's categories are fixed; feedback adjusts **policy** and
may correct labels, nothing more. (docs/08 §8.7, docs/11)

## 9.3 Category and FilterPolicy

- `Category`: `id` (stable), `displayName` (user-editable), `kind`
  (topic | rhetoric | manipulation | userDefined), `origin`
  (suggested | userCreated), `revision`.
- Users can **rename, merge, split, create, delete** categories and adjust the
  policy attached to each. Category **identity is stable** across renames; merges
  and splits are **versioned** operations (docs/11) so history and rollback hold.
- `FilterPolicy` (per category): `dimThreshold` (score level or probability),
  `revealDefault`, `enabled`. The policy engine reads these; it never edits the
  detection taxonomy.

The fixed **detection taxonomy** (6 categories, docs/08) and **user categories**
are different things: detection is the model's output space; user categories are an
organizational/preference layer on top. Topic discovery, manipulation
classification, category management, preference learning, and policy are separate
(brief §11, ADR-0005).

## 9.4 Dataset and ModelArtifact (traceability)

- `Dataset`: `id`, `revision` (a collection window), `feedbackEventRange`,
  `counts`, `sourceManifestRef` (the public datasheet entry), `createdAt`.
- `ModelArtifact`: `id`, `baseModel` (`basal-2.0-mini`), `adapterRef`
  (HF/Release URL + hash), `taxonomyVersion`, `trainedFromDatasetRevision`,
  `evalMetadata`, `origin` (selfHosted | premium), `signature`.
- **Traceability requirement:** every `ModelArtifact` names the exact `Dataset`
  revision it was trained from, and the dataset names its source manifest. This is
  how "what was it fine-tuned on?" is answerable for any shipped model (docs/14).

## 9.5 What syncs vs. what stays local vs. what is exported

| Data | Local DB | CloudKit (user's iCloud) | Export bundle | Model binary |
|---|---|---|---|---|
| FeedbackEvent | yes | yes | yes | no |
| Category / FilterPolicy | yes | yes | reference | no |
| Configuration | yes | yes | reference | no |
| Revisions / history | yes | yes | reference | no |
| Dataset metadata | yes | yes | yes | no |
| ModelArtifact metadata | yes | yes | yes | no |
| **Model artifact (weights)** | yes (model store) | **no** | no | **yes, manual import only** |
| Raw page content not rated | **no (never stored)** | no | no | no |

Only **rated** content's text is retained (inside the feedback event), because it
is needed for training and the user chose to rate it. Unrated browsing is never
persisted or transmitted. (docs/13 privacy)

## 9.6 Normalization and dedup

- `ContentItem.dedupKey = hash(normalizedText + platform)`; identical content seen
  twice (virtualization, cross-device) classifies once and is one logical feedback
  subject.
- **Two dedup layers:** CloudKit event idempotency (same event id merges) and, for
  training, **semantic dedup on the backend** (`unpolar-training`) over the
  aggregated export (brief §13; user requirement). The device does not run the
  heavy dedup; the server does.
