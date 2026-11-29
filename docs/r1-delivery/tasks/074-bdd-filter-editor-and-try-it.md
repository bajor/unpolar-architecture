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
preview, activate and change a filter on the device, and that no filter is
active unless the user made it so, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 074](074-filter-editor-and-try-it.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-074` and `@REQ-USER-FILTERS`; B1 also carries
`@REQ-AGENCY`.

- **B1.** Given a fresh install, when the user opens the filter list and the
  starter library, then no filter is active, and each template can be edited
  and stays inactive until the user adds it.
- **B2.** Given the editor, when the user writes a filter of each of the four
  answer types within the limits, sets its threshold and attaches it to a
  site, then each is saved exactly as written.
- **B3.** Given a question over the character limit, and an answer list over
  the option limit, when the user saves, then the editor shows the limit that
  stopped it, and no revision is written.
- **B4.** Given a site with `max_filters_per_site` filters attached, when the
  user attaches one more, then the editor shows the cap as the reason and
  makes no attachment (FILTER-02).
- **B5.** Given synthetic collected rows, when the user runs Try it on the
  filter being edited, then each row shows its probability, and no collected
  row or filter revision is written.
- **B6.** Given that filter active and a fake `DecisionEngine` at the pinned
  package's boundary that returns a probability above its threshold for an
  item of the attached site, when the item is evaluated, then
  `EvaluatePresentation` returns it covered, naming the filter.

## Architecture scenarios

- **A1.** Given B2 to B5, when the network traffic of the editor and of Try
  it is observed, then they make no request (REQ-LOCAL-INFERENCE).
- **A2.** Given each starter template, when its wording is looked up in
  section 30.7, then it is wording the owner decided there.
- **A3.** Given the editor and Try it screens, when the app's UX and visual
  skills of tasks P10 and P12 review them, then each reports pass
  (`@agent`).

## Seeded deviations

On disposable branches:

- Ship one starter template active: B1 fails.
- Refuse the 11th attachment without showing the reason: B4 fails.
- Let Try it save the filter being edited: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above. The covered item is dimmed on the
page only from task 075, which sends the presentation commands, and 075-bdd
B1 checks that dim.
