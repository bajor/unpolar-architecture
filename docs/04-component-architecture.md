# 4. Component Architecture

The system is a **modular monolith with plugin boundaries**. Modules are
independent in *source and ownership*; they ship inside one signed app. The four
properties the brief distinguishes are kept distinct:

- **Module independence** — yes, strong (clear contracts, one owner each).
- **Repository independence** — partial (5 repos; plugins share one repo).
- **Deployment independence** — no (one App Store binary).
- **Runtime isolation** — partial (a plugin module can be disabled at runtime).

Legend: `[ ]` module, `==>` depends on / calls, `-- contract -->` crosses a
versioned contract from `unpolar-contracts`.

```text
 +--------------------- unpolar app (host) -------------------------------+
 |                                                                        |
 |   [Plugin Host]  --contract-->  [Extraction Normalizer]                |
 |       ^                                 |                               |
 |       | presentation cmd                v                              |
 |       |                         [Classification Service]               |
 |       |                           |         (batch, cache, cancel)     |
 |       |                           v                                    |
 |       |                   [Inference Engine]  ==> basal-2.0-mini       |
 |       |                           |             (MLX / GGUF)           |
 |       |                           v                                    |
 |       +------------------ [Policy Engine] <== [Preference Store]       |
 |                                   |                                    |
 |                                   v                                    |
 |   [Feedback Store] ==> [Revision Store] ==> [Sync Engine] ==> iCloud   |
 |                                   ^                                    |
 |   [Category/Cluster Mgr] =========+                                    |
 |                                                                        |
 |   [Export/Import] -- TrainingExportSink / ModelArtifactSource -->      |
 +------------------------------------------------------------------------+
         ^                                               |
         | SitePlugin contract                           | model artifact
 +-------+--------------------+                 +---------v--------------+
 | unpolar-plugins            |                 | unpolar-training       |
 |  [SDK] [youtube][reddit][x]|                 |  teacher + finetune    |
 +----------------------------+                 +------------------------+
```

```mermaid
flowchart TB
  subgraph Plugins[unpolar-plugins repo]
    SDK[Plugin SDK]
    YT[youtube module]
    RD[reddit module]
    X[x module]
  end
  subgraph App[unpolar app]
    PH[Plugin Host]
    EN[Extraction Normalizer]
    CS[Classification Service\nbatch / cache / cancel]
    IE[Inference Engine\nbasal-2.0-mini MLX/GGUF]
    PE[Policy Engine]
    PS[Preference Store]
    FS[Feedback Store]
    CC[Category / Cluster Manager]
    RS[Revision Store]
    SE[Sync Engine]
    EI[Export / Import]
  end
  YT & RD & X -->|SitePlugin contract| PH
  PH --> EN --> CS --> IE
  CS --> PE
  PS --> PE
  PE -->|presentation command| PH
  FS --> RS
  CC --> RS
  RS --> SE --> IC[(iCloud)]
  EI -->|TrainingExportSink| TR[unpolar-training]
  TR -->|ModelArtifactSource| EI --> IE
```

## Module responsibilities and ownership

| Module | Repo | Owns | Must not |
|---|---|---|---|
| **Plugin Host** | unpolar | plugin lifecycle, routing content/commands over the `SitePlugin` contract | contain site-specific DOM code |
| **Extraction Normalizer** | unpolar | turn raw plugin output into normalized `ContentItem`s (language hint, dedup key, text windowing) | scrape the DOM itself |
| **Classification Service** | unpolar | batching, visible-first priority, content-hash cache, cancellation, confidence gating | know model internals |
| **Inference Engine** | unpolar | load/run basal via MLX/GGUF, map taxonomy question → `ClassificationResult`, fail-open | contain policy or DOM logic |
| **Policy Engine** | unpolar | combine scores + preferences → `PresentationInstruction` | touch the DOM or call the model |
| **Preference Store** | unpolar | per-category thresholds, reveal rules, mode | store raw browsing content |
| **Feedback Store** | unpolar | append feedback events with full provenance | collapse feedback kinds into one label |
| **Category/Cluster Manager** | unpolar | category identity, rename/merge/split, cluster suggestions | redefine the fixed detection taxonomy |
| **Revision Store** | unpolar | append-only history, snapshots, revert | implement Git |
| **Sync Engine** | unpolar | CloudKit mapping, idempotency, conflict resolution | sync model binaries |
| **Export/Import** | unpolar | assemble export bundle, validate + activate artifacts | train models |
| **Plugin SDK + site modules** | unpolar-plugins | DOM extraction, dynamic content tracking, presentation application, feedback controls | run inference, store preferences, sync |
| **Teacher + Finetune** | unpolar-training | auto-label, dedup, `basal-finetune`, eval, model cards | define contracts or inference behavior |

## Dependency rules

- Every cross-module call that leaves a repo goes through a **versioned contract**
  owned by `unpolar-contracts`. No repo imports another repo's internals.
- The **Policy Engine never calls the model and never touches the DOM.** It is a
  pure function of `ClassificationResult` + `UserPreferences` → instruction. This
  is what lets the ML model and the plugins change independently (ADR-0005).
- **No circular dependencies.** Contracts depend on nothing in the project.
  Everything depends on contracts. Plugins and app depend on contracts, not on
  each other's code. Training depends on contracts (schemas) only.

## Why a modular monolith, not services

A single developer plus agents cannot operate a distributed system cheaply, and
inference must be local anyway. Modules are separated so any one (the model, a
plugin, the training provider) can be **replaced or rewritten** without forcing
changes elsewhere, but they are **not** deployed independently. This is the
cheapest structure that still preserves the substitution points the product needs.
(See ADR-0001.)
