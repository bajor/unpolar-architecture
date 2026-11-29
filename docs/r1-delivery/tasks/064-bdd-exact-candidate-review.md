---
id: "064-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: ["064"]
verifies: "064"
status: Planned
---
# 064-bdd. Gherkin scenarios for 064: Exact-candidate review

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

Every scenario carries `@task-064`; B1 also carries `@REQ-INFORMED-CONSENT`
and `@REQ-SITE-CHOICE`, and B2 `@REQ-USER-FILTERS` and `@REQ-USER-MODELS`.

- **B1.** Given the sealed candidate with no model activated, when its
  journeys run on the floor devices, then missing and outdated consent block
  collection, every site starts off, a mark collects a paired sample with
  the app closed, a crash and retry duplicate nothing, and a removed row
  stays removed (`@device`).
- **B2.** Given the same candidate with the prebuilt defaults active, when
  the journeys run again, then they give the same outcomes, and filters
  with "Try it", dim and reveal, model import, choice and rollback, and an
  imported site work as the R1 scope states (`@device`).
- **B3.** Given every delivered R1 requirement portion, when TRACE-01 runs
  on the candidate's exact commit, then each portion has tagged coverage,
  the follow-up scenarios included, and no R3 portion counts as delivered.
- **B4.** Given the candidate's evidence records, when their source and
  payload identities are compared with the candidate, then every record
  names it, and a record from an earlier revision is reported stale.
- **B5.** Given the candidate's record in `verification/history/`, when
  `tools/repo check-verification` runs, then it passes only when every
  required skill passed and every dismissal has a reason.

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
B5, A1, A2 and the deviations above. The independent review itself stays a
recorded review of the exact revision; a scenario does not replace it.
