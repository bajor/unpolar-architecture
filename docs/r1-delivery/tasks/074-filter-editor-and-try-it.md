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
- [ADR-0039](../../adr/0039-filters-attach-to-sites.md)
- [Fitness for the task](../../30-inference-placement.md#307-fitness-for-the-task)
- [Starter library](../../08-ml-architecture.md)

## Deliver

1. Build the editor in the containing app for all four answer types, with the
   character and option limits, the threshold control, per-site attachment
   and the `max_filters_per_site` cap read from `perf/budgets.yaml` and
   surfaced as a reason rather than a silent refusal (FILTER-02).
2. Ship the starter library as editable templates, none active by default.
3. Implement "Try it": run the filter being edited over the user's own collected
   rows, on the device, and show each row's probability.

## Verification and evidence

Per-app UX and visual checks of task P10 and P12; a journey writes a filter, previews it on collected rows, activates it and sees the item covered. No network call is made by the editor or the preview.

## Stop conditions

Do not offer an example whose wording the owner has not decided (section 30.7), and do not let the preview write a collected row or a filter revision. Do not hard-code the cap: read `max_filters_per_site` from `perf/budgets.yaml` (fixed at 10, [ADR-0039](../../adr/0039-filters-attach-to-sites.md)); task 079 sets `item_latency_p95_max_ms` from the qualifying run at the English input lengths R1 targets.

## Acceptance

A user can write, preview, activate and change a filter without leaving the device, and no filter is active unless they made it so.
