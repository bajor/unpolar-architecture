---
id: "074-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: ["074"]
verifies: "074"
status: Planned
---
# 074-bdd. Gherkin scenarios for 074: Filter editor, starter library and Try it

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [074](074-filter-editor-and-try-it.md) lets the user write,
preview, activate and change a filter of 2 to 5 answers on each site, on
the device, and that no filter is active unless the user made it so, under
the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 074](074-filter-editor-and-try-it.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-074` and `@REQ-USER-FILTERS`; B1 also carries
`@REQ-AGENCY`.

- **B1.** Given a fresh install, when the user opens a site's filter list and
  the starter library, then no filter is active, and each template can be
  edited and stays inactive until the user adds it, which puts it on that
  site.
- **B2.** Given a site's list in the editor, when the user adds a filter,
  then it starts with the answers yes, no and maybe, yes selected and the
  threshold 0.8; after the user writes a question and five answers, selects
  two of them and moves the threshold, it is saved on that site exactly as
  written.
- **B3.** Given a question or an answer typed past its character limit, and
  a filter of 2 answers and one of 5, when the user edits each, then the
  editor shows the character limit while typing and writes no revision, and
  it offers no answer removal at 2 answers and no addition at 5.
- **B4.** Given X and YouTube each holding `max_filters_per_site` filters,
  when the user adds one more on each, then the editor shows the cap as the
  reason and adds no filter (FILTER-02).
- **B5.** Given synthetic collected rows, when the user runs Try it on the
  filter being edited, then each row shows its probability, and no collected
  row or filter revision is written.
- **B6.** Given that filter active and a fake `DecisionEngine` at the pinned
  package's boundary that returns a probability above its threshold for an
  item of the filter's site, when the item is evaluated, then
  `EvaluatePresentation` returns it covered, naming the filter.
- **B7.** Given a filter whose hiding answers are the first and the third of
  its four answers, when the user reorders the answers, then the same two
  answers stay selected.
- **B8.** Given Try it results on screen, when the user moves the threshold
  or changes the hiding answers, then the shown probabilities are re-applied
  with no call to a fake `DecisionEngine` at the pinned package's boundary;
  when the user edits the question or an answer, then the rows are asked again.

## Architecture scenarios

- **A1.** Given B2 to B5, B7 and B8, when the network traffic of the editor
  and of Try it is observed, then they make no request (REQ-LOCAL-INFERENCE).
- **A2.** Given each starter template, when its wording is looked up in
  section 30.7, then it is wording the owner decided there.
- **A3.** Given the editor and Try it screens, when the app's UX and visual
  skills of tasks P10 and P12 review them, then each reports pass
  (`@agent`).

## Seeded deviations

On disposable branches:

- Ship one starter template active: B1 fails.
- Refuse an 11th filter without showing the reason: B4 fails.
- Let Try it save the filter being edited: B5 fails.
- Keep the selected answers by position: B7 fails.
- Ask Try it's rows again after a threshold change: B8 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B8, A1 to A3 and the deviations above. The covered item is dimmed on the
page only from task 075, which sends the presentation commands, and 075-bdd
B1 checks that dim.
