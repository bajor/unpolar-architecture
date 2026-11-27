---
id: "073"
trail: I
repository: et/unpolar/unpolar
depends_on: ["072a"]
status: Planned
---
# 073. Own filters, their limits and the filter gate

**[design choice]** Filter definitions and the gate rule are pure policy, and only the user's commands change a revision.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [ADR-0033](../../adr/0033-user-filters-with-gates.md) and [ADR-0039](../../adr/0039-filters-attach-to-sites.md)
- [Filters at inference](../../30-inference-placement.md#305-filters-at-inference)
- [FILTER-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Model a filter in `filter-settings` as an immutable revision entry: id, answer
   type, question, options, hiding answers, threshold, active flag, position,
   origin and the `SiteId`s it is attached to, with the limits of ADR-0033
   enforced at construction and at most `max_filters_per_site` attachments
   to one site (ADR-0039) enforced in `FilterTransition`.
2. Implement `FilterGate.covers` as the only place the gate rule lives: the sum
   of the hiding answers' probabilities above the threshold, and for a scale the
   levels at or above the chosen one.
3. Implement `EvaluatePresentation` so an item is covered as soon as one gate
   fires while every active filter attached to the page's site is still
   asked, and a threshold or hiding-answer change applies from the cache
   without inference.

## Verification and evidence

FILTER-01 and FILTER-02 property tests: no path other than a user command changes a revision; at most `max_filters_per_site` filters are attached to one site and the 11th attachment is rejected naming the cap; a filter not attached to the page's site is never asked; a changed threshold changes coverage without a new inference; a changed question is a new digest.

## Stop conditions

Do not duplicate the gate rule in presentation or in the runtime, and do not let a governor action drop a filter or shorten a question.

## Acceptance

One pure implementation of the gate decides coverage, and filter revisions are immutable and user-owned.
