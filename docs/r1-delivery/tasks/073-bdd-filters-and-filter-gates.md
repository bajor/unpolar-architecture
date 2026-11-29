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
and user-owned, decides coverage in one pure gate and asks each item only its
site's active filters, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 073](073-filters-and-filter-gates.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-073` and `@REQ-USER-FILTERS`; B4 and B5 also
carry `@REQ-AGENCY`.

- **B1.** Given a filter with the answers yes, no and maybe that hides on yes
  at threshold 0.8, when `FilterGate.covers` decides items whose probability
  of yes is 0.81, 0.80 and 0.79, then only the first is covered.
- **B2.** Given a filter of five answers that hides on the second and the
  fourth, when an item is decided, then it is covered only when the
  probabilities of those two answers sum to more than the threshold.
- **B3.** Given X and YouTube each holding 10 filters, one of each switched
  off, when the user adds an 11th to either, or one to a fixture site in
  neither the catalog nor the saved imports, then `FilterTransition` refuses
  it naming `max_filters_per_site` or the site, and no site's list changes.
- **B4.** Given a page on a site, when its items are evaluated, then only the
  site's active filters are asked, in its order, all of them even after one
  gate fires, and a covered item names the first of them whose gate fires.
- **B5.** Given a covered item, when the user changes the threshold or the
  hiding answers, then coverage changes from the cached probabilities with no
  new inference; when the user changes the question or an answer's text, the
  answer count or order, then it is asked again under a new question digest.
- **B6.** Given, one per case, an empty question and one of 301 characters,
  one and six answers, two identical answers, an answer of 61 characters, an
  empty and a complete hiding set, a hiding answer the filter does not list,
  and thresholds of 0.00, 1.00 and 0.83, when each is built into the
  `FilterDefinition` of an `AddFilter` command, then the construction is
  refused naming its limit, and the filter revision is unchanged.
- **B7.** Given a site with three active filters and one switched off, and an
  active filter of another site, when the handler serves task 072a's
  `InferencePort` for that site, then a fake `DecisionEngine` at the pinned
  package's boundary gets per item exactly those three questions, in order,
  with the request's site, profile, artifact identity and context revision.
- **B8.** Given a filter with the answers yes, no and maybe that hides on
  maybe, when an `EditFilter` command moves maybe to the first place and
  changes its text, then that answer is still the only hiding answer.
- **B9.** Given an item decided through task 072a's `InferencePort`, when the
  same item and filter are requested again with the same model tuple, then the
  cache answers with no engine call; with another tuple, the engine is asked.

## Architecture scenarios

- **A1.** Given a fixture file outside `FilterGate.covers` that compares a
  probability with a threshold, when `make check` runs, then FILTER-01's
  lint fails naming the file.
- **A2.** Given the commit under test, when PURE-01 runs, then `FilterGate`,
  `FilterTransition` and `EvaluatePresentation` sit in Domain or Application
  targets, which import no clock, IO or platform framework.
- **A3.** Given a new filter state no user command changed, when its filters
  are listed, then the list is empty, so the app presets none (FILTER-01).

## Seeded deviations

On disposable branches:

- Cover an item whose sum equals the threshold: B1 fails.
- Evaluate a page with the active filters of every site: B4 fails.
- Run inference again after a threshold change: B5 fails.
- Let the port ask the active filters of every site: B7 fails.
- Accept an add to a site in neither the catalog nor the saved imports: B3
  fails.
- Keep the hiding answers by position: B8 fails.
- Leave the model tuple hash out of the cache key: B9 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B9, A1 to A3 and the deviations above. B6 takes its limits from
[section 7](../../07-module-catalog-contracts.md#common-contract-vocabulary);
B7 and B9 check task 072a's port, unobservable before this task adds filters.
