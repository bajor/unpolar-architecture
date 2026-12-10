---
id: "036b"
trail: E
repository: et/unpolar/unpolar-sites
depends_on: []
status: Deferred
release: R2-or-later
---
# 036b. Architecture-diagram verification skill for the sites repository

**[deferred, 2026-12-10 UTC]** Deferred to R2 by [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16): `unpolar-sites` folds into `et/unpolar/unpolar` (`features/content-filtering/sites/`) for R1, covered by `P03b`. Do not execute this card in R1.

**[user requirement, 2026-11-27 UTC]** Right after the repository is created,
generate its architecture-diagram verification skill with the vendored
`create-verification-skill`, so every later push keeps the committed SVG
equal to what the repository builds (DIAG-01). Only its follow-up card waits
for this one.

## Read first

- [Agent protocol](../agent-protocol.md)
- [DIAG-01](../../20-enforcement.md#203-gate-catalog) and
  [the sites repository](../../20-enforcement.md#209-the-sites-repository-deferred-to-r2-by-adr-0064)
- [Skill rules](../../21-skills.md#211-rules)

## Dependencies

- 036a: the repository, its TypeScript workspace, `Makefile`, hooks and
  locked generic skills, including `create-verification-skill` (catalog
  origin [`backnotprop/pstack`](https://github.com/backnotprop/pstack)).

## Deliver

1. Add this repository's own deterministic generator: render the workspace
   packages (the `SitePlugin` contract, the validator, the site-document
   engine and each bundled plugin) and their declared dependency edges, read
   from the workspace manifests, into `docs/diagrams/architecture.svg` with
   stable ordering and no timestamps.
2. Follow `create-verification-skill` once to write
   `.agents/skills/architecture-diagram/SKILL.md`. The surface is the
   repository, not a running app. The skill instructs: regenerate, compare,
   and commit a differing diagram in the same change before pushing; never
   hand-edit the SVG.
3. Run DIAG-01 in this repository's `make check-fast`, hooks and build, under
   the stage-S rules of section 20.9.

## Verification and evidence

Seed a new workspace package without regenerating; the gate fails with the
file named, and regenerating makes the same change pass. Two renders of one
tree are byte-identical.

## Stop conditions

Do not hand-edit the SVG or the vendored generator, and do not add a product,
training or inference dependency to draw the picture: the repository depends
on no other unpolar repository.

## Acceptance

The committed `docs/diagrams/architecture.svg` matches a fresh render, the
seeded package fails DIAG-01 until the diagram is regenerated, and a fresh
session in this repository discovers the skill.
