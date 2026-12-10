---
id: "P03a-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P03a"
status: Merged
merged_into: "P03a"
---
# P03a-bdd. Gherkin scenarios for P03a: Verification skills cannot be changed by their own change

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P03a` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P03a`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P03a](P03a-verification-skill-immutability.md) refuses any
change that alters a verification skill together with other files, and lets
a skill-only change through only with a maintainer's approval, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P03a](P03a-verification-skill-immutability.md) and the sources its
  Read first lists

## Dependencies

No Gherkin runner existed before task P08, so this card runs after P03-bdd,
in the original order of group P, and P04-bdd waits for it
([order](../bdd-follow-ups.md#order)).

## Behavior scenarios

Every scenario carries `@task-P03a`.

- **B1.** Given a disposable branch that edits one line of an existing
  verification skill together with a product file, when `make check` runs,
  then SKL-02 fails naming the skill, the file and the base.
- **B2.** Given a skill deletion and a skill rename, each together with a
  product file, when SKL-02 runs, then each fails; given each alone, then
  each passes.
- **B3.** Given a skill edit together with its `skills.lock.json` entry
  only, when SKL-02 runs, then it passes, and the protected-path policy
  check reports the change as protected, so it passes only after a
  maintainer approves it.
- **B4.** Given a staged skill edit mixed with a product file, when the
  pre-commit hook runs, then it refuses the commit; given a staged
  skill-only edit, then it accepts the commit.
- **B5.** Given a staged mixed edit, when the pre-commit hook fails, then
  the failure names `HEAD` as its base; when `make check` fails on the same
  branch, then it names the merge base with `origin/main`.
- **B6.** Given a change that adds a new skill with its pattern, and a
  rebased branch that touches no skill, when SKL-02 runs, then both pass.

## Architecture scenarios

- **A1.** Given the hook, pipeline and `tools/repo` files, when they are
  searched for verification-skill path patterns, then `verification_skills`
  in `tools/repo/protected-paths.yaml` is the only list, and GEN-01 reports
  no second copy.
- **A2.** Given the skills that tasks P04 to P08 created, when
  `verification_skills` is read, then the path of each matches one of its
  patterns.

## Seeded deviations

On disposable branches:

- Count `skills.lock.json` as a product file: B3 fails.
- Compare the pre-commit stage with the merge base: B5 fails.
- Fail a change that only adds a new skill: B6 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1, A2 and the deviations above.
