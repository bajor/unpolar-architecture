---
id: "075"
trail: I
repository: et/unpolar/unpolar
depends_on: ["074-bdd"]
status: Planned
---
# 075. Dim and reveal under the user's control

**[design choice]** Dimming is a suggestion the user can always undo, and an undecided item stays visible.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [Shared design](../../30-inference-placement.md#302-shared-design)
- [Plugin activation](../../06-plugin-architecture.md#activation-on-a-page)
- [Privacy notices](../../31-privacy-consent-and-legal-notices.md)

## Deliver

1. Send generation-bound presentation commands from the policy to the content
   script, scheduled by the
   [active-tab scheduler](../../30-inference-placement.md#active-tab-scheduling):
   only the foreground active tab submits, through its bounded queue, and a
   reply of an earlier activation token is discarded. Number each sighting
   of an item, prefetch items before visible ones and again on entering the
   viewport, ask only the window of the newest sightings, send
   `Window(token, H)` when the newest number H moves, send each item with its number and wall-clock
   deadline and each message with the highest number, re-queue `deferred`
   items, and never present a decision that arrives after its deadline ([section 29.9.1](../../29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache), [ADR-0057](../../adr/0057-five-seconds-per-post.md)).
2. Dim a covered item with the name of its page's domain's filter, and on the
   Mac of the question, that covers it ([ADR-0045](../../adr/0045-one-filter-per-domain.md)), and make every covered item revealable
   (REQ-REVEAL-PRECEDENCE).
3. Add the AI notice to onboarding and Settings, and say that filtering is
   unavailable, and why, on a platform whose model has not qualified.

## Verification and evidence

Journeys on X: an item covered by a named filter, revealed, and still revealed after a reload within the session; an undecided or unavailable item is never dimmed. PERF-06 counts the native messages per fixture.

## Stop conditions

Never hide an item without a way to reveal it, and never dim while a decision is missing, stale or unavailable.

## Acceptance

Covered items are dimmed with their reason and can be revealed, and nothing is hidden without a decision.
