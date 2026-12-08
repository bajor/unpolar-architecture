---
id: "045"
trail: F
repository: et/unpolar/unpolar-sites
depends_on: ["036a-bdd"]
status: Planned
---
# 045. Implement X and Instagram text extraction and identity

**[design choice]** Read the approved post representation, not the surrounding page.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Site scope](../../06-plugin-architecture.md#site-plugins)
- [Extraction contract](../../06-plugin-architecture.md#siteplugin-contract)
- [Minimized fields](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)

## Deliver

1. Implement `plugins/x` and `plugins/instagram` extraction/identity through
   `SitePlugin`, each with its own `plugin.json` and fixture-confirmed
   approved match/read declarations
   ([ADR-0038](../../adr/0038-site-plugins-repository.md)).
2. Bound body-text extraction before constructing a large string. Exclude author,
   handle, avatar, timestamp, engagement and unrelated thread/post fields.
3. Distinguish missing/ambiguous representation from supported empty text. Bind
   snapshots to stable source/session and content revisions without prohibited hashes.
4. Supply presentation anchors for the host to dim and reveal the item. The
   public R1 contract exposes no collection controls (ADR-0058). Task 045a
   bundles both plugins; do not advertise an incomplete plugin as working.

## Verification and evidence

Run each case separately for X post text and Instagram post captions.

Use a small synthetic corpus of actual supported structural cases, long text,
edits and recycled nodes. Assert extracted fields/identity and unsupported outcomes.
Check a fixture representation of one item cannot collect a neighboring item.

## Stop conditions

If actual source markup is unsupported or ambiguous, report degraded extraction;
do not widen to whole-page text or add author-based heuristics.

## Acceptance

Both plugins return only the bounded approved item text with correct identity,
and DOM changes cannot silently substitute another item in pending work.
