---
id: "045a"
trail: F
repository: et/unpolar/unpolar
depends_on: ["044", "045", "040"]
status: Planned
---
# 045a. Bundle X and Instagram

**[design choice, amended 2026-12-09 by ADR-0064]** Both R1 plugins are
authored inside `features/content-filtering/sites/` and bundled through a
protected `sites` entry in `modules.yaml`, starting on by default for everyone
who has not turned them off.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0062](../../adr/0062-r1-bundles-x-and-instagram.md),
  [ADR-0064](../../adr/0064-architecture-review-hardening.md) and
  [site plugins](../../06-plugin-architecture.md#site-plugins)
- [Module registry `sites` field](../../05-monorepo.md#54-module-registry)
- [Site catalog generation](037-site-catalog-generation.md) and [bounded observation](044-bounded-browser-observation.md)

## Deliver

1. Add `{id: x, release: R1}` and `{id: instagram, release: R1}` to
   `content-filtering.sites` in `modules.yaml` referencing the local plugins
   under `features/content-filtering/sites/` in one protected change
   ([ADR-0062](../../adr/0062-r1-bundles-x-and-instagram.md),
   [ADR-0064](../../adr/0064-architecture-review-hardening.md) decision 16).
2. Regenerate the site catalog and the manifest's content-script entries from
   the protected `features/content-filtering/sites/*/plugin.json` files (GEN-01),
   verify zero `optional_host_permissions` in R1, and wire both plugins into the
   host's observation and presentation from task 044.
3. Report live plugin health from the host, distinguishing `EmptyText` (skip
   without `Degraded`) and out-of-scope Instagram Explore/Profile grids (idle)
   from genuine structural breakage (`Degraded`, ADR-0064 decision 13). For
   pre-inference `020a` fixture tests (before tasks `072a`/`073` ship real
   `ModelPreparation` and filters), provide a test-only `020a` bridge/status
   stub (`ModelReadiness = .ready`, `hasActiveFilter = true`, excluded from
   Release under `SITE-01`/`REL-01`).

## Verification and evidence

SITE-01: the regenerated manifest has no `<all_urls>`, no
`optional_host_permissions` and no host outside the catalog; a `sites` entry
for a missing plugin fails. A fresh profile shows X and Instagram on, each
reading nothing until Safari allows its own hosts; denying one leaves its
switch on and status `NeedsSafariAccess` without affecting the other. The
policy-gate block holds the change for a maintainer.

## Stop conditions

Keep plugin extraction logic inside `features/content-filtering/sites/` under
`SitePlugin`; do not leak plugin selectors into the host or UI modules.

## Acceptance

Both plugins are bundled from `features/content-filtering/sites/`, listed in
the catalog with canonical domain aliases, inert until their own site is on and
granted, and reported `Degraded` separately only on real structural breakage.
