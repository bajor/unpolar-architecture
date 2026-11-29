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
- [ADR-0033](../../adr/0033-user-filters-with-gates.md), [ADR-0039](../../adr/0039-filters-attach-to-sites.md) and [ADR-0042](../../adr/0042-site-filters-with-answer-choices.md)
- [Filters at inference](../../30-inference-placement.md#305-filters-at-inference)
- [FILTER-01 and FILTER-02 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Model the filter revision in `filter-settings` as one immutable ordered
   list per `SiteId`. Each entry holds id, question, 2 to 5 answers with
   their `AnswerId`s, hiding `AnswerId`s, threshold, active flag and origin.
   Enforce the `FilterDefinition` limits of section 7 at construction, and
   implement every `FilterTransition` command of section 7, with the site
   catalog and the imported-site revision as inputs and at most
   `max_filters_per_site` filters on one site (ADR-0039). Fixture revisions
   supply imported and unknown `SiteId`s until card 080a constructs them
   from documents.
2. Implement `FilterGate.covers` as the only place the gate rule lives: the
   sum of the hiding answers' probabilities above the threshold, with each
   probability matched to its `AnswerId` only through the filter whose
   question digest it was asked under.
3. Implement `EvaluatePresentation` so an item is covered as soon as one gate
   fires while every active filter of the page's site is still asked in the
   site's order, a threshold or hiding-answer change applies from the cache
   without inference, and a changed question or answer is asked again.

## Verification and evidence

FILTER-01 construction tests: exactly 2 and exactly 5 answers are accepted and 1 and 6 are rejected, as are duplicate answers and an empty or complete hiding set. FILTER-01 and FILTER-02 property tests: no path other than a user command changes a revision; X and a second, fixture site each take 10 filters, and an 11th on either is rejected naming the cap and leaves both sites unchanged; a filter of another site is never asked; reorders accept only a permutation, an edit keeps the filter's site, position and active flag, an add to an unknown site is rejected, and a suggestion whose hiding texts select no answer or every answer is rejected; reordering a filter's answers keeps its hiding answers; a changed threshold or hiding set changes coverage without a new inference; a changed question, answer text, answer count or answer order is a new digest.

## Stop conditions

Do not duplicate the gate rule in presentation or in the runtime, do not keep hiding answers by position or by text, and do not let a governor action drop a filter or shorten a question.

## Acceptance

One pure implementation of the gate decides coverage, filter revisions are immutable and user-owned, and every site holds its own ordered list of 0 to 10 filters of 2 to 5 answers.
