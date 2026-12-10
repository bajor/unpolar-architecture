---
id: "036a"
trail: E
repository: et/unpolar/unpolar
depends_on: ["019"]
status: Planned
---
# 036a. Define the SitePlugin contract and plugin.json schema in `features/content-filtering/sites/`

**[design choice, amended 2026-12-09 by ADR-0064]** For R1, site plugins live
directly inside `et/unpolar/unpolar` under `features/content-filtering/sites/`
with protected-path review (`POL-01`), avoiding separate-repository overhead in
R1.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decisions 13 and 16)
- [SitePlugin contract](../../06-plugin-architecture.md#siteplugin-contract) and [site plugins](../../06-plugin-architecture.md#site-plugins)
- [SITE-01 and POL-01](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Create `features/content-filtering/sites/` as a strict TypeScript package
   inside `et/unpolar/unpolar` (owned by `content-filtering` under OWN-01, with
   `features/content-filtering/sites/**/plugin.json` registered in
   `tools/repo/protected-paths.yaml`).
2. Define the versioned `SitePlugin` contract (`VERSION`): page matching, item
   discovery, bounded text-source extraction, explicit `EmptyText` vs
   `Degraded` outcomes (ADR-0064 decision 13), identity and revision, snapshot
   hook and presentation anchors — with zero messaging, storage or presentation
   capability in plugin code (DEP-01 / PURE-01).
3. Add the `plugin.json` schema ([example](../../specs/plugin.example.json)) and its `make check-fast` validator: `SiteId`,
   name, literal `https` match patterns with no `<all_urls>` and no wildcard
   host, optional `canonical_domain_aliases` object mapping alias
   `RegistrableDomain` keys to canonical `RegistrableDomain` values (e.g.
   `{"twitter.com": "x.com"}` — never redundant subdomains, ADR-0062, ADR-0064
   decision 13), and declared reads. No site plugin exists yet.

## Verification and evidence

Seed a `plugin.json` with `<all_urls>`, one with a wildcard host, a plugin
importing a messaging API, an inline lint suppression (`LINT-01`) and a
1,001-line file; each fails its gate in `make check-fast` and Buildkite.

## Stop conditions

Do not create a separate site-plugins repository in R1 (deferred by
[ADR-0064](../../adr/0064-architecture-review-hardening.md)). Do not move host
behavior (observation, controls, dimming, messaging) into the plugin contract
package.

## Acceptance

The `SitePlugin` contract and `plugin.json` schema (including canonical domain
aliases and `EmptyText` vs `Degraded`) live under
`features/content-filtering/sites/` with `SITE-01`, `DEP-01`, `LINT-01` and
`POL-01` enforced from the first merge.
