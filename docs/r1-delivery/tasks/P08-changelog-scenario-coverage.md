---
id: "P08"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P07"]
status: Planned
---
# P08. Link each changelog entry to passing native behavioral tests

**[user requirement, 2026-11-18; amended 2026-12-09 by ADR-0064]** Each new
changelog entry links to passing behavioral acceptance tests written in native
**Swift Testing (`@Test`), Vitest, pytest or XCUITest** (no external Gherkin
`.feature` runner in R1). The link is explicit and machine-checkable.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Map sources](../../23-feature-maps-and-formal-verification.md#231-map-sources)
- [TRACE-01 and TEST-01](../../20-enforcement.md#203-gate-catalog)

## Dependencies

- P07: changelog entry IDs and `check-changelog`.

## Deliver

1. Define the native behavioral-test tagging convention for Python (`pytest`
   markers), Swift (Swift Testing `@Test` traits/names and XCUITest names) and
   TypeScript (`vitest` `describe`/`it` tags) — no third-party Gherkin runner
   is added in R1 ([ADR-0064](../../adr/0064-architecture-review-hardening.md)).
2. Link: a behavioral test carries the changelog entry ID and `@task-<ID>`
   tag (plus active `REQ-*` tags where applicable). An entry may link several
   tests; each new entry needs at least one. Document the rule next to the
   changelog format.
3. Add `make check-scenarios` and `tools/repo check-scenarios`. For each entry
   new against the merge base, verify its linked native tests exist and ran on
   the exact commit, failing on: no linked test, a failed or skipped test, a
   tag naming an unknown entry, or results from another commit.
4. Add the root skill `.agents/skills/scenario-coverage/SKILL.md`. It checks
   that linked behavioral tests and `@task-` tests drive public interfaces or
   external boundaries rather than internal collaborators or mocks. Add its
   path to `verification_skills` (SKL-02, task P03a).
5. Make the same command enforce BDD-01: every non-device/non-release
   behavioral test tagged `@task-<ID>` runs in `make check`, and a `@task-`
   tag naming no active card fails. Once the product pins `unpolar-inference`,
   also read its `@task-` tags at the pinned revision.
6. Keep the BDD-01 row in the gate catalog synchronized with this command.

## Verification and evidence

Use fixtures: an entry with no scenario; a scenario with an undefined step; a
failing step; a passing scenario; results copied from the parent commit; a
failing `@task-` scenario whose entry is not new; a `@task-` tag that names no
card; a `@device`, an `@agent` and a `@release` scenario in the affected
closure; a change declared as a follow-up that also edits a product file; a
fixture pin of another repository whose `@task-` tag names no card. Seed a
linked scenario and a `@task-` scenario that each assert on a mock of an
internal collaborator; the skill reports both.

## Stop conditions

Do not add scenarios that only mention an ID, and do not mark steps pending to
pass. A behavior that has no public observation point is reported, not faked.

## Acceptance

- Each fixture case except the passing one and the `@device`, `@agent` and
  `@release` scenarios fails, naming the entry ID, the tag or the file, and
  the reason.
- The passing scenario passes only with results for the exact commit.
- The failing `@task-` scenario fails the check although its entry is not
  new, and the `@task-` tag that names no card fails with the tag named.
- The check runs none of the `@device`, `@agent` and `@release` scenarios,
  and the follow-up change that edits a product file fails with the file
  named.
- The skill rejects both mock-only scenarios and accepts one that drives the
  public interface.
