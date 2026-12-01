---
id: "042"
trail: E
repository: et/unpolar/unpolar
depends_on: ["041-bdd"]
status: Planned
---
# 042. Implement inert page activation and state refresh

**[design choice]** Page work starts and stops under the qualified current authority.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Activation rules](../../06-plugin-architecture.md#activation-on-a-page)
- [Freshness decision](003-authoritative-state-freshness.md)
- [Physical qualification](023-safari-lifecycle-qualification.md)

## Deliver

1. Start content scripts inert: perform only the approved authorization handshake
   before any DOM reading, observers, sample pool or minus control exists.
2. Apply the qualified popup/app/resume/focus/navigation refresh mechanism. On
   denial or stale generations, stop observation, drop transient state and remove controls.
3. Keep background lifetime irrelevant to correctness. Implement only the bounded
   messages/events approved in SITE-01/PERF-06, not per-item status polling.
4. Read the collection choice from the authorization answer. While it is not
   `on`, create no minus control or sample pool, and with no active filter
   either, stay inert after the handshake; a refresh that turns collection
   off removes the controls and drops the pool
   ([section 6](../../06-plugin-architecture.md#activation-on-a-page) item 7).

## Verification and evidence

Use a fake bridge for deterministic activation/interleaving fixtures and Safari
journeys for the actual refresh path, including macOS side-by-side and new cached
tabs. Count observable reads/messages and assert zero content reads while unauthorized.

## Stop conditions

Do not use unqualified fallback events, timers or app push to hide a failed refresh
contract. Report any mismatch between observed Safari behavior and task 003.

## Acceptance

Unauthorized pages remain inert, and current authorization changes stop transient
page collection work without dependence on an always-running process. No
page keeps a minus control or sample pool while collection is not on.
