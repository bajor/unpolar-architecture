---
id: "040"
trail: E
repository: et/unpolar/unpolar
depends_on: ["039-bdd"]
status: Planned
---
# 040. Implement app-side site settings

**[design choice]** The native app uses the same catalog and transitions as the popup.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Site controls](../../06-plugin-architecture.md#choosing-sites)
- [State freshness](003-authoritative-state-freshness.md)
- [Feature composition](../../04-component-architecture.md#dependency-direction)

## Deliver

1. Compose the existing filter-settings feature into native Settings on all app
   platforms, using the generated site catalog and authoritative stored revisions.
2. Present the same declared read scopes and R1 collection states as the popup.
   Surface expected-revision conflicts and unsupported/denied Safari access clearly.
3. Persist through the existing adapter; do not create an app-private preference
   copy or promise immediate app-to-page push unsupported by task 023.
4. Add the collection switch (REQ-COLLECTION-CHOICE, [ADR-0051](../../adr/0051-collection-is-the-users-choice.md)). Turning it
   off asks for a confirmation that keeps the collected rows and offers to
   remove them all in the same step.

## Verification and evidence

Exercise app and popup adapters against a shared fixture catalog/store, including
relaunch and a conflicting save; verify the committed state agrees. The live app
still has no site until task 045. Page refresh/native rejection belong to tasks
042/043, and task 049 verifies actual X switching.

## Stop conditions

Do not require the app to remain running while browsing or introduce a helper
daemon. An unclear cross-process update behavior returns to the qualified contract.

## Acceptance

Both app and popup manipulate the same native settings without duplicated policy,
misleading activation claims or a continuously running companion. The
collection switch never erases a row unless the user chooses removal.
