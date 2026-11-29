---
type: ADR
status: Proposed
amends: "0033 (answer types, the scale rule and the answer limit), 0039 (decision 1, one filter attached to several sites, and the order for all sites in decision 3) and 0040 (how the configuration merge orders filters and applies the cap, section 9 rules 4 and 5)"
---
# ADR-0042: Each site has its own ordered filters, each a question with 2 to 5 answers

## Context

[ADR-0033](0033-user-filters-with-gates.md) gave each filter one of four
answer types: yes/no/maybe (basal `choice`), yes/no (`noul`), 2 to 10
categories the user names (`choice`), or a scale (`score`) whose hiding
answers are every level at or above one the user picks.
[ADR-0039](0039-filters-attach-to-sites.md) made a filter one definition that
the user attaches to one or more sites, at most 10 per site, asked in one
order shared by every site.

**[user requirement, 2026-11-29]** The owner refined the filter contract:

1. Each website, through its plugin or imported document, has an ordered set
   of 0 to 10 questions.
2. Each question has 2 to 5 answer choices, and the user can edit them.
3. The user edits the question and selects which answers dim an item,
   including several.
4. Every active question of the item's site is evaluated.
5. Changing the hiding answers or the threshold reuses the cached
   probabilities; changing the question text or the answer choices needs
   fresh inference.
6. Reordering the answers keeps which ones the user selected.

**[verified, Entire checkpoint `01M8EBCGQFNYG29QDHKVVE9TRZ`]** On 2026-11-27
the owner asked to "add up to 10 filters to given page". Attaching one filter
to several sites was ADR-0039's elaboration of that request, recorded there
and in section 2.0 as part of the requirement.

Facts that decide the shape:

- **[verified]** basal's `choice` takes 2 to 255 options, and pico's
  calibration file has one `choice` temperature for 2 to 10 options, fitted
  with one option order
  ([research 2026-11-20](../research/2026-11-20-basal-on-apple-devices.md),
  sections 3.4 and 5.4). Two to five answers are therefore one calibrated
  question type, and the order of the answers is part of the prompt that
  their probabilities belong to.
- **[measured]** The prompt-fit run measured the longest filter with ten
  60-character answers
  ([M-2026-11-26](../measurements/2026-11-26-33-7-prompt-fit/index.md)), and
  the feasibility tier's ten filters mixed `noul`, `score` and `choice` of
  three, five and seven options
  ([M-2026-11-24](../measurements/2026-11-24-decision-runtime-spike/REPORT.md),
  section 2).

## Decision

**[user requirement, 2026-11-29; design choice where marked]**

1. **A site owns its filters.** The filter revision holds one ordered list
   of 0 to `max_filters_per_site` (10) filters per `SiteId`. A filter belongs
   to one site, and the same question on two sites is two filters, each
   edited, ordered and switched on its own. An 11th filter on a site is
   refused, naming the cap, whatever other sites hold: X and YouTube can hold
   10 each, 20 in all. The cap counts every filter of the site, on or off, so
   switching one on never exceeds it. **[design choice]** The list of a
   `SiteId` this app version does not know is kept unchanged and inactive, as
   ADR-0039 kept attachments; removing an imported site removes its list, and
   the confirmation says how many filters go with it. ADR-0039 decisions 2 to
   4 are unchanged: the fixed cap in `perf/budgets.yaml`, inference scoped to
   the page's site, and the latency metric at the cap.
2. **A filter is one question with 2 to 5 answers.** The user writes the
   question (1 to 300 characters) and 2 to 5 distinct answers (1 to 60
   characters each), and can edit, add, remove and reorder the answers within
   those bounds. ADR-0033's answer types (rule 1) and its scale rule (rule 2)
   are removed: every filter is asked as one basal `choice` question whose
   options are its answers, in the order the user set. **[design choice]** A
   new filter starts with the answers yes, no and maybe, yes as its hiding
   answer and the threshold 0.8, all editable. A yes/no question is that
   filter with maybe removed, and a scale is written as its levels.
3. **The user selects the hiding answers.** One answer or several hide an
   item, and ADR-0033's gate sums their calibrated probabilities against the
   threshold. **[design choice]** The selection is a non-empty proper subset:
   with every answer selected, an item would be covered whatever the model
   answered.
4. **Answers keep their identity [design choice].** Each answer has an
   `AnswerId` that survives edits of its text and moves of its position, and
   the hiding answers are a set of `AnswerId`s, so reordering the answers
   keeps the selection. A removed answer leaves the selection and a new one
   starts unselected; an edit that leaves no answer selected, or all of them,
   cannot be saved.
5. **What needs fresh inference.** The question digest, which keys the
   cached probabilities, covers only what the model reads: the question and
   the answer texts in their order. Changing the hiding answers or the
   threshold keeps the digest, so the cached probabilities apply at once, on
   pages and in "Try it". Changing the question, an answer's text, the number
   of answers or their order makes a new digest: the item is asked again, and
   nothing cached under the old digest is applied to the new filter.
6. **The site's order.** A site's filters are asked in its order, and a
   covered item names the first filter in that order whose gate fires.
   Reordering a site's filters needs no inference.

Rejected:

- One filter attached to several sites (ADR-0039 decision 1): the owner
  describes each site's own set, and with one shared definition an edit made
  for one site changes what another site covers. It would not save inference
  either, because the cache key includes the site
  ([section 9](../09-data-architecture.md#cache-identity-and-lifetime)).
- Keeping yes/no (`noul`) and scales (`score`) beside `choice`: two to five
  editable answers express both, with one prompt shape and one calibration
  temperature.
- Hiding answers stored by position or by text: a reorder or a rename would
  move or drop the user's selection.
- Reusing cached probabilities after the answers are reordered: the model was
  calibrated with one option order, so the probabilities belong to the order
  they were asked in.
- Up to 10 answers (ADR-0033): the owner set 5.

## Consequences

- REQ-USER-FILTERS and section 2.0 record the per-site sets and the answer
  bounds. In section 7, `FilterDefinition` holds the question, the answers
  with their `AnswerId`s, the hiding set and the threshold; `FilterTransition`
  loses `AttachFilter` and `DetachFilter`, `AddFilter`, `ReorderFilters` and
  `AddSuggestion` name a `SiteId`, and `RemoveSiteFilters` goes with an
  imported site's removal. The export's filter record names its site and
  drops the answer type
  ([section 32.3](../32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol)).
- The longest allowed filter is shorter: five 60-character answers instead of
  ten. How that bears on the storage window is stated once, in
  [section 30.5](../30-inference-placement.md#305-filters-at-inference) item 9.
- The feasibility tier's per-question cost stays a measurement of the shapes
  it ran. PERF-01's fixture set, `max_filters_per_site` filters at the longest
  allowed question and answers, now measures five-answer `choice` filters.
- A question wanted on X and on YouTube is written twice.
- The configuration merge of [ADR-0040](0040-configuration-sync-and-history.md)
  merges each site's list and order instead of attachments, and a filter a
  merge would add past a site's cap is not saved in the revision: its
  conflict keeps the full definition, as for additions past the other limits
  ([section 9](../09-data-architecture.md#configuration-sync-and-restorable-history)
  rule 5).
- The engine still implements `noul` and `score`: DEC-01's golden prompts and
  `basal-selfcheck` cover basal's whole format-2 contract, while filters use
  only `choice`.
- Cards 026c, 061, 072a, 073, 073a, 074 and 075 change.

## Verification

Gates FILTER-01, FILTER-02 and PERF-06 in
[section 20](../20-enforcement.md#203-gate-catalog): construction accepts
exactly 2 and exactly 5 answers and rejects 1 and 6; X and YouTube each take
10 filters and an 11th on either is rejected; an answer reorder keeps the
hiding set; a threshold or hiding-answer change runs zero inference, and a
question or answer change makes a new digest. Contracts `FilterDefinition`,
`FilterTransition`, `FilterPreviewPort` and `EvaluatePresentation` in
[section 7](../07-module-catalog-contracts.md).
