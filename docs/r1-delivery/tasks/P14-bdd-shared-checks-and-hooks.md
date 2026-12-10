---
id: "P14-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P14"
status: Merged
merged_into: "P14"
---
# P14-bdd. Gherkin scenarios for P14: Shared checks and hooks

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P14` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P14`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P14](P14-shared-checks-and-hooks.md) runs every check through
one `make` target from the hooks and from Buildkite, blocks commits and
pushes that fail, and lists every `AGENTS.md` rule with one
classification, under the [follow-up protocol](../bdd-follow-ups.md). This
card also covers redirect card 014, the local validation hooks that P14
absorbed.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P14](P14-shared-checks-and-hooks.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-P14`.

- **B1.** Given a fixture repository with a staged `visual-check` failure,
  when a commit is attempted, then the pre-commit hook refuses it.
- **B2.** Given an app change without its device record, when a push is
  attempted, then the pre-push hook refuses it.
- **B3.** Given a Mermaid block and a text diagram line of 81 columns, when
  `make check-fast` runs, then each fails naming the file and the rule.
- **B4.** Given `make bootstrap` run twice, when a commit is made, then each
  hook runs once, Entire's capture hook still runs, and no global Git
  setting or checkpoint-upload setting changed.

## Architecture scenarios

- **A1.** Given the hook files and the pipeline files, when the commands
  they run are listed, then each is a `make` target, a shared-check plugin
  step at the pinned tag whose local equivalent the documentation names, or
  the `policy-gate` step that uploads the protected-path block
  ([section 24.4](../../24-buildkite-automation.md#244-protected-path-block)),
  and none holds check logic of its own.
- **A2.** Given every rule in the root and nested `AGENTS.md` files, when
  the catalog list is read, then each rule appears once with one
  classification: automated with gate, command and stage; automated by a
  named later task; or judgment with the skill that covers it.
- **A3.** Given a failing check, when it runs from the pre-commit hook and
  through its `make` target, then both report the same failure.

## Seeded deviations

On disposable branches:

- Move the Mermaid check from its `make` target into the hook file:
  A1 fails.
- Remove one `AGENTS.md` rule from the catalog list: A2 fails.
- Let a second bootstrap install the hooks again: B4 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B4, A1 to A3 and the deviations above.
