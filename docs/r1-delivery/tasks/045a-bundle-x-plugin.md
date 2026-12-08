---
id: "045a"
trail: F
repository: et/unpolar/unpolar
depends_on: ["044-bdd", "045-bdd"]
status: Planned
---
# 045a. Bundle X and Instagram

**[design choice]** A plugin reaches users only through a protected pin and a protected `sites` entry in the product, and starts on for everyone who has not turned it off.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0038](../../adr/0038-site-plugins-repository.md) and [site plugins](../../06-plugin-architecture.md#site-plugins)
- [Module registry `sites` field](../../05-monorepo.md#54-module-registry)
- [Site catalog generation](037-site-catalog-generation.md) and [bounded observation](044-bounded-browser-observation.md)

## Deliver

1. Move the sites pin in `pnpm-lock.yaml` to the tag that contains `plugins/x`
   and `plugins/instagram`, and add `{id: x, release: R1}` and
   `{id: instagram, release: R1}` to `content-filtering.sites` in one
   protected change ([ADR-0062](../../adr/0062-r1-bundles-x-and-instagram.md)).
2. Regenerate the site catalog and the manifest's content-script entries from
   the pinned `plugin.json` (GEN-01), and wire the plugin into the host's
   observation and presentation from task 044.
3. Report live plugin health from the host, so that broken extraction on a
   real page shows `Degraded`.

## Verification and evidence

SITE-01: the regenerated manifest has no `<all_urls>` and no host outside the catalog; a `sites` entry for a plugin the pinned package lacks fails. A fresh profile shows X and Instagram on, each reading nothing until Safari allows its own hosts; denying one leaves its switch on and status `NeedsSafariAccess` without affecting the other. The policy-gate block holds the change for a maintainer.

## Stop conditions

Do not add plugin code, extraction rules or selectors in this repository; fix them in the sites repository and move the pin again.

## Acceptance

Both plugins are bundled from a pinned tag, listed in the catalog, inert until their own site is on and granted, and reported degraded separately when extraction breaks.
