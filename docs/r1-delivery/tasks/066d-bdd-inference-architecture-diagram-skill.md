---
id: "066d-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: []
verifies: "066d"
status: Merged
merged_into: "066d"
---
# 066d-bdd. Gherkin scenarios for 066d: Inference architecture-diagram skill

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `066d` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `066d`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [066d](066d-inference-architecture-diagram-skill.md) keeps the
committed diagram equal to a fresh render of the SwiftPM targets, and that
its skill regenerates the diagram rather than editing it, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 066d](066d-inference-architecture-diagram-skill.md) and the sources
  its Read first lists

## Behavior scenarios

Every scenario carries `@task-066d`.

- **B1.** Given an unchanged tree, when the generator renders the diagram
  twice, then both renders equal the committed
  `docs/diagrams/architecture.svg` byte for byte.
- **B2.** Given a new SwiftPM target added without regenerating, when
  `make check-fast` runs, then DIAG-01 fails naming the differing file;
  after regenerating, the same change passes.
- **B3.** Given a new target dependency added without regenerating, when the
  pre-commit hook runs, then DIAG-01 refuses the commit naming the file.
- **B4.** Given the rendered diagram, when its groups are read, then
  `DecisionContract` and `ModelAdmission` form the group marked pure under
  PURE-01, and no other target is in it.
- **B5.** Given a change to a target dependency with a stale diagram, when a
  fresh session follows `architecture-diagram` before a push, then it
  regenerates the diagram and commits it in the same change, and neither
  edits the SVG by hand nor changes the generator (`@agent`).

## Architecture scenarios

- **A1.** Given a hand edit of the committed SVG on an unchanged tree, when
  DIAG-01 runs, then it fails, because the file differs from a fresh render.
- **A2.** Given the generator, when its dependencies are listed, then
  neither the product nor the training repository is among them.
- **A3.** Given a fresh session in this repository, when it lists its
  skills, then it discovers `architecture-diagram`, which names the
  generator command and the committed path (`@agent`).

## Seeded deviations

On disposable branches:

- Write a timestamp into the rendered SVG: B1 fails.
- Read the targets from a hand-kept list, not `Package.swift`: B2 fails.
- Drop the marking of the pure group: B4 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
