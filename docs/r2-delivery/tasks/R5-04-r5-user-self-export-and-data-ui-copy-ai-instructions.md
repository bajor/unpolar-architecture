---
type: Issue
id: "R5-04"
trail: R5-COL
release: R5
repository: github.com/bajor/unpolar
depends_on: ["R5-03"]
status: Deferred
---
# R5-04. R5 Data Collection UI: user-only local self-export and "Copy AI instructions" button (`URL-01`)

**[user requirement, 2026-12-26 UTC; Deferred to R5; [ADR-0086](../../adr/0086-in-app-ai-authoring-prompts-and-url-freshness.md), [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)]**
Adds user-only local self-export (with exact preview, digest, and explicit
confirmation) and a local **"Copy AI instructions to fine-tune your own model
from exported data"** button directly in the R5 **Data Collection** screen
(`R5-03`), extending `platform/apple/shared/ai-instructions/urls.json` and gate
`URL-01`.

## Read first

- [Task R5-01](R5-01-r5-local-collection-attribution-and-generalization-design.md)
  and [Task R5-03](R5-03-r5-local-pair-store-data-ui-counter-and-readiness-indicator.md)
- [Task SITE-R3-01](SITE-R3-01-sites-ui-copy-ai-instructions-and-url-check.md),
  [Task BYOM-07](BYOM-07-models-ui-copy-ai-instructions-and-url-check.md),
  and [Task D-03](D-03-models-ui-r4-training-ai-instructions.md)
- [ADR-0086](../../adr/0086-in-app-ai-authoring-prompts-and-url-freshness.md)
  and [ADR-0087](../../adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md)
- [LCOL-01, URL-01, SEC-01 and REL-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **User-only local self-export (`r5-local-export.schema.json`):**
   - Project only effective complete pairs (excluding undone/deleted pairs and
     filtering out any control post whose export-time text hash matches a
     disliked post, computing hashes at export time only and never persisting
     them).
   - Present an exact preview before export (pair count, domains, filter
     snapshots included, byte size, and SHA-256 digest) plus a plain-language
     notice that exported files leave app protection and are strictly under the
     user's control.
   - Export only after explicit user confirmation via system file picker,
     AirDrop, or share sheet — zero developer endpoint, zero automatic network
     upload (`SEC-01`, `REQ-NO-COLLECTION`, `REQ-FREE`).
2. **Data Collection UI "Copy AI instructions" button (`en` and `pl`):**
   - Add an accessible **"Copy AI instructions to fine-tune your own model
     from exported data"** button (localized `en` and `pl` in
     `Localizable.xcstrings`) beside the export control in the R5 Data
     Collection screen, with brief *"Copied"* / *"Skopiowano"* confirmation.
   - Copy the bundled static prompt locally (`UIPasteboard`/`NSPasteboard`)
     with zero network calls (`SEC-01`) and **zero user post text or user
     filters embedded in the prompt** (`REQ-SENSITIVE-BY-DEFAULT`).
   - The prompt instructs an AI coding assistant how to take the user's locally
     exported file and run the external R5 pipeline in
     `github.com/bajor/unpolar-post-training`:
     1. AI pair-to-question attribution (`R5-05`, `ATTR-01`),
     2. dense-only fine-tuning & iOS derivation (`ADR-0082`, `REQ-ONE-TRAINING`),
     3. mandatory generalization & anti-forgetting guard (`R5-06`, `MEAS-04`),
     4. offline qualification via `decisions qualify` (`github.com/bajor/unpolar-inference`),
        and
     5. offline file import back into `unpolar` (`BYOM-04` / `077`).
3. **Extend `urls.json` and `URL-01`:**
   - Register every new R5 documentation and repository URL in
     `platform/apple/shared/ai-instructions/urls.json` obeying `ADR-0086`'s
     positive structural invariant (bare `repo_root` or `immutable_pin` matched
     against `architecture.lock.json`, `Package.resolved`, and the R5 release
     manifest for `unpolar-post-training`), verified offline in `make check-fast`
     and `--live` in Nightly (`N`) and Release (`R`).

## Verification and acceptance

- Inline behavioral tests (`@task-R5-04`, `@REQ-LOCAL-PAIR-COLLECTION`,
  `@REQ-NO-COLLECTION`, `@REQ-FREE`):
  - **B1.** Export preview matches the exact exported bytes and SHA-256 digest,
    validates against `r5-local-export.schema.json`, excludes undone/deleted
    pairs, and deduplicates overlapping control posts.
  - **B2.** Pressing the "Copy AI instructions" button in `en` and `pl` copies
    the localized prompt containing every cataloged R5 URL and zero user post
    or filter content.
  - **B3.** Network observation records zero requests across preview, export,
    and clipboard copy (`SEC-01`), and `REL-01` confirms zero training
    dependencies enter the app.
  - **B4.** `URL-01` offline tests, fake-HTTP negative fixtures, and `--live`
    checks pass for all R5 URLs.

## Stop conditions

Do not upload exported data anywhere, do not embed user posts or filters in
the copied AI prompt, do not bundle training dependencies inside the app
(`REL-01`), and do not hardcode URLs outside
`platform/apple/shared/ai-instructions/urls.json`.
