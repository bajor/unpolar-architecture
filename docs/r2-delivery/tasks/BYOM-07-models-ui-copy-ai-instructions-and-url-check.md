---
type: Issue
id: "BYOM-07"
trail: BYOM
release: R3
repository: github.com/bajor/unpolar
depends_on: ["BYOM-04", "BYOM-06"]
status: Deferred
---
# BYOM-07. Models UI: "Copy AI instructions to create your own model" button and URL freshness check (`URL-01`)

**[user requirement, 2026-12-26 UTC; Deferred to R3]** On the containing app's
**Models / Custom Model Import** screen ([BYOM-04](BYOM-04-custom-model-import-ui-and-rollback.md),
[077](../../r1-delivery/tasks/077-model-import-and-rollback.md)), give users a
one-tap **"Copy AI instructions to create your own model"** button that copies
a self-contained prompt to the clipboard so an AI coding assistant can help
them prepare, convert, quantize, fine-tune externally, and qualify their own
dense model for unpolar using unpolar's repositories, and verify with automated
tests and a live URL check (`URL-01`) that every referenced URL stays current.

> **Placement note ([ADR-0081](../../adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)):**
> `unpolar` has no data-collection UI in any release (`REQ-NO-COLLECTION`).
> This control belongs on the **Models / Custom Model Import** screen
> (`BYOM-04` / `077`), where users manage and import custom models. Once R4
> ships the full open training framework (`github.com/bajor/unpolar-post-training`
> loops `L0`–`L2` and public releases `D-01`/`D-02`),
> [D-03](D-03-models-ui-r4-training-ai-instructions.md) extends this same
> prompt with the live R4 training-pipeline URLs and commands.

## Read first

- [Task BYOM-04](BYOM-04-custom-model-import-ui-and-rollback.md),
  [Task BYOM-06](BYOM-06-dense-only-admission.md) and
  [Task 077](../../r1-delivery/tasks/077-model-import-and-rollback.md)
- [Section 36: Custom model verification and import](../../36-custom-model-verification-and-import.md)
- [ADR-0081](../../adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)
  and [ADR-0082](../../adr/0082-dense-models-only-no-moe.md)
- [SITE-R3-01](SITE-R3-01-sites-ui-copy-ai-instructions-and-url-check.md)
  (shared `urls.json` manifest and `URL-01` checker)
- [MODEL-03, SEC-01 and URL-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Models / Import Model UI button (iOS/iPadOS and macOS):**
   - Add an accessible **"Copy AI instructions to create your own model"**
     button (localized `en` and `pl` in `Localizable.xcstrings`) on the
     Models / Custom Model Import screen (`BYOM-04`), with brief confirmation
     feedback (*"Copied"* / *"Skopiowano"*).
   - Pressing the button copies the bundled prompt to the system clipboard
     (`UIPasteboard` / `NSPasteboard`) purely locally: zero network requests
     (`SEC-01`), zero model downloads (`REQ-MODEL-CHOICE`), zero user filters
     or browsing data (`REQ-NO-COLLECTION`, `REQ-SENSITIVE-BY-DEFAULT`), and no
     payment or account requirement (`REQ-FREE`).
2. **Bundled R3 model-authoring AI prompt and URL catalog entries:**
   - Register every external URL referenced by the model prompt in
     `platform/apple/shared/ai-instructions/urls.json` (creating the manifest
     and `tools/repo check-ai-instruction-urls` here if
     [SITE-R3-01](SITE-R3-01-sites-ui-copy-ai-instructions-and-url-check.md)
     has not landed yet, or extending them if it has).
   - Author the static EN and PL R3 model-authoring prompt templates reading
     their links from `urls.json`. The prompt instructs an AI assistant to:
     - Read the canonical repository docs in `github.com/bajor/unpolar-inference`
       (`docs/r2-model-requirements.md`, `contract/`, and the
       `decisions qualify` CLI), `github.com/bajor/unpolar-architecture`
       (`docs/36-custom-model-verification-and-import.md` and
       `docs/adr/0082-dense-models-only-no-moe.md`), and
       `github.com/bajor/unpolar-post-training` (for BF16 vocab trim and
       single-step Q4 quantization tooling shipped from late R1 `071c`–`071f`,
       noting that full open model tuning recipes arrive in R4).
     - Follow every hard admission constraint before export: dense
       architectures only (no mixture-of-experts / MoE, `BYOM-06`), file caps
       (`<= 572 MiB` iOS / `<= 858 MiB` macOS), handler/service memory caps
       (`<= 124 MiB` iOS / `<= 730 MiB` macOS), read-only `mmap` with no
       `mlock` or `CPU_REPACK`, context and tokenizer rules (`n_ctx - 600`,
       `TOK-02`), declarative decision contract without free-text generation or
       executable code (App Review 2.5.2), and offline qualification via
       `decisions qualify`.
     - Guide the user to import the resulting model bundle offline via the
       system file picker, AirDrop, or the iCloud Drive file picker.
3. **URL freshness verification (`URL-01`):**
   - Ensure `tools/repo check-ai-instruction-urls` verifies every model-prompt
     URL in offline mode (`make check-fast`: manifest membership, canonical
     `https://` GitHub URLs, local pinned paths/anchors in
     `docs/architecture/` and pinned `unpolar-inference`, and fake-HTTP
     negative fixtures) and in `--live` mode (Nightly `N` and Release `R`:
     `HTTP 200` and GitHub Markdown `#anchor` presence).

## Verification and acceptance

- Inline behavioral tests (`@task-BYOM-07`, `@REQ-USER-MODELS`,
  `@REQ-NO-COLLECTION`, `@REQ-FREE`):
  - **B1.** Pressing the button on the Models / Import screen in `en` and `pl`
    copies the localized prompt to the clipboard, shows copied confirmation,
    contains every cataloged R3 model URL, and includes zero user-filter or
    browsing data.
  - **B2.** Network observation (`SEC-01`) records zero network requests when
    rendering the screen or pressing the copy button, and no URL import field
    is added (`077-bdd` B6).
  - **B3.** `URL-01` offline tests pass on the shipped manifest and fail on
    seeded regressions (uncataloged URL, legacy `entire.com` URL, broken
    pinned anchor, fake-HTTP `404`, fake-HTTP missing `#anchor`).
  - **B4.** `tools/repo check-ai-instruction-urls --live` passes against the
    live GitHub repositories in nightly and release runs.

## Stop conditions

Do not add any data-collection UI, training runtime code or training dependency
inside the app (`REL-01`), do not add a URL download/import field, and do not
hardcode URLs outside `platform/apple/shared/ai-instructions/urls.json`.
