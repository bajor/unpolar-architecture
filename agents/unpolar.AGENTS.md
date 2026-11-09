# AGENTS.md — unpolar

> Copy this file to the root of the `unpolar` repository as `AGENTS.md`.
> It extends the shared rules in the architecture repo (docs/15).

## Repository purpose

The Apple application and Safari Web Extension host. Owns on-device inference
orchestration, the policy engine, feedback/category/revision stores, CloudKit
sync, and training-data export / model import. It is the top of the dependency
graph: it consumes `unpolar-contracts` and embeds `unpolar-plugins`.

## You MAY modify

- App modules: Plugin Host, Extraction Normalizer, Classification Service,
  Inference Engine (basal MLX/GGUF host), Policy Engine, Preference/Feedback/
  Revision Stores, Sync Engine, Category/Cluster Manager, Export/Import, SwiftUI UI.
- Tests and docs within this repo.
- The versions this app pins for contracts, plugins, taxonomy, and base model.

## You MUST NOT modify

- `unpolar-contracts` schemas or the taxonomy (depend on them; propose
  changes upstream via the cross-repo protocol).
- Site-specific DOM extraction code (that lives in `unpolar-plugins`).
- Anything that makes inference non-local or weakens a trust boundary (docs/03).

## Dependencies and stable contracts

- Depends on `unpolar-contracts` (SemVer) and `unpolar-plugins`
  (pinned version).
- Honors: `SitePlugin`, `ContentItem`, `Taxonomy`, `ClassificationResult`,
  `UserPreferences`, `PresentationInstruction`, `FeedbackEvent`,
  `ModelArtifactMetadata`, `TrainingExportSink`, `ModelArtifactSource`.

## Architectural invariants

- The **Policy Engine is a pure function** of `ClassificationResult` +
  `UserPreferences` → `PresentationInstruction`. It never calls the model and never
  touches the DOM (ADR-0005).
- Filtered content is **dimmed, never removed**; layout and accessibility are
  preserved (ADR-0011).
- Inference is **local**; the runtime **fails open** (dim nothing) when the model
  is unavailable or over budget.
- **Capable devices only**: below the minimum tier, show an explicit unsupported
  state; do not degrade silently.
- Model binaries never sync via CloudKit; import is explicit and validated (base +
  taxonomy version, signature, hash) before activation; keep the previous model for
  rollback.
- Unrated browsing content is never persisted or transmitted.

## Testing responsibilities

- Unit-test the Policy Engine exhaustively (pure function).
- Test classification orchestration (batching, caching, cancellation, confidence
  gating) and sync conflict resolution (idempotent merge, offline replay).
- Contract-conformance tests against `unpolar-contracts` fixtures.
- Keep UI tests about behavior, not styling values.

## Documentation responsibilities

- Update ADRs when a decision changes; keep README current with build/run steps;
  document the device-capability tier and fallback behavior.

## Cross-repository change protocol

- To change a shared contract, open one project Trail spanning
  `unpolar-contracts` + this repo (+ plugins/training if affected); do not
  assume an unreleased contract version. Additive-first (docs/15).

## Entire workflow expectations

- Capture enabled; checkpoints go to the **private** checkpoint remote with
  **manual push**; never push transcripts automatically.
- Branch → commit → `entire trail create`; address or justify review findings.

## Definition of done

Requirement met; inside ownership boundary; contracts versioned; privacy/local-first
invariants hold; tests pass; docs/ADRs updated; Trail has intent, risk summary, and
resolved findings.
