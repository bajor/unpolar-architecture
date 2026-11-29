---
id: "036a"
trail: E
repository: et/unpolar/unpolar-sites
depends_on: ["P16-bdd"]
status: Planned
---
# 036a. Create the sites repository and the SitePlugin contract

**[design choice]** Site plugins are their own repository with their own gates; the product builds them into its signed extension from a pinned tag and never loads them at run time.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0038](../../adr/0038-site-plugins-repository.md) and [the repository set](../../05-monorepo.md#51-repository-set)
- [SitePlugin contract](../../06-plugin-architecture.md#siteplugin-contract) and [site plugins](../../06-plugin-architecture.md#site-plugins)
- [The sites repository's gates](../../20-enforcement.md#209-the-sites-repository)
- Its agent template, `agents/unpolar-sites/AGENTS.md` in the architecture
  repository, which becomes that repository's root `AGENTS.md`

## Deliver

1. Create `et/unpolar/unpolar-sites` with Apache-2.0, its `AGENTS.md` and
   `CLAUDE.md`, a strict TypeScript workspace, hooks, a `Makefile`, a
   Buildkite pipeline on the `linux` queue and its locked generic skills.
2. Publish the `SitePlugin` contract package with its `VERSION`: page
   matching, item discovery, bounded text-source extraction, identity and
   revision, the snapshot hook and the presentation anchors, and no messaging,
   storage or presentation capability.
3. Add the `plugin.json` schema and its check: a `SiteId`, a name, literal
   `https` match patterns with no `<all_urls>` and no wildcard host, and the
   declared reads. No plugin exists yet.

## Verification and evidence

Seed a `plugin.json` with `<all_urls>`, one with a wildcard host, a plugin importing a messaging API, a comment and a 1,001-line file; each must fail its gate. Record the first passing build URL. State that the repository depends on no other unpolar repository.

## Stop conditions

This task needs the owner's explicit authorization to create a repository, like task P01. Do not move host behavior (observation, the OK-sample pool, controls, dimming, messaging) into this repository.

## Acceptance

The repository exists with a merge-authority build, its contract package is versioned, and its stage-S gates run from the first merge.
