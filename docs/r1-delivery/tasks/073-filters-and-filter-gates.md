---
id: "073"
trail: I
repository: et/unpolar/unpolar
depends_on: ["072a-bdd"]
status: Planned
---
# 073. Own filters, their limits and the filter gate

**[design choice]** Filter definitions and the gate rule are pure policy, and only the user's commands change a revision.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [ADR-0033](../../adr/0033-user-filters-with-gates.md), [ADR-0039](../../adr/0039-filters-attach-to-sites.md), [ADR-0042](../../adr/0042-site-filters-with-answer-choices.md) and [ADR-0045](../../adr/0045-one-filter-per-domain.md)
- [Filters at inference](../../30-inference-placement.md#305-filters-at-inference)
- [FILTER-01 and FILTER-02 in the gate catalog](../../20-enforcement.md#203-gate-catalog)
- [ADR-0060](../../adr/0060-summed-dim-probability-and-threshold-help.md)

## Deliver

1. Model the filter revision in `filter-settings` as one immutable map from
   `RegistrableDomain` to at most one filter. Each filter holds id, question, 2 to 5 answers with
   their `AnswerId`s, hiding `AnswerId`s, threshold, active flag and origin.
   Enforce the `FilterDefinition` limits of section 7 at construction for
   every question, including each Mac question: at least one hiding answer
   and at least one non-hiding answer. Reject the whole command without a
   partial revision if any question is invalid, and
   implement every `FilterTransition` command of section 7, with the site
   catalog and the imported-site revision as inputs, `ReplaceFilter` as the
   only way to a new filter on a domain that holds one (ADR-0045). Fixture
   revisions supply imported sites and domains no site covers until card
   080a constructs them from documents.
2. Implement `FilterGate.covers` as the only place the gate rule lives: the
   sum of the hiding answers' probabilities above the threshold, with each
   probability matched to its `AnswerId` only through the filter whose
   question digest it was asked under.
3. Implement `EvaluatePresentation` so an item is covered when the gate of a question the device asks of its page's domain's active filter fires, a threshold or hiding-answer change applies from the cache
   without inference, and a changed question or answer is asked again.
4. **[user requirement, 2026-12-05 UTC, amended 2026-12-06 and 2026-12-10]**
   A domain's filter holds 1 to 3 questions on iOS and iPadOS and 1 to 9
   questions on macOS in its `FilterRevision` ([ADR-0066](../../adr/0066-three-ios-nine-macos-questions.md)),
   and `FilterTransition`'s `AddQuestion`, `EditQuestion`, `RemoveQuestion`
   and `MoveQuestion` change them (section 7); `AddQuestion` is rejected past
   three questions on iOS/iPadOS and past nine on macOS. `EvaluatePresentation`
   asks the questions in order, stops early when any asked question's gate
   fires and names the filter and that question
   ([ADR-0045](../../adr/0045-one-filter-per-domain.md),
   [ADR-0066](../../adr/0066-three-ios-nine-macos-questions.md)). No
   filter is synced
   ([ADR-0056](../../adr/0056-filters-stay-on-their-device.md)).

## Verification and evidence

FILTER-01 construction tests: exactly 2 and exactly 5 answers are accepted and 1 and 6 are rejected, as are duplicate answers and an empty or complete hiding set. FILTER-01 and FILTER-02 property tests: no path other than a user command changes a revision; with a filter for `example.com`, an add for `example.com` from `www.example.com` is rejected naming the held filter and leaves the revision unchanged, while one for the domain of a second, fixture site is accepted; a replace leaves only the new filter and a stale replace is rejected; a filter of another domain is never asked; an edit keeps the filter's `FilterId`, domain and active flag, an add to a domain no site covers is rejected, and a suggestion whose hiding texts select no answer or every answer is rejected; reordering a filter's answers keeps its hiding answers; a changed threshold or hiding set changes coverage without a new inference; a changed question, answer text, answer count or answer order is a new digest.

## Stop conditions

Do not duplicate the gate rule in presentation or in the runtime, do not keep hiding answers by position or by text, and do not let a governor action drop a filter or shorten a question.

## Acceptance

One pure implementation of the gate decides coverage, filter revisions are immutable and user-owned, and every registrable domain holds 0 or 1 filter of 2 to 5 answers.
