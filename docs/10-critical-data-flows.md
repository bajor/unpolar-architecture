# 10. Critical Data Flows

Each flow has a compact text form (renders on Entire) and a Mermaid sequence
diagram (renders on GitHub / local). Future-only flows are marked.

## 10.1 Extract and classify a comment

Text: (1) plugin detects a content block and extracts `ContentItem(raw)`;
(2) Normalizer normalizes + windows text, computes `dedupKey`; (3) cache hit →
reuse; (4) miss → Classification Service batches, Stage-0 gate skips neutral/seen;
(5) Inference Engine runs basal-2.0-mini on candidates; (6) `ClassificationResult`
cached and sent to Policy.

```mermaid
sequenceDiagram
  participant PL as Plugin
  participant EN as Normalizer
  participant CS as Classification Svc
  participant IE as Inference (basal-mini)
  PL->>EN: ContentItem(raw)
  EN->>CS: ContentItem(normalized, dedupKey)
  alt cached
    CS-->>PL: (reuse result)
  else candidate after Stage-0 gate
    CS->>IE: batch classify (visible-first)
    IE-->>CS: ClassificationResult (scores + confidence)
    CS-->>CS: cache by dedupKey
  end
```

## 10.2 Dim undesirable content

Text: (1) Policy Engine receives `ClassificationResult` + `UserPreferences`;
(2) if `evidenceSufficient` and confidence ok and a category exceeds its
`dimThreshold` → `action = dim(level)`, else `none`; (3) instruction returned to
Plugin Host; (4) plugin applies the dim style in place (greyed, reduced prominence,
layout preserved, still focusable); (5) a reveal affordance is attached.

```mermaid
sequenceDiagram
  participant PE as Policy Engine
  participant PS as Preference Store
  participant PH as Plugin Host
  participant PL as Plugin
  PS-->>PE: UserPreferences (per-category thresholds)
  PE->>PE: scores vs thresholds + confidence gate
  PE-->>PH: PresentationInstruction(dim level | none)
  PH-->>PL: apply (never remove)
  PL-->>PL: dim in place + reveal control (a11y preserved)
```

## 10.3 Capture user feedback

Text: (1) user taps `+`/`-` on a block; (2) plugin emits `FeedbackEvent` with
content identity; (3) Feedback Store enriches it with provenance (model version,
classification, context, `feedbackKind` default); (4) appended to Revision Store;
(5) queued for sync. Updates/revocations append a superseding event (no mutation).

```mermaid
sequenceDiagram
  participant U as User
  participant PL as Plugin
  participant FS as Feedback Store
  participant RS as Revision Store
  participant SE as Sync Engine
  U->>PL: tap + / -
  PL->>FS: FeedbackEvent(contentId, decision)
  FS->>FS: enrich (modelVersion, classification, context)
  FS->>RS: append (immutable)
  RS->>SE: queue for sync
```

## 10.4 Synchronize feedback across devices

Text: (1) Sync Engine writes new events to the **CloudKit private database**;
(2) other devices subscribe and pull; (3) idempotent merge by event id;
(4) conflicts resolved by append-only ordering + last-writer rules on policy
records; (5) all devices converge. CloudKit is the **single aggregation point**;
no per-device export.

```mermaid
sequenceDiagram
  participant D1 as Device A
  participant CK as CloudKit (private DB)
  participant D2 as Device B
  D1->>CK: put FeedbackEvent (idempotent id)
  CK-->>D2: change notification
  D2->>CK: fetch deltas
  D2->>D2: merge (append-only), resolve policy conflicts
  Note over D1,D2: converge; CloudKit is the aggregated corpus
```

## 10.5 Update categories and preferences

Text: (1) user renames/merges/splits/creates a category or changes a threshold;
(2) Category Manager / Preference Store writes a **versioned** change (stable
identity preserved); (3) appended to Revision Store; (4) synced; (5) Policy Engine
picks up new thresholds on next evaluation. No detector retraining is triggered.

```mermaid
sequenceDiagram
  participant U as User
  participant CM as Category/Pref Manager
  participant RS as Revision Store
  participant CK as CloudKit
  participant PE as Policy Engine
  U->>CM: rename / merge / split / set threshold
  CM->>RS: append versioned change (stable id)
  RS->>CK: sync
  CM-->>PE: new preferences (next eval)
```

## 10.6 Export data for self-hosted training

Text: (1) user presses **Export**; (2) app reads the **iCloud-aggregated** feedback
+ metadata (all devices), not just local; (3) assembles a signed, versioned
`Dataset` bundle (a new revision / collection window); (4) sends it to the user's
configured `TrainingExportSink` (HTTPS endpoint / iCloud Drive / file); (5) the
training server **deduplicates** on arrival. Explicit and manual.

```mermaid
sequenceDiagram
  participant U as User
  participant APP as App (Export)
  participant CK as CloudKit (aggregated)
  participant SINK as TrainingExportSink (user endpoint)
  participant TR as Training server
  U->>APP: press Export
  APP->>CK: read aggregated feedback + metadata
  APP->>APP: assemble signed Dataset bundle (new revision)
  APP->>SINK: send bundle (user-controlled destination)
  SINK->>TR: receive
  TR->>TR: semantic dedup
```

## 10.7 Install a manually trained model

Text: (1) server runs teacher labeling + `basal-finetune` → LoRA adapter +
model card; (2) user imports via `ModelArtifactSource` (file / AirDrop / iCloud
Drive / private HF URL); (3) app **validates**: signature + integrity + base-model
and **taxonomy-version** compatibility; (4) if valid, stage as inactive; (5) user
activates; previous adapter retained for rollback.

```mermaid
sequenceDiagram
  participant TR as Training server
  participant SRC as ModelArtifactSource
  participant APP as App (Import/Activate)
  TR->>SRC: publish LoRA adapter + card
  APP->>SRC: fetch artifact
  APP->>APP: validate (sig, hash, base + taxonomy version)
  alt compatible
    APP->>APP: stage inactive -> user activates
    APP->>APP: keep previous adapter for rollback
  else incompatible
    APP-->>APP: reject, keep current model
  end
```

## 10.8 Revert a model or settings revision

Text: (1) user opens history (models or settings); (2) selects an earlier
revision; (3) Revision Store creates a **new** revision that restores the prior
state (no destructive rewrite); (4) for a model, re-activate the earlier validated
adapter; (5) change syncs. Rollback is always forward-appending.

```mermaid
sequenceDiagram
  participant U as User
  participant RS as Revision Store
  participant IE as Inference Engine
  U->>RS: pick earlier revision (model or settings)
  RS->>RS: append restore-revision (immutable history)
  alt model revert
    RS->>IE: re-activate earlier adapter (already validated)
  end
  RS-->>U: reverted (and synced)
```

## 10.9 Add a new website plugin

Text: (1) create a new **module** in `unpolar-plugins` implementing the
`SitePlugin` contract; (2) add captured DOM fixtures + resilience tests;
(3) register the module with the SDK registry; (4) the app picks it up at build
(no core change); (5) ship in an app update (no remote code). (docs/06)

```mermaid
sequenceDiagram
  participant Dev as Dev/Agent
  participant PLG as unpolar-plugins
  participant APP as unpolar app
  Dev->>PLG: new module implements SitePlugin vN
  Dev->>PLG: add DOM fixtures + tests
  PLG->>PLG: register in SDK registry
  APP->>PLG: embed at build (no core change)
  Note over APP: ships in app update (App Store), no side-loaded code
```

## 10.10 (FUTURE, out of scope) Managed Premium training

Marked out of scope for V1 implementation. Shown for architectural context only.

Text: (future) (1) user **opts in** explicitly; (2) auto-trigger (enough data +
worthwhile) or manual (≤ N/month) sends selected data to our **managed**
`TrainingExportSink`; (3) we train and produce an artifact the user **owns**;
(4) user downloads via `ModelArtifactSource`; (5) inference stays local; (6) user
can stop sharing, revert, and request deletion; a new data-window opens after
training.

```mermaid
sequenceDiagram
  participant U as User
  participant APP as App
  participant PC as Managed service (FUTURE)
  Note over U,PC: FUTURE / out of scope - opt-in only
  U->>APP: explicit opt-in
  APP->>PC: send selected data (auto when worthwhile, or <= N/month)
  PC->>PC: train on our compute
  PC-->>APP: artifact (user-owned) via ModelArtifactSource
  APP->>APP: local inference unchanged; can revert / delete / stop
```
