---
id: "041"
trail: E
repository: et/unpolar/unpolar
depends_on: ["040-bdd"]
status: Planned
---
# 041. Implement agreement and withdrawal UI

**[design choice]** Present one current agreement and the approved privacy controls.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Agreement flow](../../31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)
- [Document declarations](../../31-privacy-consent-and-legal-notices.md#316-documents-and-store-declarations)
- [Approved removal semantics](002-undo-and-removal-semantics.md)

## Deliver

1. Package versioned R1 documents/summary and render the full texts accessibly,
   with one initially unticked acceptance control bound to their exact digests.
2. Compose existing consent transitions for first use, changed documents and
   withdrawal. Follow task 002's deletion path without implicit data erasure.
3. Before the site list, ask whether to collect, with neither answer selected
   and both explained, and commit the answer through task 038's
   `SetCollection`; ask again at a launch that finds the choice `unanswered`,
   as after a configuration erasure, and show an answer already synced from
   another device instead of asking ([section 31.5](../../31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)
   item 6, [ADR-0051](../../adr/0051-collection-is-the-users-choice.md)).
   Show the generated all-on site onboarding, where the user turns off any site, and qualified Safari access guidance.
   Explain paired samples, sensitivity and backup limitations without anonymity claims.
4. Include the iCloud sync disclosure of section 31.5, because sync ships in R1
   ([ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)); its setting and history come in task 085.
   Exclude active model, export and training controls or notices suggesting
   those capabilities already work. Task 062 later audits the completed behavior.

## Verification and evidence

Run fresh-install, decline, accept, outdated-document and withdrawal journeys.
Assert observable collection authorization and durable consent identity, not checkbox
styling. Verify the user can reach documents and approved deletion controls.

## Stop conditions

Missing document identity, contradictory withdrawal rules or unavailable accessible
rendering blocks acceptance. Never auto-check, bundle extra agreements or fake consent.

## Acceptance

The app exposes the one required agreement and privacy flow, and nothing can
collect under missing, declined, outdated or withdrawn authorization, or before
the user chose to collect.
