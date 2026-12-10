---
id: "036d"
trail: E
repository: et/unpolar/unpolar-sites
depends_on: ["036b", "P01a"]
status: Deferred
release: R2-or-later
---
# 036d. Pre-push performance-sync verification skill (`verify-performance-sync`) for the sites repository

**Deferred by [ADR-0064](../../adr/0064-architecture-review-hardening.md):** for
R1, the two bundled site plugins (`x` and `instagram`) live directly inside
`et/unpolar/unpolar` under `features/content-filtering/sites/` (covered by task
[P03d](P03d-product-performance-sync-skill.md)). This card applies only if
`et/unpolar/unpolar-sites` is extracted as a separate repository in R2+.

**[user requirement, 2026-12-10 UTC]** If `et/unpolar/unpolar-sites` is
extracted in R2+, install a local `verify-performance-sync` verification skill
and mandate running it before every push in root `AGENTS.md`: whenever a change
touches script bundle size limits (`PERF-04`), selector budgets, or extraction
performance bounds, check that `github.com/bajor/unpolar-performance` is in
sync and update it before pushing.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Task 036b](036b-sites-architecture-diagram-skill.md) and
  [Task P01a](P01a-performance-reports-for-every-repository.md)
- Reference implementation:
  `unpolar-architecture/.agents/skills/verify-performance-sync/`

## Deliver

1. Add `.agents/skills/verify-performance-sync/` inside
   `et/unpolar/unpolar-sites` watching bundle size caps (`PERF-04`), DOM
   selector limits (`perf/` / `schema/`), and content-script hot paths; verify
   parity with `github.com/bajor/unpolar-performance` (`src/inne.html` section 7
   script limits) and run `make check` there before push.
2. Update root `AGENTS.md` in `et/unpolar/unpolar-sites` to mandate running
   `.agents/skills/verify-performance-sync/SKILL.md` before every push whenever
   any performance-related file changed.

## Inline behavioral checks (`@task-036d`)

Implement inside `036d`'s PR if `unpolar-sites` is extracted in R2+, with a
native fixture negative proof confirming clean pass and non-zero failure on
seeded script-budget drift.

## Acceptance

- If `et/unpolar/unpolar-sites` exists, agents discover `verify-performance-sync`
  and root `AGENTS.md` blocks unsynced performance pushes until
  `unpolar-performance` is updated.
