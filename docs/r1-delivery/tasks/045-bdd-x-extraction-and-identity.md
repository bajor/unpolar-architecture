---
id: "045-bdd"
trail: F
repository: et/unpolar/unpolar
depends_on: []
verifies: "045"
status: Merged
merged_into: "045"
---
# 045-bdd. Gherkin scenarios for 045: X and Instagram extraction and identity

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `045` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `045`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-12-08 UTC]** Show with Gherkin scenarios that the
merged task [045](045-x-extraction-and-identity.md) returns only the bounded
text of the right X or Instagram post with a stable identity, and reports what it
cannot read instead of guessing, under the
[follow-up protocol](../bdd-follow-ups.md). The scenarios run on the runner
task 036a-bdd qualified in this repository and drive each plugin through the
`SitePlugin` contract over synthetic DOM fixtures, without a browser
([section 20.9](../../20-enforcement.md#209-the-sites-repository)).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 045](045-x-extraction-and-identity.md) and the sources its Read first
  lists

## Behavior scenarios

Run every scenario separately for X post text and Instagram post captions.
Every scenario carries `@task-045`; B2 also carries `@REQ-PII-REDACTION`, and
A3 `@REQ-MINUS-UNDO`.

- **B1.** Given a synthetic fixture of each supported post structure, when
  the plugin extracts each post, then it returns that post's body text and
  identity and nothing from a neighboring post.
- **B2.** Given a post with its author, handle, avatar, timestamp, engagement
  counts and a quoted post, when it is extracted, then none of them appears
  in the result.
- **B3.** Given a post longer than `item_text_byte_cap`, when it is
  extracted, then the returned text holds at most the cap.
- **B4.** Given a post whose representation is missing, and one whose
  representation is ambiguous, when each is extracted, then the plugin
  reports an unsupported outcome, distinct from a supported post whose text
  is empty.
- **B5.** Given a post whose text is edited, and a node the feed recycles for
  a neighboring post, when both are extracted again, then the edit gives a
  new content revision of the same identity, and the recycled node gives the
  neighbor's identity, never the first post's.
- **B6.** Given a supported post, when its presentation anchors are
  requested, then the plugin returns anchors for the host to dim and reveal
  the item and adds no element or collection control to the fixture page.

## Architecture scenarios

- **A1.** Given the commit under test, when the repository's gates run, then
  each plugin imports only the `SitePlugin` contract and no messaging,
  storage or presentation API.
- **A2.** Given each plugin's `plugin.json`, when the `plugin.json` check runs,
  then its match patterns are literal `https` patterns with no wildcard host
  and no `<all_urls>`, and its declared reads name only the site table's
  text fields (SITE-01).
- **A3.** Given two posts with identical text at different places in the
  feed, when both are extracted, then their identities differ, because
  identity comes from the source and session, never from a hash of the text.

## Seeded deviations

On disposable branches:

- Include the author's handle in the extracted text: B2 fails.
- Fall back to the whole container's text for an ambiguous post: B4 fails.
- Derive the identity from a hash of the text: A3 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above.
