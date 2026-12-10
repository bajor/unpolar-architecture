# AGENTS.md: et/unpolar/unpolar-sites (Deferred to R2 by ADR-0064)

> **Deferred to R2 ([ADR-0064](../../docs/adr/0064-architecture-review-hardening.md)):**
> For R1, the two bundled site plugins (`x` and `instagram`) live directly inside
> `et/unpolar/unpolar` under `features/content-filtering/sites/`. A separate
> `et/unpolar/unpolar-sites` repository is created in R2 only if imported-site
> document publishing needs an independent public repository.

This template covers unpolar's site plugins and published site documents
(architecture section 6, ADR-0038): the `SitePlugin` contract, the bundled
plugins with their `plugin.json`, the site-document format with its validator,
conformance fixtures and engine, and the documents in `documents/` that the
app links to on entire.com. Once extracted in R2+, the product pins a tag of it
in `pnpm-lock.yaml` and builds the plugins into its signed extension; this
repository depends on no other unpolar repository.

- TypeScript `strict` with `noUncheckedIndexedAccess` and
  `exactOptionalPropertyTypes`; ESLint strict-type-checked with
  `noInlineConfig`. The validator and the selector grammar are pure functions.
- A plugin supplies DOM knowledge only, through the `SitePlugin` contract:
  page matching, which elements are items, each item's bounded text, its
  identity and revision, a snapshot hook for virtualized elements, and the
  anchors where the host dims an item and (in R2+ Premium) places its minus
  control. Never add
  messaging, storage, presentation, inference, settings or timing logic to a
  plugin; the product's host owns all of it (ADR-0038).
- Bound extraction to the item text byte cap before building a large string.
  Never extract author names, handles, avatars, profile links, timestamps or
  engagement counts; the plugin fixtures assert it (PRIV-01).
- A plugin's identity is written once, in its `plugin.json`: `SiteId`, name,
  literal `https` match patterns and what it reads. No `<all_urls>` and no
  wildcard host (SITE-01). Changing a plugin's patterns or reads widens what
  the extension reads, so it is a protected change here and again in the
  product when the pin moves.
- The site-document format is defined in architecture section 6; the schema,
  limits and grammar here implement it, and its conformance fixtures hold one
  valid example and one refusal per rule, each naming the field and the limit.
  The product's Swift validator must pass the same fixtures (SITE-02). Never
  loosen a limit to admit a document.
- No document's text is ever evaluated, compiled or injected as code, in the
  engine or anywhere else: no `eval`, `new Function`, `Blob` or `data:` script
  URL, `executeScript` with document text, or dynamic import (SITE-02).
- A published document in `documents/` validates, extracts at least one item
  from its own synthetic fixture page and holds no prose except its name. It
  carries no question, answer, threshold or hiding rule: the user writes the
  filters (REQ-AGENCY).
- Fixtures are synthetic DOM. Never commit captured page text, real posts,
  screenshots of real accounts or user content.
- Never write inline lint or type suppressions (`eslint-disable`, `LINT-01`,
  replacing `CMT-01` per ADR-0064); keep comments brief and limited to
  non-obvious invariants or `ponytail` markers. Tag
  every test that covers a requirement with its REQ ID; the product's TRACE-01
  reads those tags at the pinned commit.
- Before any push (if extracted as a standalone repository in R2+), run every
  verification skill in `.agents/skills/`, including
  `.agents/skills/verify-performance-sync/SKILL.md` whenever any script bundle
  cap (`PERF-04`), selector budget, or extraction performance bound changed,
  updating `github.com/bajor/unpolar-performance` if out of sync before
  pushing (task `036d`). The advisory `architecture-diagram` skill re-renders
  `docs/diagrams/architecture.svg` from the workspace manifests when run on
  demand or nightly (`DIAG-01`, ADR-0064). Never hand-edit the SVG.
- Report what you did not verify. The Safari journeys run in the product, so a
  plugin change is not verified in Safari until the product moves its pin.
