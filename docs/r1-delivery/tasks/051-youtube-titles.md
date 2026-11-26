---
id: "051"
trail: G
repository: et/unpolar/unpolar-sites
depends_on: ["045"]
status: Planned
---
# 051. Add YouTube video-title collection

**[design choice]** Add the second site's first supported representation through existing contracts.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Approved sites/read scope](../../06-plugin-architecture.md#site-plugins)
- [Plugin addition boundary](../../06-plugin-architecture.md#compatibility-and-resilience)
- [Catalog generator](037-site-catalog-generation.md)

## Deliver

1. Add the YouTube plugin, `plugins/youtube`, with its `plugin.json` and
   synthetic title fixtures, supplying DOM knowledge only; the host's
   observation, bridge and feedback controls are reused unchanged.
2. Declare in `plugin.json` only the read scope actually implemented at this
   step. Task 051a bundles it in the product, where every existing user's new
   site stays off.
3. Extract bounded video-title text with correct item/revision identity; do not
   read captions, audio, images, channel identity or engagement metadata.

## Verification and evidence

Test supported title structures, navigation/recycling and missing title behavior.
Exercise the same real collection command without cloning domain logic. Inspect
generated host scope and prove the newly introduced site is inactive by default.

## Stop conditions

Do not turn two plugins into a configurable scraping framework or declare comments
supported before task 052. Unsupported representations report degradation clearly.

## Acceptance

YouTube titles use the established bounded local collection path with truthful
declared read scope, existing-user opt-in and no unrelated content extraction.
