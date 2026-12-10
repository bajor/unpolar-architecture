---
id: "036a"
trail: E
repository: et/unpolar/unpolar-sites
depends_on: ["P00b"]
owner_gate: true
status: Planned
---
# 036a. Create the sites repository, SitePlugin contract, plugin.json schema, and Buildkite pipeline

**[user requirement + design choice, 2026-12-10 UTC, [ADR-0038](../../adr/0038-site-plugins-repository.md), [ADR-0068](../../adr/0068-sites-repository-in-r1-and-github-releases.md)]**
From the start of R1, bundled site plugins (`x` and `instagram`) live in their
own repository `et/unpolar/unpolar-sites` rather than inside
`et/unpolar/unpolar`, publishing immutable HTTPS releases to
`github.com/bajor/unpolar-site-releases`.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0038](../../adr/0038-site-plugins-repository.md),
  [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 13), and
  [ADR-0068](../../adr/0068-sites-repository-in-r1-and-github-releases.md)
- [SitePlugin contract](../../06-plugin-architecture.md#siteplugin-contract) and
  [site plugins](../../06-plugin-architecture.md#site-plugins)
- [The sites repository](../../20-enforcement.md#209-the-sites-repository)
- Its agent template, `agents/unpolar-sites/AGENTS.md` in `unpolar-architecture`,
  which becomes that repository's root `AGENTS.md`

## Deliver

1. Create/populate `et/unpolar/unpolar-sites` (`visibility: public`, Apache-2.0,
   preserving existing remotes; authorize repo creation under `owner_gate: true`
   if not yet created) with root `AGENTS.md` and `CLAUDE.md`, strict pnpm
   TypeScript workspace (`strict`, `noUncheckedIndexedAccess`,
   `exactOptionalPropertyTypes`), ESLint strict-type-checked (`noInlineConfig`,
   `LINT-01`), Vitest (`BDD-01`), `fast-check` (`PROP-01`), untracked
   `.git/hooks/` wrappers (`pre-commit` / `pre-push`, installing into
   `pre-push.pre-entire` when Entire's `# Entire CLI hooks` shim is present and
   guarding `entire hooks git pre-push "$1"` with
   `[ -z "${ENTIRE_CHAINING_PRE_PUSH:-}" ]` so `core.hooksPath` stays unset),
   a `Makefile` (`bootstrap`, `check-fast`, `check`, `check-all`, `skills-sync`,
   `check-skills`), its own `licenses.yaml` (`LIC-01`), and initial
   `skills.lock.json` locking the generic skills already published on
   `github.com/bajor/skills` `main` (`blast-radius`, `correct`,
   `test-unit-review`, `typescript-best-practices`, `create-verification-skill`,
   `maintain-verification-skill`, `tdd`; `simplicity-and-reuse` is synced in
   `036f` after `P00` lands) plus `SKL-02` / `POL-01` protection for
   `skills.lock.json` and `.agents/skills/**`.
2. Configure its Buildkite pipeline (`unpolar-sites`, `provider: entire`,
   `Default cluster`, hosted queue **`linux-small`**; see
   [sites-pipeline.example.yml](../../specs/sites-pipeline.example.yml))
   enforcing stage-`S` gates from the first merge (`FMT-01`, `LINT-01`,
   `PURE-01`, `SIZE-01`, `SITE-01`, `SKL-01`, `SKL-02`, `LIC-01`, `OSS-01`,
   `HYG-01` via `bajor/buildkite-pipelines#v1.6.0` `--staged` / cached
   `gitleaks` from `P00b`, `policy-gate` `POL-01` / `PKG-01`, `TYPE-01`,
   `TEST-01`, `PROP-01`, native Vitest `BDD-01`), and verify read/write mirror
   and release setup against existing `github.com/bajor/unpolar-site-releases`
   (`git@github.com:bajor/unpolar-site-releases.git`) from the initial `main`
   commit.
3. Create `packages/contract/` (`@unpolar/sites-contract` with versioned
   `packages/contract/VERSION`) defining the `SitePlugin` contract: page
   matching, item discovery, bounded text-source extraction, explicit
   `EmptyText` vs `Degraded` outcomes (`ADR-0064` decision 13), identity and
   revision, snapshot hook and presentation anchors — with zero messaging,
   storage, network, or presentation capability in plugin code (`DEP-01` /
   `PURE-01`).
4. Add the `plugin.json` schema ([example](../../specs/plugin.example.json)) and
   its `make check-fast` validator: `SiteId`, name, literal `https` match
   patterns with zero `<all_urls>`, zero wildcard hosts, and zero
   `optional_host_permissions`, optional `canonicalDomainAliases` object mapping
   alias `RegistrableDomain` keys to canonical `RegistrableDomain` values (e.g.
   `{"twitter.com": "x.com"}` — never redundant subdomains, `ADR-0062`,
   `ADR-0064` decision 13), and declared `reads`. No live site plugin
   implementation exists yet (`045` adds `plugins/x` and `plugins/instagram`).

## Verification and evidence

Seed a `plugin.json` with `<all_urls>`, one with a wildcard host, a fixture
plugin importing a messaging API (`browser.runtime`), an inline lint suppression
(`LINT-01`), a 1,001-line file, and an unbumped `packages/contract/VERSION`
check; each fails its gate in `make check-fast` / `make check` and Buildkite.
Record the first passing Buildkite build URL and confirm the repository depends
on no other unpolar repository.

## Stop conditions

Never add `SiteDocument` schemas, validators, engines, `documents/`, or
`plugins/youtube` in R1 (deferred to R2+); never move host behavior
(observation, controls, dimming, messaging, settings) into `@unpolar/sites-contract`;
never create site plugin directories inside `et/unpolar/unpolar`.

## Acceptance

`et/unpolar/unpolar-sites` exists with a green Buildkite merge-authority build
on `linux-small`, fast-forward parity with `github.com/bajor/unpolar-site-releases`,
the versioned `SitePlugin` contract and `plugin.json` schema/validator, and
stage-`S` gates (`SITE-01`, `PURE-01`, `LINT-01`, `HYG-01`, `LIC-01`, `OSS-01`,
`SKL-01`, `POL-01`) enforced from the first merge.
