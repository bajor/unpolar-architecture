# AGENTS.md — unpolar-contracts

> Copy this file to the root of the `unpolar-contracts` repository as
> `AGENTS.md`. It extends the shared rules in the architecture repo (docs/15).

## Repository purpose

The single source of truth for cross-repository types and the **canonical
taxonomy**. It is depended on by the app, the plugins, and the training repo. This
repo **owns compatibility**.

## You MAY modify

- Schema definitions: `SitePlugin`, `ContentItem`, `Taxonomy`,
  `ClassificationResult`, `UserPreferences`, `PresentationInstruction`,
  `FeedbackEvent`, `Category`, `DatasetMetadata`, `ModelArtifactMetadata`,
  `TrainingExportSink`, `ModelArtifactSource`, and the compatibility rules.
- The taxonomy (6 categories, scales, basal question prompts) — carefully and
  versioned.
- Tests, golden samples, and the compatibility matrix.

## You MUST NOT modify

- Consumer code in other repos (open a cross-repo Trail instead).
- Any schema in a **breaking** way without a major version bump and the cross-repo
  protocol.

## Stable contracts and compatibility rules

- **SemVer.** Additive, optional fields and new capability flags = **minor**.
  Removal/rename/semantic change = **major**.
- A breaking change requires: a major bump, a compatibility note, and coordinated
  consumer changes in one project Trail.
- The taxonomy version is part of `ClassificationResult` and `ModelArtifactMetadata`
  so models and app negotiate; a taxonomy change that alters category meaning is a
  major change (it affects shipped models).

## Architectural invariants

- Contracts depend on **nothing** internal (no cycles).
- Keep contracts minimal and stable; do not add speculative fields. Tier-1
  contracts (`Taxonomy`, `ClassificationResult`, `FeedbackEvent`,
  `ModelArtifactMetadata`) change rarely (docs/07).
- The detection taxonomy is **fixed** (6 categories); do not add categories without
  an ADR — it ripples to the model, training data, and UI.

## Testing responsibilities

- Schema validation; golden round-trips; **backward-compatibility tests** (old
  payloads still parse under additive changes).

## Documentation responsibilities

- Maintain the compatibility matrix and a CHANGELOG; document each taxonomy change
  and its migration impact.

## Cross-repository change protocol

- You are the hub. Every breaking change opens one project Trail with changes in
  this repo and all affected consumers; merge contracts first, then consumers
  (docs/15).

## Entire workflow expectations

- Capture enabled; private checkpoints; manual push. This repo's Trails usually
  span multiple repos — keep the intent and the compatibility impact explicit.

## Definition of done

Schema change is correctly versioned; compatibility tests pass; CHANGELOG + matrix
updated; consumers coordinated (for breaking changes); Trail documents impact.
