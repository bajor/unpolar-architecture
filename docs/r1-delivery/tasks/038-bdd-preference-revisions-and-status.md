---
id: "038-bdd"
trail: E
repository: et/unpolar/unpolar
depends_on: []
verifies: "038"
status: Merged
merged_into: "038"
---
# 038-bdd. Gherkin scenarios for 038: Preference revisions and status

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `038` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `038`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [038](038-preference-revisions-and-status.md) keeps one
revisioned state in which every site is on until the user turns it off and
an explicit off survives catalog changes, refuses stale writes and computes
the same status for both interfaces, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 038](038-preference-revisions-and-status.md) and the sources its Read
  first lists
- [Choosing sites](../../06-plugin-architecture.md#choosing-sites)

## Behavior scenarios

Every scenario carries `@task-038`; B1 to B7 also carry `@REQ-SITE-CHOICE`
and B8 `@REQ-COLLECTION-CHOICE`. Commands go
through the feature's public API against the protected store, with a
fixture catalog.

- **B1.** Given fresh preferences, current consent, granted access and a
  catalog of two fixture sites, when status is read, then filtering is on
  and both sites are `On`, with no site choice stored.
- **B2.** Given preferences at a revision, when a command carries an older
  expected revision, then it is rejected with an explicit conflict and the
  stored state is unchanged.
- **B3.** Given a stored choice for a site ID this version does not know,
  when the catalog loads, then the ID is kept and stays inactive.
- **B4.** Given each combination of consent, global switch, site switch,
  Safari access (granted, denied, unknown) and plugin health, when status is
  computed, then it follows the order of section 6.
- **B5.** Given no model installed, current consent, granted access and a
  site switched on, when status is computed, then it is `On`.
- **B6.** Given the app and extension processes committing conflicting
  commands with their clocks an hour apart, when both commit, then one
  succeeds and the other gets a conflict, whatever the clocks say.
- **B7.** Given one fixture site stored off, when the catalog gains a new
  site, drops the stored-off site and later lists it again, then the new
  site is on, the returning site is still off, and no catalog change wrote a
  revision.
- **B8.** Given fresh preferences, when status is read, then the collection
  choice is `unanswered` and no site reports collection; when
  `SetCollection(on)` commits, then every `On` site reports collection, and
  after `SetCollection(off)` none does, with every site switch unchanged.

## Architecture scenarios

- **A1.** Given SITE-01's property tests, when they run, then they pass, and
  a fixture catalog site that starts off fails them, as does a stored off
  that a catalog change drops.
- **A2.** Given the browser workspace, when it is scanned for preference
  storage, then none exists, and the extension reads state only through the
  native route.
- **A3.** Given the stored preferences, when their location is inspected,
  then they are in the protected App Group store of task 031.

## Seeded deviations

On disposable branches:

- Start a site without a stored choice off: B1 fails.
- Let the later wall-clock write win: B6 fails.
- Require a model before a site can be `On`: B5 fails.
- Drop a stored off when its site leaves the catalog: B7 fails.
- Start the collection choice `on`: B8 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B8, A1 to A3 and the deviations above. A stored off that moves to a
superseding bundled plugin needs a saved imported document, which task 080a
first delivers, so 080a-bdd's B6 verifies it.
