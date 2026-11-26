---
id: "052"
trail: G
repository: et/unpolar/unpolar-sites
depends_on: ["051"]
status: Planned
---
# 052. Add YouTube comment collection

**[design choice]** Extend one site plugin with the second approved text representation.

## Read first

- [Agent protocol](../agent-protocol.md)
- [SitePlugin contract](../../06-plugin-architecture.md#siteplugin-contract)
- [Minimized extraction](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)
- [YouTube title integration](051-youtube-titles.md)

## Deliver

1. Add bounded comment extraction/identity to the same YouTube plugin, including
   lazy-loaded, nested and recycled comment structures actually supported by fixtures.
2. Rely on the host's controls, pool and bridge, and declare the comment read
   scope in `plugin.json` with the protected change; task 053 moves the
   product's pin and regenerates its catalog.
3. Keep title/comment identity distinct so one representation's mutation cannot
   attach pending work to another. Do not extract authors, dates or reaction counts.

## Verification and evidence

Use a minimal synthetic fixture corpus for insertion, edited/reused nodes, long
text and ambiguous content. Assert the selected comment's exact bounded body and
identity, plus the absence of prohibited fields. Run affected plugin/contract gates.

## Stop conditions

Do not widen extraction to a thread/container or silently omit unsupported text
while reporting a complete representation. No new annotation or video analysis is added.

## Acceptance

Both approved YouTube text representations are correctly identified and collected
through one existing local pipeline without author/engagement data.
