---
id: "036a-bdd"
trail: E
repository: et/unpolar/unpolar
depends_on: []
verifies: "036a"
status: Merged
merged_into: "036a"
---
# 036a-bdd. Gherkin scenarios for 036a: Sites repository and the SitePlugin contract

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `036a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `036a`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [036a](036a-sites-repository.md) created a sites repository whose
contract gives a plugin DOM knowledge only, and whose gates refuse unsafe
declarations, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md), especially
  [where scenarios live](../bdd-follow-ups.md#where-scenarios-live-and-which-runner-runs-them)
- [Task 036a](036a-sites-repository.md) and the sources its Read first lists

## Runner

This is the first follow-up in `et/unpolar/unpolar-sites`. Before writing
scenarios, qualify a maintained Gherkin runner for this repository the way
task P08 step 1 did: record its license and the maintainer's dependency
approval, and add `make check-scenarios`, with P08's failure rules, to this
repository's hooks and build. The product checks this repository's `@task-`
tags at the revision it pins (BDD-01). Later follow-ups in this repository
reuse it.

## Behavior scenarios

Every scenario carries `@task-036a`; B1 and B2 also carry `@REQ-SITE-CHOICE`.

- **B1.** Given a `plugin.json` that declares `<all_urls>`, and another that
  declares a wildcard host, when the `plugin.json` check runs, then each
  fails naming the file and the field.
- **B2.** Given a `plugin.json` with a `SiteId`, a name, literal `https`
  match patterns and its declared reads, when the check runs, then it passes.
- **B3.** Given a fixture plugin that imports a messaging, storage or
  presentation API, when the repository's gates run, then the build fails
  naming the import.
- **B4.** Given a consumer of the published contract package, when it is
  type checked, then it can use page matching, item discovery, bounded
  text-source extraction, identity and revision, the snapshot hook and the
  presentation anchors and nothing else, and the package names its
  `VERSION`.
- **B5.** Given a staged comment and a 1,001-line file, when the pre-commit
  hook runs, then CMT-01 and SIZE-01 refuse the commit naming each file.

## Architecture scenarios

- **A1.** Given the repository's manifests and lock file, when its
  dependencies are listed, then none is another unpolar repository
  ([ADR-0038](../../adr/0038-site-plugins-repository.md)).
- **A2.** Given a violation of each stage-S gate and each gate section 20.9
  says holds there, existing at the commit under test, when the pre-commit
  hook and `make check` run on it, then each fails naming the gate and file
  in the hook or target that runs it.
- **A3.** Given the repository root, when OSS-01 runs over it, then it finds
  Apache-2.0 in `LICENSE` and no private Premium reference
  (REQ-OPEN-SOURCE).

## Seeded deviations

On disposable branches:

- Accept a wildcard host in the `plugin.json` check: B1 fails.
- Export a messaging helper from the contract package: B4 fails.
- Add a dependency on `et/unpolar/unpolar-inference`: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above, and the runner's qualification is
recorded with its license and approval.
