---
id: "P12-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P12"
status: Merged
merged_into: "P12"
---
# P12-bdd. Gherkin scenarios for P12: Per-app visual review

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P12` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P12`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P12](P12-per-app-visual-review.md) gave each app a visual
skill that reviews every required screenshot against the stated criteria
only, and only after `make visual-check` passes, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P12](P12-per-app-visual-review.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-P12`.

- **B1.** Given a disposable branch with a view whose hierarchy uses color
  only, when a fresh session runs each app's visual skill, then the report
  names the screenshot, the region and the hierarchy criterion (`@agent`).
- **B2.** Given a border around every row and a saturated background, when
  the skill runs, then each is reported with screenshot, region, criterion
  and a concrete change (`@agent`).
- **B3.** Given a failing `make visual-check`, when the visual skill starts,
  then it stops before reviewing any screenshot and reports the failure
  (`@agent`).
- **B4.** Given the unmodified shells, when the skills run, then they pass,
  and each report lists every screenshot it reviewed: iPhone and iPad for
  iOS and the Mac for macOS, light and dark, default and largest text size
  (`@agent`).

## Architecture scenarios

- **A1.** Given `platform/apple/ios/.agents/skills/ios-app-visual/` and
  `platform/apple/macos/.agents/skills/macos-app-visual/`, when GEN-01 and
  SKL-02 run, then each has its discovery links and matches a
  `verification_skills` pattern.
- **A2.** Given each finding of B1 and B2, when it is read, then it cites
  one of task P12's criteria (hierarchy, grouping, saturated color, borders
  or the squint test) and no behavior rule, which task P10 owns (`@agent`).

## Seeded deviations

On disposable branches:

- In a skill-only change, let the visual skill review after a failing
  `visual-check`: B3 fails.
- In a skill-only change, skip the dark-mode captures: B4 fails.
- Remove `ios-app-visual` from `verification_skills`: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B4, A1, A2 and the deviations above. Task P12 seeds text truncated at the
largest accessibility size, but its step 4 lists no criterion for it; until
the owner adds one or drops the seed
([failure policy](../bdd-follow-ups.md#when-a-scenario-fails), item 4), the
handoff records that case as blocked.
