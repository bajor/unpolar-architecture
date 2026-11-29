---
id: "051a"
trail: G
repository: et/unpolar/unpolar
depends_on: ["050", "051"]
status: Planned
---
# 051a. Bundle the YouTube plugin

**[design choice]** The second plugin arrives the way the first did: one protected pin move and one protected `sites` entry, with the new site on for every user.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0038](../../adr/0038-site-plugins-repository.md) and [site plugins](../../06-plugin-architecture.md#site-plugins)
- [Bundle the X plugin](045a-bundle-x-plugin.md)

## Deliver

1. Move the sites pin to the tag that contains `plugins/youtube` with titles
   and add `{id: youtube, release: R1}` to the `sites` entry, in one protected
   change.
2. Regenerate the catalog and manifest from the pinned `plugin.json` and prove
   the new site is on for an existing user's preferences, while an existing
   explicit off for X stays off.
3. Exercise the same real collection command on a fixture title without cloning
   any host logic.

## Verification and evidence

SITE-01 and GEN-01 on the regenerated files; an existing profile sees YouTube on and marked new, and X keeps its stored choice; the host's PAIR-01 and PERF-06 fixtures pass with both plugins bundled.

## Stop conditions

Do not declare comments supported before task 053 moves the pin to the release that adds them. Do not write plugin code here.

## Acceptance

YouTube titles are bundled from a pinned tag, on by default, and collected through the existing host path.
