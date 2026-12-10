---
id: "036a-bdd"
trail: E
repository: et/unpolar/unpolar
depends_on: []
verifies: "036a"
status: Merged
merged_into: "036a"
---
# 036a-bdd. Behavioral spec for 036a: `SitePlugin` contract and `plugin.json` schema in `features/content-filtering/sites/`

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `036a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` behavioral tests directly inside card `036a`'s PR using Vitest (`@task-036a`) rather than a separate repository or blocking PR.

**[user requirement, 2026-11-29 UTC; amended 2026-12-09 by ADR-0064]** Verify with
native Vitest tests that [036a](036a-sites-repository.md) establishes
`features/content-filtering/sites/` inside `et/unpolar/unpolar` with a versioned
`SitePlugin` contract (DOM extraction + `EmptyText`/`Degraded` + canonical
domain aliases, zero messaging/storage/presentation capabilities) and schema
checks that refuse unsafe `plugin.json` declarations, under the
[inline test protocol](../bdd-follow-ups.md).

## Read first

- [Inline test protocol](../bdd-follow-ups.md)
- [Task 036a](036a-sites-repository.md) and the sources its Read first lists

## Behavior checks

Every behavioral check carries `@task-036a`; B1 and B2 also carry `@REQ-SITE-CHOICE`.

- **B1.** Given a `plugin.json` that declares `<all_urls>`, and another that
  declares a wildcard host, when the `make check-fast` validator runs, then
  each fails naming the file and the field.
- **B2.** Given a `plugin.json` with a `SiteId`, a name, literal `https`
  match patterns, `canonical_domain_aliases` (e.g., `{"twitter.com": "x.com"}`
  between distinct `RegistrableDomain`s), and
  its declared reads, when the validator runs, then it passes.
- **B3.** Given a fixture plugin that imports a messaging, storage or
  presentation API, when `DEP-01` / `PURE-01` runs, then `make check-fast`
  fails naming the import.
- **B4.** Given a consumer of the `SitePlugin` contract, when it is type
  checked (`tsc --strict`), then it exposes page matching, item discovery,
  bounded text-source extraction (`EmptyText` vs `Degraded`), identity and
  revision, snapshot hook and presentation anchors and nothing else, and the
  contract names its `VERSION`.
- **B5.** Given an inline lint suppression (`eslint-disable`) and a 1,001-line
  file under `features/content-filtering/sites/`, when `make check-fast` runs,
  then `LINT-01` and `SIZE-01` fail naming each file (while docstrings stay
  accepted).

## Architecture checks

- **A1.** Given `modules.yaml` and `tools/repo/protected-paths.yaml`, when
  checked by `OWN-01` and `POL-01`, then `features/content-filtering/sites/` is
  owned by `content-filtering` and `features/content-filtering/sites/**/plugin.json`
  is protected under `POL-01` (with zero standalone `unpolar-sites` repo in R1).
- **A2.** Given a violation of `SITE-01`, `DEP-01`, `LINT-01`, or `SIZE-01`
  under `features/content-filtering/sites/`, when `make check-fast` runs locally
  and in CI, then both fail naming the rule and file.
- **A3.** Given the module and product root, when `OSS-01` runs, then there are
  no private Premium dependencies or references.

## Seeded deviations

On disposable branches:

- Accept a wildcard host in the `plugin.json` check: B1 fails.
- Export a messaging helper from the `SitePlugin` contract: B4 fails.
- Omit `features/content-filtering/sites/**/plugin.json` from protected paths:
  A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
