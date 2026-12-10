---
id: "P03b-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P03b"
status: Merged
merged_into: "P03b"
---
# P03b-bdd. Gherkin scenarios for P03b: Architecture-diagram verification skill

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P03b` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P03b`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P03b](P03b-architecture-diagram-skill.md) keeps the committed
architecture diagram equal to a fresh, deterministic render of what the
repository declares, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P03b](P03b-architecture-diagram-skill.md) and the sources its Read
  first lists

## Dependencies

Task P03b ran beside the chain before a Gherkin runner existed, so this
card runs after P08-bdd, and no card waits for it
([order](../bdd-follow-ups.md#order)).

## Behavior scenarios

Every scenario carries `@task-P03b`.

- **B1.** Given an unchanged tree, when `tools/repo gen-arch-diagram` runs
  twice, then both renders are byte-identical to the committed
  `docs/architecture/diagrams/architecture.svg`.
- **B2.** Given a staged new module in `modules.yaml` without a regenerated
  diagram, when the pre-commit hook runs, then DIAG-01 refuses the commit
  naming the diagram file; after regenerating, the same change passes.
- **B3.** Given a new declared dependency edge without a regenerated
  diagram, when `make check-fast` runs, then DIAG-01 fails naming the file;
  after regenerating, it passes.
- **B4.** Given a fresh session asked to push a change that adds a module,
  when it follows the `architecture-diagram` skill, then it regenerates the
  diagram and commits it in the same change, and edits neither the SVG nor
  the generator by hand (`@agent`).

## Architecture scenarios

- **A1.** Given a fixture repository whose only declaration of an edge is
  in its SwiftPM manifest, when the generator renders it, then the edge
  appears, because the diagram reads the build manifests and no hand-kept
  list.
- **A2.** Given a change that edits `.agents/skills/architecture-diagram/`
  together with a product file, when SKL-02 runs, then it fails naming the
  skill, because its path is in `verification_skills`.
- **A3.** Given a fresh session at the root, when it lists its skills, then
  it discovers `architecture-diagram`, and the skill names the generator
  command and the committed path (`@agent`).

## Seeded deviations

On disposable branches:

- Write the render time into the SVG: B1 fails.
- Let DIAG-01 compare the modules but not the edges: B3 fails.
- Draw the edges from a hand-kept list: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B4, A1 to A3 and the deviations above.
