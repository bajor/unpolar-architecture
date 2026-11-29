---
id: "P08"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P07"]
status: Planned
---
# P08. Link each changelog entry to a passing Gherkin scenario

**[user requirement, 2026-11-18]** A root skill maps each new changelog entry to
a passing BDD/Gherkin scenario that exercises the described behavior. The link
is explicit and machine-checkable.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Map sources](../../23-feature-maps-and-formal-verification.md#231-map-sources)
- [TRACE-01 and TEST-01](../../20-enforcement.md#203-gate-catalog)

## Dependencies

- P07: changelog entry IDs and `check-changelog`.

## Deliver

1. Qualify a maintained Gherkin runner for Python, the language of
   `tools/repo`, and record its license and the maintainer's dependency approval
   (PKG-01). Swift and TypeScript runners are qualified, and added to the
   command, by the first card, implementation or follow-up, that needs a
   scenario step in that language; until then such a step fails the check.
2. Link: a scenario carries a tag equal to the entry ID. An entry may link
   several scenarios; each new entry needs at least one. Document the rule,
   and the folder in each module that holds its scenarios, step definitions
   and fixtures, next to the changelog format.
3. Add `make check-scenarios` and `tools/repo check-scenarios`. For each entry
   new against the merge base, run its tagged scenarios on the exact commit,
   write results that name that commit, and fail on: no scenario, a scenario
   not run, a failed, skipped, pending or undefined step, a tag naming an
   unknown entry, or results from another commit.
4. Add the root skill `.agents/skills/scenario-coverage/SKILL.md`. It checks
   that each linked scenario and each `@task-` scenario drives the behavior
   its entry or card describes through a public interface or external
   boundary, not an internal call or a mock of an internal collaborator, and
   reports the entry or task, the scenario and the result. Add its path to
   `verification_skills` (SKL-02, task P03a).
5. Make the same command run BDD-01: every plain scenario of the affected
   closure tagged `@task-<ID>`, one tagged neither `@device` nor `@agent`,
   runs on the exact commit under the failure rules of step 3, and a `@task-`
   tag naming no active card fails, so the scenarios of a merged
   [follow-up card](../bdd-follow-ups.md) stay regression tests. A change
   whose no-behavior-change declaration (task P07) names a follow-up card
   fails when it changes a file outside the scenario folders of step 2,
   unless the file is a protected path a maintainer approves. Keep the
   plain-scenario part of the BDD-01 row true to what the command does; task
   P15 owns its device-lab part.
6. Add the gate row to the catalog.

## Verification and evidence

Use fixtures: an entry with no scenario; a scenario with an undefined step; a
failing step; a passing scenario; results copied from the parent commit; a
failing `@task-` scenario whose entry is not new; a `@task-` tag that names no
card; a `@device` and an `@agent` scenario in the affected closure; a change
declared as a follow-up that also edits a product file. Seed a scenario that
asserts on a mock of an internal collaborator; the skill reports it.

## Stop conditions

Do not add scenarios that only mention an ID, and do not mark steps pending to
pass. A behavior that has no public observation point is reported, not faked.

## Acceptance

- Each fixture case except the passing one fails with entry ID and reason.
- The passing scenario passes only with results for the exact commit.
- The failing `@task-` scenario fails the check although its entry is not
  new, and the `@task-` tag that names no card fails with the tag named.
- The check runs neither the `@device` nor the `@agent` scenario, and the
  follow-up change that edits a product file fails with the file named.
- The skill rejects the mock-only scenario and accepts one that drives the
  public interface.
