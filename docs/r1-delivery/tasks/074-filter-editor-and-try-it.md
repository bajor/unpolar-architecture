---
id: "074"
trail: I
repository: et/unpolar/unpolar
depends_on: ["073", "073a"]
status: Planned
---
# 074. Ship the filter editor, the starter library and Try it

**[design choice]** The user writes the questions; the app offers examples and shows what a filter does on their own rows before it is active.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [Product intent](../../02-product-business-architecture.md#20-product-intent-and-user-control)
- [ADR-0039](../../adr/0039-filters-attach-to-sites.md) and [ADR-0042](../../adr/0042-site-filters-with-answer-choices.md)
- [Fitness for the task](../../30-inference-placement.md#307-fitness-for-the-task)
- [Starter library](../../08-ml-architecture.md)

## Deliver

1. Build the editor in the containing app as one list per site: the site's
   filters in order, with add, reorder, switch on or off and delete, and the
   `max_filters_per_site` cap read from `perf/budgets.yaml` and surfaced as
   the reason an 11th filter is refused rather than a silent refusal
   (FILTER-02).
2. Edit one filter: the question, 2 to 5 answers the user edits, adds,
   removes and reorders, the selection of one or several hiding answers,
   which stays with its answers when they move, the threshold control, and
   the character limits checked while typing. A new filter starts with the
   answers yes, no and maybe, yes selected and the threshold 0.8
   (ADR-0042).
3. Ship the starter library as editable templates, none active by default;
   adding one puts it on the site being edited.
4. Implement "Try it": run the filter being edited over the user's own
   collected rows, on the device, and show each row's probability. A
   threshold or hiding-answer change re-applies the probabilities already
   shown; a change of the question or of an answer runs the rows again.

## Verification and evidence

Per-app UX and visual checks of task P10 and P12. Journeys: write a filter, preview it on collected rows, activate it and see the item covered; write 10 filters on X and 10 on YouTube and find an 11th refused on each with the cap as the reason; the answer controls offer no removal at 2 answers and no addition at 5; reordering the answers keeps the selected ones selected; in "Try it", moving the threshold or changing the selection runs no inference, and editing the question or an answer runs it again. No network call is made by the editor or the preview.

## Stop conditions

Do not offer an example whose wording the owner has not decided (section 30.7), and do not let the preview write a collected row or a filter revision. Do not hard-code the cap or the answer bounds: read `max_filters_per_site` and the answer limits from `perf/budgets.yaml` (the cap is fixed at 10, [ADR-0039](../../adr/0039-filters-attach-to-sites.md)); task 079 sets `item_latency_p95_max_ms` from the qualifying run at the English input lengths R1 targets.

## Acceptance

A user can write, preview, activate and change a filter on each site without leaving the device, with 2 to 5 answers they edit and one or several that hide, and no filter is active unless they made it so.
