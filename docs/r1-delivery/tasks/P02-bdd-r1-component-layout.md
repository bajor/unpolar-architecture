---
id: "P02-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P02"
status: Merged
merged_into: "P02"
---
# P02-bdd. Gherkin scenarios for P02: R1 component layout and owners

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P02` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P02`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P02](P02-r1-component-layout.md) laid out the R1 components so
that every tracked file has exactly one owner, and that no module the
architecture keeps out of this repository exists, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P02](P02-r1-component-layout.md) and the sources its Read first
  lists

## Dependencies

No Gherkin runner existed before task P08, so this card runs after P01-bdd,
in the original order of group P, and P03-bdd waits for it
([order](../bdd-follow-ups.md#order)).

## Behavior scenarios

Every scenario carries `@task-P02`.

- **B1.** Given each module of task P02's table, when its path is listed,
  then the folder exists with a nested `AGENTS.md`, and `modules.yaml` lists
  the module under `target_release: R1`.
- **B2.** Given a file outside every module and outside the `root` set, when
  `make check-fast` runs, then OWN-01 fails naming the file and the rule.
- **B3.** Given a fixture registry in which two modules claim one path, when
  OWN-01 runs, then it fails naming the path, both modules and the rule.
- **B4.** Given the current tree, when OWN-01 runs, then it passes.
- **B5.** Given a fixture diff that changes `target_release` in
  `modules.yaml`, when the protected-path policy check runs on it, then it
  reports the field as protected.

## Architecture scenarios

- **A1.** Given `modules.yaml`, when its modules are listed, then none is a
  training, `training-export`, decision-runtime or site-plugin module
  (REL-01, [ADR-0036](../../adr/0036-separate-training-repository.md),
  [ADR-0037](../../adr/0037-inference-repository.md),
  [ADR-0038](../../adr/0038-site-plugins-repository.md)). Group I adds
  `model-management`. The R1 closure excludes Premium `device-sync`.
- **A2.** Given `tools/repo/`, the `Makefile` and the root lock files, when
  OWN-01 classifies them, then each belongs to the `root` set and to no
  module.
- **A3.** Given section 5.3 of the imported architecture, when it is read,
  then it records `platform/apple/ios/` and `platform/apple/macos/` as
  separately owned paths.

## Seeded deviations

On disposable branches:

- Let OWN-01 accept a path that two modules claim: B3 fails.
- Count an unowned file as part of the `root` set: B2 fails.
- Add a training module entry to `modules.yaml`: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
