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
   reply of an earlier activation token is discarded. Send the bounded
   `Window` snapshot. Send visible sightings first; then, one post at a
   time, one per message, and only when no visible work waits or runs, the three posts
   below the viewport, and the next posts below, up to the window, only
   when that work is idle too. Send each sighting's ID and
   wall-clock deadline, apply a decision for a post below the viewport as
   soon as it arrives, so the post scrolls in dimmed or not, and allow a
   late result to dim only its current visible sighting
   ([section 29.9.1](../../29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache)).

## Verification and evidence

Journeys on X: an item covered by a named filter, revealed, and still revealed after a reload within the session; an undecided or unavailable item is never dimmed. PERF-06 counts the native messages per fixture.

## Stop conditions

Never hide an item without a way to reveal it, and never dim while a decision is missing, stale or unavailable.

## Acceptance

Covered items are dimmed with their reason and can be revealed, and nothing is hidden without a decision.
