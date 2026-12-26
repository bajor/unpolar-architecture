---
type: Issue
id: "D-03"
trail: D
release: R4
repository: github.com/bajor/unpolar
depends_on: ["BYOM-07", "D-02"]
status: Deferred
---
# D-03. Models UI (R4): extend AI instructions prompt with open model training framework URLs (`URL-01`)

**[user requirement, 2026-12-26 UTC; Deferred to R4]** Once R4 ships the full
public Apache-2.0 training framework (`github.com/bajor/unpolar-post-training`,
loops `L0`–`L2`, and public model publication in [D-01](D-01-publish-bundled-models.md)
and [D-02](D-02-link-public-models.md)), upgrade the Models / Custom Model
Import screen's **"Copy AI instructions to train your own model"** prompt
([BYOM-07](BYOM-07-models-ui-copy-ai-instructions-and-url-check.md)) so it
guides an AI assistant through training, deriving, measuring, qualifying, and
packaging a user's own model with `github.com/bajor/unpolar-post-training`,
while keeping every referenced URL checked by `URL-01`.

## Read first

- [Task BYOM-07](BYOM-07-models-ui-copy-ai-instructions-and-url-check.md)
- [Task D-01](D-01-publish-bundled-models.md) and
  [Task D-02](D-02-link-public-models.md)
- [Open model tuning on public datasets](../../08-ml-architecture.md#88-open-model-tuning-on-public-datasets)
  and [open-source training framework](../../08-ml-architecture.md#811-open-source-training-framework)
- [Commercial-use register](../../14-licensing-strategy.md#commercial-use-register)
- [URL-01, OPEN-01, MODEL-09 and SEC-01 in the gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Extend the Models UI AI-instructions prompt (EN and PL):**
   - Update the localized button copy if needed (e.g., *"Copy AI instructions
     to train your own model"* / *"Skopiuj instrukcje AI do wytrenowania
     własnego modelu"*) and extend the bundled EN/PL prompt templates introduced
     in `BYOM-07` with concrete R4 training instructions:
     - Canonical `github.com/bajor/unpolar-post-training` URLs for the training
       guide, `local-training` commands (`scrub`, `train`, `derive`, `measure`,
       `package`, `check`), protected constants and
       `basal-finetune` / `basal-export-gguf` / `basal-calibrate` workflow,
       plus local vs RunPod execution notes.
     - Canonical `github.com/bajor/unpolar-architecture` URLs for open model
       tuning (`docs/08-ml-architecture.md#88-open-model-tuning-on-public-datasets`),
       the commercial-use dataset/model register
       (`docs/14-licensing-strategy.md#commercial-use-register`), and BYOM
       admission (`docs/36-custom-model-verification-and-import.md`,
       `docs/adr/0082-dense-models-only-no-moe.md`).
     - Public Hugging Face starting-model / reference-release links published
       by `D-01`/`D-02` and `github.com/bajor/unpolar-inference`
       `decisions qualify` CLI docs.
     - Explicit reminders of the product boundaries: training runs strictly
       outside the app (`REL-01`), unpolar collects no user data
       (`REQ-NO-COLLECTION`), only dense models are admitted (`ADR-0082`), and
       the resulting release bundle is imported offline as a file
       (`REQ-USER-MODELS`, `REQ-MODEL-CHOICE`).
2. **Update single URL manifest and `URL-01` checks:**
   - Add all new `unpolar-post-training`, `unpolar-architecture`, and public
     Hugging Face URLs to `platform/apple/shared/ai-instructions/urls.json`
     (removing any R3 placeholder note that full open training is not yet
     shipped).
   - Verify `tools/repo check-ai-instruction-urls` passes both offline
     (`make check-fast`) and `--live` (Nightly `N` and Release `R`), including
     `HTTP 200` and `#anchor` checks for every new `unpolar-post-training` and
     Hugging Face link.

## Verification and acceptance

- Inline behavioral tests (`@task-D-03`, `@REQ-USER-MODELS`,
  `@REQ-OPEN-TRAINING`, `@REQ-NO-COLLECTION`):
  - **B1.** Pressing the button on the Models / Import screen in `en` and `pl`
    copies the updated R4 training prompt referencing `unpolar-post-training`,
    `unpolar-inference`, `unpolar-architecture`, and public Hugging Face model
    links, with zero network requests (`SEC-01`) and zero user data.
  - **B2.** `URL-01` offline tests and fake-HTTP negative fixtures verify
    every added R4 URL entry and reject stale/404/broken-anchor URLs.
  - **B3.** `tools/repo check-ai-instruction-urls --live` passes against the
    live GitHub and Hugging Face URLs in nightly and release checks.

## Stop conditions

Do not bundle training code or dependencies inside the Apple app (`REL-01`),
do not add any in-app downloader or URL model import (`REQ-MODEL-CHOICE`), and
do not hardcode URLs outside
`platform/apple/shared/ai-instructions/urls.json`.
