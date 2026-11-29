---
id: "073-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: ["073"]
verifies: "073"
status: Planned
---
# 073-bdd. Gherkin scenarios for 073: Filters, their limits and the filter gate

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [073](073-filters-and-filter-gates.md) keeps filters immutable
and user-owned, decides coverage in one pure gate, and asks only the active
filters attached to the page's site, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 073](073-filters-and-filter-gates.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-073` and `@REQ-USER-FILTERS`; B4 and B5 also
carry `@REQ-AGENCY`.

- **B1.** Given a yes/no/maybe filter that hides on yes with threshold 0.8,
  when `FilterGate.covers` decides items whose probability of yes is 0.81,
  0.80 and 0.79, then only the first is covered, because the sum must be
  above the threshold.
- **B2.** Given a scale filter whose chosen level is 3, when an item is
  decided, then it is covered only when the probabilities of levels 3 and
  above sum to more than the threshold.
- **B3.** Given a site with 10 attached filters, when the user attaches an
  11th, then `FilterTransition` refuses it naming `max_filters_per_site`,
  and the revision is unchanged.
- **B4.** Given a page on a site, when its items are evaluated, then only the
  active filters attached to that site are asked, every one of them is asked
  even after one gate fires, and an item is covered from the first gate that
  fires.
- **B5.** Given a covered item, when the user changes the threshold or a
  hiding answer, then coverage changes from the cached probabilities with no
  new inference; when the user changes the question, then it gets a new
  digest and is asked again.
- **B6.** Given, one per case, an empty question and one of 301 characters,
  one and eleven `Categories` answers, two identical answers, an answer of
  61 characters, an empty and a complete hiding set, and thresholds of 0.00,
  1.00 and 0.83, when each is built into the `FilterDefinition` of an
  `AddFilter` command, then the construction is refused naming its limit,
  and the filter revision is unchanged.
- **B7.** Given a site with three active attached filters and a fourth
  filter attached only to another site, when the handler serves task 072a's
  `InferencePort` for that site, then a fake `DecisionEngine` at the pinned
  package's boundary receives exactly the three attached filters' questions
  per item, with the request's site, profile, artifact identity and context
  revision.

## Architecture scenarios

- **A1.** Given a fixture file outside `FilterGate.covers` that compares a
  probability with a threshold, when `make check` runs, then FILTER-01's
  lint fails naming the file.
- **A2.** Given the commit under test, when PURE-01 runs, then `FilterGate`,
  `FilterTransition` and `EvaluatePresentation` sit in Domain or Application
  targets, which import no clock, IO or platform framework.
- **A3.** Given a new filter state to which no user command was applied,
  when its filters are listed, then the list is empty, so the app presets no
  filter (FILTER-01).

## Seeded deviations

On disposable branches:

- Cover an item whose sum equals the threshold: B1 fails.
- Ask every active filter regardless of its sites: B4 fails.
- Run inference again after a threshold change: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1 to A3 and the deviations above. B6 takes its limits from
[ADR-0033](../../adr/0033-user-filters-with-gates.md) and the
`FilterDefinition` entry of
[section 7](../../07-module-catalog-contracts.md#common-contract-vocabulary).
B7 checks task 072a's port, which has no observation point before this task
adds filters and their site attachments.
