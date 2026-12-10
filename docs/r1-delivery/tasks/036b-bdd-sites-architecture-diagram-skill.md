---
id: "036b-bdd"
trail: E
repository: et/unpolar/unpolar-sites
depends_on: []
verifies: "036b"
status: Deferred
release: R2-or-later
---
# 036b-bdd. Gherkin scenarios for 036b: Sites architecture-diagram skill

**[deferred, 2026-12-10 UTC]** Deferred to R2 by [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16): `unpolar-sites` folds into `et/unpolar/unpolar` (`features/content-filtering/sites/`) for R1, covered by `P03b`. Do not execute this card in R1.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [036b](036b-sites-architecture-diagram-skill.md) keeps the sites
repository's committed diagram equal to a fresh, deterministic render of its
workspace, under the [follow-up protocol](../bdd-follow-ups.md). The
scenarios run on the runner card 036a-bdd qualified for this repository.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 036b](036b-sites-architecture-diagram-skill.md) and the sources its
  Read first lists
- [The sites repository](../../20-enforcement.md#209-the-sites-repository-deferred-to-r2-by-adr-0064)

## Behavior scenarios

Every scenario carries `@task-036b`.

- **B1.** Given an unchanged tree, when the generator renders it, then the
  output equals the committed `docs/diagrams/architecture.svg` byte for
  byte.
- **B2.** Given one tree rendered twice, when the outputs are compared, then
  they are byte-identical.
- **B3.** Given a new workspace package added without regenerating, when
  DIAG-01 runs in the pre-commit hook, then it fails naming the diagram file;
  after regenerating, the same change passes.
- **B4.** Given a new declared dependency edge between workspace packages,
  when DIAG-01 runs, then it fails until the diagram is regenerated.
- **B5.** Given a fresh session in this repository, when it lists its
  skills, then it finds `architecture-diagram`, which names the generator
  command and the committed path (`@agent`).

## Architecture scenarios

- **A1.** Given the generator's dependencies, when they are listed, then
  none is a package of the product, training or inference repository.
- **A2.** Given a hand edit of the committed SVG, when DIAG-01 runs, then it
  fails, so the diagram changes only by regenerating from the manifests.
- **A3.** Given a seeded difference, when the pre-commit hook and
  `make check-fast` run, then both fail with DIAG-01, under the stage-S
  rules of section 20.9.

## Seeded deviations

On disposable branches:

- Write a timestamp into the rendered SVG: B1 fails.
- Read packages from a hand-kept list instead of the manifests: B3 fails.
- Drop DIAG-01 from the pre-commit hook: A3 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above. The Buildkite run of DIAG-01 is
recorded in the handoff from the build itself.
