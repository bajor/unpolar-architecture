---
id: "045"
trail: F
repository: et/unpolar/unpolar
depends_on: ["044"]
status: Planned
---
# 045. Implement X text extraction and identity

**[design choice]** Read the approved post representation, not the surrounding page.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Site scope](../../06-plugin-architecture.md#site-plugins)
- [Extraction contract](../../06-plugin-architecture.md#siteplugin-contract)
- [Minimized fields](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)

## Deliver

1. Implement `features/content-filtering/sites/x` extraction/identity through the
   existing adapter contract, with fixture-confirmed approved match/read declarations.
2. Bound body-text extraction before constructing a large string. Exclude author,
   handle, avatar, timestamp, engagement and unrelated thread/post fields.
3. Distinguish missing/ambiguous representation from supported empty text. Bind
   snapshots to stable source/session and content revisions without prohibited hashes.
4. Update live catalog/plugin health and regenerate outputs as required; do not
   leave the incomplete skeleton advertised as a working extractor.

## Verification and evidence

Use a small synthetic corpus of actual supported structural cases, long text,
edits and recycled nodes. Assert extracted fields/identity and unsupported outcomes.
Check a fixture representation of one item cannot collect a neighboring item.

## Stop conditions

If actual source markup is unsupported or ambiguous, report degraded extraction;
do not widen to whole-page text or add author-based heuristics.

## Acceptance

X extraction returns only the bounded approved item text with correct identity,
and DOM changes cannot silently substitute another item in pending work.
