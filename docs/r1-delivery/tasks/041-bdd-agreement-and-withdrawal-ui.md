---
id: "041-bdd"
trail: E
repository: et/unpolar/unpolar
depends_on: ["041"]
verifies: "041"
status: Planned
---
# 041-bdd. Gherkin scenarios for 041: Agreement and withdrawal UI

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [041](041-agreement-and-withdrawal-ui.md) presents one agreement
bound to the packaged documents, and that nothing collects under missing,
declined, outdated or withdrawn authorization, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 041](041-agreement-and-withdrawal-ui.md) and the sources its Read
  first lists
- [Agreement flow](../../31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)

## Behavior scenarios

Every scenario carries `@task-041` and `@REQ-INFORMED-CONSENT`, B8 also
`@REQ-SITE-CHOICE`, B10 `@REQ-SENSITIVE-BY-DEFAULT` and B11 to B13
`@REQ-COLLECTION-CHOICE`. Journeys drive the
app through the accessibility tree and read authorization from the
extension's native handler.

- **B1.** Given a fresh install, when the app opens, then it shows exactly
  one agreement with its full texts, its summary and one acceptance control
  that is not ticked, and the extension reports every site
  `Paused(agreementMissing)`.
- **B2.** Given the user declines, when the extension asks for
  authorization, then it is refused.
- **B3.** Given the user accepts, when the consent record is read, then it
  names the exact digests of the packaged documents.
- **B4.** Given a packaged document whose version changed, when the app
  opens, then the agreement is shown again and collection stays refused
  until the user accepts it.
- **B5.** Given an accepted agreement and synthetic collected rows, when the
  user withdraws, then collection is refused and no row is erased unless the
  user chooses erasure.
- **B6.** Given the onboarding, when its site list and texts are read, then
  every site is on, no text claims anonymity and no control concerns
  models, export or training, and no text says they already work.
- **B7.** Given synthetic rows and the agreement withdrawn, and separately an
  outdated document set, when the app opens, then the approved deletion
  controls are reachable without a new acceptance, and collection stays
  refused.
- **B8.** Given the onboarding over a fixture catalog of two sites, when the
  user turns one off and continues, then the extension reports it `Off`
  with the other's switch still on, and the Safari access guidance names
  only the site left on.
- **B9.** Given the packaged summary, when its sites bullet is read, then it
  says that every supported site, including one an update adds, is on until
  the user turns it off, and that a site turned off stays off.
- **B10.** Given the packaged summary, when it is read, then it does not
  mention iCloud, and it says that the sites, filters and every other
  setting stay on the device where they were set and never sync
  ([ADR-0063](../../adr/0063-icloud-syncs-only-collected-data.md)).
- **B11.** Given a fresh install and an accepted agreement, when onboarding
  continues, then before the site list it asks whether to collect with
  neither answer selected, the extension reports collection off until the
  user answers, and afterwards it reports exactly the answer given.
- **B12.** Given a second fixture device of the same account, where the
  user answered `on` on the first, when onboarding continues after the
  agreement, then it asks the collection question with neither answer
  selected, because the choice is per device ([ADR-0063](../../adr/0063-icloud-syncs-only-collected-data.md)), and the
  extension reports collection off until the user answers.
- **B13.** Given an accepted agreement and a store whose collection choice
  is `unanswered`, as after a configuration erasure, when the app launches,
  then it asks the collection question with neither answer selected, and
  the extension reports collection off until the user answers.

## Architecture scenarios

- **A1.** Given the packaged documents, when their digests are compared with
  those the agreement binds, then they match (LEGAL-01).
- **A2.** Given the commit under test, when DEP-01 runs, then the screens
  compose the consent transitions of task 032 and define no second consent
  state.
- **A3.** Given each agreement screen, when its accessibility tree is read,
  then every document and the acceptance control are labeled and reachable.

## Seeded deviations

On disposable branches:

- Show the acceptance control ticked: B1 fails.
- Bind acceptance to a version without its digests: B3 fails.
- Erase collected rows on withdrawal: B5 fails.
- Keep the onboarding's off on screen without committing it: B8 fails.
- Package a summary whose sites bullet says every site starts off: B9 fails.
- Package a summary that names iCloud or says a setting syncs: B10 fails.
- Preselect either answer of the collection question: B11 fails.
- Show an answer given on another device instead of asking: B12 fails.
- Ask only in the first onboarding: B13 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B13, A1 to A3 and the deviations above. Task 062 audits the completed legal
behavior later; these scenarios assert authorization and consent identity,
not styling. The retention controls arrive with task 055, and 055-bdd checks
that they stay reachable without a new acceptance.
