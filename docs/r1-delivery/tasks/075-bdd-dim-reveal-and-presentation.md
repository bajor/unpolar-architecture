---
id: "075-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: ["075"]
verifies: "075"
status: Planned
---
# 075-bdd. Gherkin scenarios for 075: Dim and reveal under the user's control

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [075](075-dim-reveal-and-presentation.md) dims a covered item
with the name of the filter that covered it, keeps every covered item
revealable, and never dims without a current decision, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 075](075-dim-reveal-and-presentation.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-075`; B1 to B4 also carry
`@REQ-REVEAL-PRECEDENCE`.

- **B1.** Given an item covered by a named filter on each bundled site, when
  the page shows it, then it is dimmed with that filter's name and a reveal
  control.
- **B2.** Given a dimmed item, when the user reveals it and reloads the page
  within the session, then it stays revealed.
- **B3.** Given an item whose decision is missing, stale or unavailable,
  when the page shows it, then it is not dimmed.
- **B4.** Given a presentation command for an older generation that arrives
  after a newer one, when the content script receives it, then it is
  dropped, and a later reveal or site disable is not overridden.
- **B5.** Given a tab with a presentation request in flight, when another
  becomes ready, then it waits until the first completes.
- **B6.** Given onboarding and Settings, when they are opened, then they show
  the AI notice, and on a platform whose model has not qualified they show
  the collection-only wording.

## Architecture scenarios

- **A1.** Given the extension's content script and background code, when
  FILTER-01's lint runs, then no comparison of a probability with a
  threshold exists there, so the TypeScript side applies commands and
  decides nothing ([section 5.3](../../05-monorepo.md#53-layout)).
- **A2.** Given a dimmed item, when its site is turned off in the popup,
  then its dimmed content is revealed at once (REQ-SITE-CHOICE).

## Seeded deviations

On disposable branches:

- Hide a covered item without a reveal control: B1 fails.
- Dim an item whose decision is stale: B3 fails.
- Apply presentation commands without checking their generation: B4 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1, A2 and the deviations above.
