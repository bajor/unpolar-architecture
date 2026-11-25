---
id: "080"
trail: J
repository: et/unpolar/unpolar
depends_on: ["079"]
status: Planned
---
# 080. Define and validate the site document

**[design choice]** A pasted document is either completely valid and saved off, or refused with the field that failed; nothing partial is stored and nothing is repaired.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0035](../../adr/0035-imported-site-plugins.md)
- [The site document](../../06-plugin-architecture.md#the-site-document) and [importing a site](../../06-plugin-architecture.md#importing-a-site)
- [`SiteDocument` and `ImportedSiteTransition`](../../07-module-catalog-contracts.md#important-boundaries)
- [SITE-02 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Add `shared/contracts/site-document/` with the document schema, the selector
   grammar and golden fixtures: the valid example of
   [section 6](../../06-plugin-architecture.md#the-site-document) and one
   fixture per rejection rule. Swift and TypeScript round-trip them (CON-01).
2. Implement `SiteDocument` construction in `filter-settings` Domain: strict
   decoding, every field limit, the selector grammar, the overlap check against
   the generated catalog and the current revision, the SHA-256 identity and the
   imported `SiteId` namespace, which nothing else constructs.
3. Implement `ImportedSiteTransition`: at most 32 saved, every import saved
   off, identical bytes idempotent, and removal that leaves no copy and deletes
   no collected row.

## Verification and evidence

SITE-02's construction and property cases, with one seeded violation per rule recorded with the input that failed; CON-01 round-trips every fixture in both languages; `SiteStatus` property tests cover a saved document whose `format` this version does not read.

## Stop conditions

Do not add a fetch, a rename command, a repair or default-filling path, or a second place that parses or re-validates a document. Do not relax a limit to admit a fixture.

## Acceptance

Every rule of section 6 is enforced at construction, each rejection names its field and limit, and an imported `SiteId` exists only for a document the user confirmed.
