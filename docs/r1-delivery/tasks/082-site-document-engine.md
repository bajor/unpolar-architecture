---
id: "082"
trail: J
repository: et/unpolar/unpolar
depends_on: ["081"]
status: Planned
---
# 082. Run imported sites with the site-document engine

**[design choice]** One bundled content script reads every document; the document supplies selectors and nothing else.

## Read first

- [Agent protocol](../agent-protocol.md)
- [The site-document engine](../../06-plugin-architecture.md#the-site-document-engine) and [ADR-0035](../../adr/0035-imported-site-plugins.md)
- [Platform constraints and activation](../../06-plugin-architecture.md#official-platform-constraints)
- [SitePlugin contract](../../06-plugin-architecture.md#siteplugin-contract)
- [SITE-01, SITE-02, PERF-04, PERF-06 and BUDGET-04](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Implement the engine in `content-filtering` as one content script that
   satisfies the SitePlugin contract for any valid document: container and text
   extraction bounded by `item_text_byte_cap`, item identity, the minus control
   with one OK sample, dim and reveal, generation checks, and `Degraded` when a
   rule matches no element.
2. Register and unregister the engine with `scripting.registerContentScripts`
   for each imported site that is on and granted, and request that document's
   host access inside the popup switch's own handler.
3. Record the Safari behaviour checks for the request route and for
   registration surviving a restart, as
   [section 6](../../06-plugin-architecture.md#activation-on-a-page) requires
   for the bundled path, with one fixture document.

## Verification and evidence

Engine fixture tests with the worst allowed document (8 rules of 4 selectors) over the synthetic 200-item feed: PERF-06 work counts, PERF-04 byte cap, SITE-01's off-site zero-extraction cases, BUDGET-04 equal stored text, PAIR-01's single OK sample. SITE-02's lint and build inspection for evaluated or injected document text. An SMK-01 journey dims, marks, reveals and removes on a fixture page.

## Stop conditions

Do not evaluate, compile, inject or dynamically import a document's text. Do not let a document widen a cap, name an address, reach storage or choose a model. Do not register for a host without the user's grant, and do not fall back to a broader pattern than the document declares.

## Acceptance

An imported fixture document dims and captures on a fixture page exactly as a bundled plugin does, loads no code while its site is off, and reports degraded extraction instead of guessing.
