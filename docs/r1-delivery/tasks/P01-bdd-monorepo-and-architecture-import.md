---
id: "P01-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P01"
status: Merged
merged_into: "P01"
---
# P01-bdd. Gherkin scenarios for P01: Monorepo, architecture import and protected first merge

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P01` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P01`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P01](P01-monorepo-and-architecture-import.md) created one
product repository whose documentation checks, hooks and protected-path
block already held at its first merge, under the
[follow-up protocol](../bdd-follow-ups.md). This card also covers redirect
card 006, the repository skeleton that P01 absorbed.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P01](P01-monorepo-and-architecture-import.md) and the sources its
  Read first lists

## Dependencies

No Gherkin runner existed before task P08, so this card runs after P00-bdd,
in the original order of group P, and P02-bdd waits for it
([order](../bdd-follow-ups.md#order)).

## Behavior scenarios

Every scenario carries `@task-P01`; B5 also carries `@REQ-OPEN-SOURCE`.

- **B1.** Given `docs/architecture/README.md`, when it is read, then it
  names one full `unpolar-architecture` commit as the imported source, and
  the backlog sits under `docs/architecture/r1-delivery/`.
- **B2.** Given a staged broken relative link, a staged broken anchor and a
  staged undefined REQ ID, when the pre-commit hook runs on each, then it
  refuses the commit naming the file and the rule, and `make check-fast`
  fails the same way on the same tree.
- **B3.** Given a JSON or YAML file under `docs/architecture/specs/` that
  does not parse, when `make check-fast` runs, then it fails naming the
  file.
- **B4.** Given a fixture diff that changes a lock file, and one that
  changes a path under `.buildkite/`, when the protected-path policy check
  runs on each, then it reports the path as protected, so the build waits
  for a maintainer (POL-01, PKG-01).
- **B5.** Given a clean public clone with no credentials, when
  `make bootstrap` and `make check` run, then both succeed without a private
  dependency.

## Architecture scenarios

- **A1.** Given the repository root, when its files are listed, then it
  holds an Apache-2.0 `LICENSE`, `AGENTS.md`, a `CLAUDE.md` that imports
  `AGENTS.md`, and a `Makefile` with `bootstrap`, `check-fast` and `check`.
- **A2.** Given the tooling lock, when its YAML parsers are listed, then
  there is exactly one, the maintained parser of section 5.3.
- **A3.** Given the hook, pipeline and `tools/repo` files, when they are
  searched for the protected-path patterns, then
  `tools/repo/protected-paths.yaml` is the only one that lists them
  (section 20.4).

## Seeded deviations

On disposable branches:

- Skip anchors in the link check: B2 fails.
- Remove the lock files from the protected patterns: B4 fails.
- Copy the protected patterns into the pipeline file: A3 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
