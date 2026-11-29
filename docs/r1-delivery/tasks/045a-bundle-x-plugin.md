---
id: "045a"
trail: F
repository: et/unpolar/unpolar
depends_on: ["044-bdd", "045-bdd"]
status: Planned
---
# 045a. Bundle the X plugin

**[design choice]** A plugin reaches users only through a protected pin and a protected `sites` entry in the product, and starts on for everyone who has not turned it off.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0038](../../adr/0038-site-plugins-repository.md) and [site plugins](../../06-plugin-architecture.md#site-plugins)
- [Module registry `sites` field](../../05-monorepo.md#54-module-registry)
- [Site catalog generation](037-site-catalog-generation.md) and [bounded observation](044-bounded-browser-observation.md)

## Deliver

1. Move the sites pin in `pnpm-lock.yaml` to the tag that contains `plugins/x`
   and add `{id: x, release: R1}` to the `content-filtering` `sites` entry, in
   one protected change.
2. Regenerate the site catalog and the manifest's content-script entries from
   the pinned `plugin.json` (GEN-01), and wire the plugin into the host's
   observation and presentation from task 044.
3. Report live plugin health from the host, so that broken extraction on a
   real page shows `Degraded`.

## Verification and evidence

SITE-01: the regenerated manifest has no `<all_urls>` and no host outside the catalog; a `sites` entry for a plugin the pinned package lacks fails. A fresh profile shows X on, reading nothing until Safari allows x.com; with Safari denying it, X shows `NeedsSafariAccess` and its switch stays on. The policy-gate block holds the change for a maintainer.

## Stop conditions

Do not add plugin code, extraction rules or selectors in this repository; fix them in the sites repository and move the pin again.

## Acceptance

The X plugin is bundled from a pinned tag, listed in the catalog, inert until its site is on, and reported degraded when its extraction breaks.
