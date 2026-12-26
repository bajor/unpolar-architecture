---
type: Issue
id: "SITE-R3-01"
trail: J
release: R3
repository: github.com/bajor/unpolar
depends_on: ["081"]
status: Deferred
---
# SITE-R3-01. Sites UI: "Copy AI instructions to create your own site" button and URL freshness check (`URL-01`)

**[user requirement, 2026-12-26 UTC; Deferred to R3]** On the containing app's
**Sites / Import Site** screen ([081](../../r1-delivery/tasks/081-site-import-and-list.md)),
give users a one-tap **"Copy AI instructions to create your own site"** button
that copies a self-contained prompt to the clipboard so an AI coding assistant
can generate a valid declarative `format: 1` site document referencing
unpolar's repositories, and verify with automated tests and a live URL check
(`URL-01`) that every repository URL inside the copied instructions stays
current.

## Read first

- [Task 080](../../r1-delivery/tasks/080-site-document-contract.md) and
  [Task 081](../../r1-delivery/tasks/081-site-import-and-list.md)
- [The site document](../../06-plugin-architecture.md#the-site-document) and
  [Importing a site](../../06-plugin-architecture.md#importing-a-site)
- [Product intent](../../02-product-business-architecture.md#20-product-intent-and-user-control),
  `REQ-IMPORTED-SITES`, `REQ-NO-COLLECTION`, `REQ-SENSITIVE-BY-DEFAULT`
- [SITE-02, SEC-01 and URL-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Sites UI button (iOS/iPadOS and macOS):**
   - Add an accessible **"Copy AI instructions to create your own site"**
     button (localized `en` and `pl` in `Localizable.xcstrings`) beside the
     format-guide link and paste box on the Import Site screen (`081`), with
     brief confirmation feedback (*"Copied"* / *"Skopiowano"*).
   - Pressing the button copies the bundled prompt to the system clipboard
     (`UIPasteboard` / `NSPasteboard`) purely locally: zero network requests
     (`SEC-01`), zero user filters or browsing data (`REQ-NO-COLLECTION`,
     `REQ-SENSITIVE-BY-DEFAULT`), and no document index, downloader, or
     auto-updater (`REQ-IMPORTED-SITES`).
2. **Bundled site-authoring AI prompt and single URL catalog:**
   - Store all external URLs referenced by in-app AI instruction prompts in
     one machine-readable manifest
     `platform/apple/shared/ai-instructions/urls.json` (created here or shared
     with [BYOM-07](BYOM-07-models-ui-copy-ai-instructions-and-url-check.md)
     if `BYOM-07` lands first), so UI copy and verification share one source of
     truth.
   - Author the static EN and PL site-authoring prompt templates reading their
     links from that catalog. The prompt instructs an AI assistant to:
     - Read the canonical `github.com/bajor/unpolar-sites` format guide,
       site-document schema, example fixture, and validator rules, plus
       `github.com/bajor/unpolar-architecture`
       (`docs/06-plugin-architecture.md#the-site-document` and
       `docs/specs/site-document.example.json`).
     - Inspect the target website's DOM and emit a single valid `format: 1`
       JSON document (`name`, `matches`, `items[].container`, `items[].text`)
       obeying every field limit and selector-grammar rule (max 8,192 UTF-8
       bytes, 1–4 literal-host `https://` match patterns, 1–8 item rules, 1–4
       text selectors per rule, no `*`/pseudo-classes/combinators outside
       ` ` and ` > `, no executable code, and no filter questions, answers or
       thresholds).
     - Guide the user to paste the JSON into unpolar's Import Site box, inspect
       the preview (name, patterns, selectors, digest), confirm, and press
       Allow in the Safari popup.
3. **URL freshness check and tests (`URL-01`):**
   - Implement `tools/repo check-ai-instruction-urls` (creating it here or
     extending it if `BYOM-07` lands first) with two modes:
     - **Offline mode (`make check-fast`, Stages `C`, `P`, `B`):** parses every
       URL from rendered EN and PL prompts, fails on any URL absent from
       `urls.json`, any non-`https://` or legacy `entire.com` URL, or any
       pinned local path/anchor mismatch against `docs/architecture/` and the
       pinned `unpolar-sites` package; also runs deterministic fake-HTTP
       fixture tests verifying that `404`, unexpected redirects, missing
       Markdown `#anchor` fragments, and transport errors each fail the
       checker.
     - **Live mode (`tools/repo check-ai-instruction-urls --live`, Stages `N`
       nightly and `R` release):** fetches every URL in `urls.json` over HTTPS
       with bounded timeouts/retries, verifies `HTTP 200`, and for GitHub
       Markdown `#anchor` URLs verifies that the target heading anchor exists
       in the fetched document.

## Verification and acceptance

- Inline behavioral tests (`@task-SITE-R3-01`, `@REQ-IMPORTED-SITES`,
  `@REQ-NO-COLLECTION`):
  - **B1.** Pressing the button on the Import Site screen in `en` and `pl`
    copies the localized prompt to the clipboard, shows copied confirmation,
    contains every cataloged site-authoring URL, and includes zero user-filter
    or browsing data.
  - **B2.** Network observation (`SEC-01`) records zero network requests when
    rendering the screen or pressing the copy button.
  - **B3.** `URL-01` offline tests pass on the shipped manifest and fail on
    seeded regressions: an uncataloged URL in prompt text, a legacy
    `entire.com` URL, a broken pinned anchor, a fake-HTTP `404`, and a
    fake-HTTP missing `#anchor`.
  - **B4.** `tools/repo check-ai-instruction-urls --live` passes against the
    live GitHub repositories before release closure and is wired into nightly
    and release workflows.

## Stop conditions

Do not fetch prompts or site documents over the network from the app, do not
add a site-document index or recommendation list, and do not hardcode URLs
outside `platform/apple/shared/ai-instructions/urls.json`.
