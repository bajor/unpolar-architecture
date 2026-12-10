---
id: "P11-bdd"
trail: P
repository: et/unpolar/unpolar
depends_on: []
verifies: "P11"
status: Merged
merged_into: "P11"
---
# P11-bdd. Gherkin scenarios for P11: Typography tokens and visual-check

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `P11` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `P11`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [P11](P11-typography-tokens-and-visual-check.md) caps each app
at three base sizes from one token source that follows the user's text
size, and that `make visual-check` finds sizes by parsing, not by text
search, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task P11](P11-typography-tokens-and-visual-check.md) and the sources its
  Read first lists

## Behavior scenarios

Every scenario carries `@task-P11`.

- **B1.** Given fixture code per app with a fourth base size, a
  `.font(.system(size: 15))` call and a pixel `font-size` in the popup,
  when `make visual-check` runs, then each fails naming the app, the file,
  the line and the sizes found.
- **B2.** Given token-only code, and one token used in an app and in its
  extension, when the check runs, then it passes and counts that token
  once.
- **B3.** Given an unparseable Swift or CSS file, when the check runs, then
  it fails naming the file.
- **B4.** Given a string literal that holds `.font(.system(size: 15))` as
  text, when the check runs, then it counts no size, because it parses the
  source instead of searching its text.
- **B5.** Given each app's shells at the largest accessibility text size,
  when their screens are captured, then their text is larger than at the
  default size.
- **B6.** Given a hand edit to a generated Swift or CSS token file, when
  GEN-01 runs, then it fails naming the file.

## Architecture scenarios

- **A1.** Given `modules.yaml`, when the token component is looked up, then
  it is a registered shared module with its changelog and its drift skill,
  the drift skill's path matches `verification_skills`, and section 5.3
  records the component.
- **A2.** Given B1's fixture staged, when the pre-commit hook runs, then
  `make check-fast` runs `visual-check` and refuses the commit.
- **A3.** Given the tooling lock, when the parsers that `visual-check` uses
  are listed, then each is pinned there.

## Seeded deviations

On disposable branches:

- Count sizes with a text search: B4 fails.
- Let a fixed size that ignores the user's text size pass: B1 fails.
- Remove `visual-check` from `make check-fast`: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above.
