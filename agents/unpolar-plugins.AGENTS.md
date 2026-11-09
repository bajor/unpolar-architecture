# AGENTS.md — unpolar-plugins

> Copy this file to the root of the `unpolar-plugins` repository as
> `AGENTS.md`. It extends the shared rules in the architecture repo (docs/15).

## Repository purpose

The extensible plugin SDK and the per-site modules (`youtube`, `reddit`, `x`). Each
module implements the versioned `SitePlugin` contract and registers with the SDK.
Adding a site = adding a module, not a repo (ADR-0002).

## You MAY modify

- The SDK: base extractor, dynamic-content observer, presentation applier,
  feedback-control renderer, and the registry.
- Site modules: page matching, extraction of posts/comments/replies, metadata,
  infinite-scroll and virtualization handling, applying presentation instructions,
  rendering `+`/`-` controls.
- Per-module DOM fixtures and resilience tests.

## You MUST NOT modify

- `unpolar-contracts` (depend on `SitePlugin`; propose changes upstream).
- Anything about inference, policy, preference storage, categories, sync, or
  training. Plugins are **stateless extractors/renderers**.
- Another site module when fixing one (keep modules isolated).

## Dependencies and stable contracts

- Depends only on `unpolar-contracts`.
- Implements `SitePlugin`; emits `ContentItem` (raw) and `FeedbackEvent`; consumes
  `PresentationInstruction`.

## Architectural invariants

- **No site-specific code leaks into the core**, and **no core logic leaks into a
  plugin**.
- Plugins **never remove** content; they only apply dim/reveal/reset and preserve
  accessibility and layout.
- Extraction failures **fail open**: degrade to "no items," never crash; a broken
  module can be disabled without affecting others.
- No model inference in the content script; send batched text to the native host
  (the app owns inference).

## Testing responsibilities

- Extraction tests against **captured DOM fixtures** per site; a resilience suite
  for markup drift; contract-conformance tests. Track an extraction-reliability
  metric (docs/19).

## Documentation responsibilities

- Each module documents the pages it supports and its known-fragile selectors;
  note the contract version it implements.

## Cross-repository change protocol

- A new content type or presentation command that needs a contract change opens a
  project Trail including `unpolar-contracts` and `unpolar`
  (docs/15). Otherwise, site-module changes are independent Trails.

## Entire workflow expectations

- Capture enabled; private checkpoints; manual push. Site-module work is usually a
  self-contained Trail; state which site and which pages changed.

## Definition of done

The module implements the current `SitePlugin` version; fixtures + resilience tests
pass; isolation holds (no cross-module or core coupling); fail-open verified; Trail
documents the site, pages, and risks.
