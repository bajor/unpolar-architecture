---
id: "064-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: []
verifies: "064"
status: Merged
merged_into: "064"
---
# 064-bdd. Gherkin scenarios for 064: Exact-candidate review

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `064` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `064`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
exact release candidate the merged task [064](064-exact-candidate-review.md)
verified passes the R1 journeys with and without an activated model, that
every delivered requirement portion traces to its evidence, and that stale
evidence or an unresolved finding blocks readiness, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 064](064-exact-candidate-review.md) and the sources its Read first
  lists
- [Requirement-to-merge chain](../../17-entire-architecture.md#requirement-to-merge-chain)

## Behavior scenarios

Every scenario carries `@task-064`; B1 also carries `@REQ-INFORMED-CONSENT`,
B2 and B13 `@REQ-SITE-CHOICE`, B9 and B10 `@REQ-USER-FILTERS`, B11
`@REQ-USER-MODELS` and B12 `@REQ-IMPORTED-SITES`. B1, B2 and B6 to B13 are
sealed-candidate journeys on the floor devices (`@device`, `@release`); B1,
B2, B6 to B8 and B13 run once with no model activated and once with the
prebuilt defaults active, and B9 to B12 run with the prebuilt defaults active.

- **B1.** Given a missing and then an outdated agreement, when a journey
  starts, then nothing is read or collected.
- **B2.** Given a fresh install, when the agreement is accepted, the
  collection question is answered and the site list opens, then filtering and every site are on and none is marked new.
- **B3.** Given every delivered R1 requirement portion, when TRACE-01 runs
  on the candidate's exact commit, then each portion has tagged coverage,
  the follow-up scenarios included, and no R2 portion counts as delivered.
- **B4.** Given the candidate's evidence records, when their source and
  payload identities are compared with the candidate, then every record
  names it, and a record from an earlier revision is reported stale.
- **B5.** Given the candidate's record in `verification/history/`, when
  `tools/repo check-verification` runs, then it passes only when every
  required skill passed and every dismissal has a reason.
- **B6.** Given collection on and the containing app closed, when the user
  marks an item, then
  the mark and its OK sample are stored as one pair.
- **B7.** Given a crash before a capture's receipt, when the capture is
  retried, then the store holds one pair and no duplicate.
- **B8.** Given a row the user removed, when the app restarts, then the row
  is still removed.
- **B9.** Given a filter written in the editor, when the user runs "Try it"
  on collected rows and saves it, then each row shows its probability and
  the filter is saved as written.
- **B10.** Given that filter active for its domain, when an item it covers
  loads, then the item is dimmed with the filter's name and can be revealed.
- **B11.** Given a valid fixture model release, when the user imports it,
  activates it for one platform and rolls it back, then each step is atomic
  and the other platform's model is unchanged.
- **B12.** Given a confirmed fixture site document, when the user allows its
  hosts with the popup's Allow button and opens its fixture page, then the
  page is read and filtered as a bundled site's page is.
- **B13.** Given a site the user turned off, when its fixture page loads
  before and after a restart, then nothing is read there and it stays off.

## Architecture scenarios

- **A1.** Given a source, dependency or environment change after the
  candidate was sealed, when the release evidence is checked, then the
  affected payload evidence is stale until it is regenerated for one new
  sealed payload.
- **A2.** Given the evidence the journeys produce, when its screenshots,
  logs and uploads are scanned for the synthetic text, then they hold no
  user text and no private identifier.

## Seeded deviations

On disposable branches:

- Untag the only scenario of one delivered portion: B3 fails.
- Run one journey on a build other than the sealed candidate: B4 fails.
- Leave a dismissal without a reason in the record: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B13, A1, A2 and the deviations above. The independent review itself stays a
recorded review of the exact revision; a scenario does not replace it.
