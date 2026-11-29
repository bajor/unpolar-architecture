---
id: "045a-bdd"
trail: F
repository: et/unpolar/unpolar
depends_on: ["045a"]
verifies: "045a"
status: Planned
---
# 045a-bdd. Gherkin scenarios for 045a: Bundle the X plugin

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [045a](045a-bundle-x-plugin.md) bundles the X plugin only from
the pinned sites tag and one protected `sites` entry, starts X on for every
profile, reading nothing until Safari allows x.com, and reports broken
extraction as `Degraded`, under the [follow-up protocol](../bdd-follow-ups.md).
Journeys run in Safari on task 020a's isolated fixture route.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 045a](045a-bundle-x-plugin.md) and the sources its Read first lists

## Behavior scenarios

Every scenario carries `@task-045a`; B1 to B3 and B5 also carry
`@REQ-SITE-CHOICE`.

- **B1.** Given a fresh profile, and a profile saved before this change, when
  the popup and the app's site settings open, then both list X with its
  switch on.
- **B2.** Given X off, when a synthetic X fixture page loads and the user
  scrolls, then the extension reads no post text and adds no control to the
  page.
- **B3.** Given X on and a fixture page whose post markup the plugin cannot
  read, when the page loads, then the popup shows X as `Degraded`.
- **B4.** Given X on and a supported fixture page, when the page loads, then
  the popup shows X as `On`, not `Degraded`.
- **B5.** Given a fresh profile with the agreement accepted, while Safari
  does not allow unpolar on the fixture X host, when a fixture page loads,
  then the popup shows X as `NeedsSafariAccess` with its switch on, and no
  post text is read.

## Architecture scenarios

- **A1.** Given the regenerated manifest, when SITE-01 runs, then it holds no
  `<all_urls>` and no host outside the site catalog.
- **A2.** Given a `sites` entry naming a plugin that the pinned package
  lacks, when `make check-fast` runs, then SITE-01 fails naming the entry.
- **A3.** Given the commit under test, when GEN-01 regenerates the site catalog
  and the manifest's content-script entries, then they equal the committed
  files, and X's entries come from the pinned `plugin.json` alone.
- **A4.** Given the change's diff, when the protected-path policy check runs
  on it, then the sites pin and the `sites` field are reported protected, so
  the build waits for a maintainer (POL-01).

## Seeded deviations

On disposable branches:

- Store off for X in profiles saved before the change: B1 fails.
- Report `On` while the plugin finds no post: B3 fails.
- Turn X off when Safari does not allow its host: B5 fails.
- Add a host to the manifest by hand: A1 fails.
- Drop SITE-01's check that the pinned package contains each `sites`
  entry's plugin: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A4 and the deviations above.
