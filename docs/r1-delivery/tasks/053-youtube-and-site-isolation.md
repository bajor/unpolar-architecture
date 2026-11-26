---
id: "053"
trail: G
repository: et/unpolar/unpolar
depends_on: ["051a", "052"]
status: Planned
---
# 053. Verify YouTube and cross-site isolation

**[design choice]** Prove the second plugin does not weaken site/session boundaries.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Site choice](../../06-plugin-architecture.md#choosing-sites)
- [Capture journey](../../10-critical-data-flows.md#capture-synchronize-and-export)
- [Pending ownership](004-pending-sample-ownership.md)

## Deliver

1. Move the sites pin to the release that adds comments and regenerate the
   catalog and manifest in a protected change, then add the real YouTube
   title/comment mark, paired sample and undo journey with the containing app
   closed during browsing and no model installed.
2. Exercise independent X/YouTube switches, global disablement, multiple open tabs
   and app/popup updates through the qualified refresh mechanism.
3. Reproduce degraded extraction on one site while the other remains usable.
   Reuse actual shared mechanisms where demonstrated; do not duplicate the X suite.
4. Qualify task 020a's declared release-compatible fixture access for YouTube,
   preserving actual Release permissions/routing. Unsupported access blocks its
   release evidence rather than substituting a differently configured test build.

## Verification and evidence

Inspect store identity and paired sources after replay/restart. Prove samples and
pending owners never cross prohibited sites/sessions, disabled sites do no content
work, and one plugin's failure does not disable the other's healthy collection.

## Stop conditions

No global fallback extractor or shared raw-text cache may repair a broken plugin.
Record unsupported layouts instead of expanding declared read scope silently.

## Acceptance

YouTube has a complete durable journey and both sites preserve independent
activation, sampling and failure boundaries through the same collection architecture.
