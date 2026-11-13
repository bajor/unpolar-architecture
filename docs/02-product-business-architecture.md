---
type: Requirements
---
# 2. Product and Business Architecture

**[design choice]** These are product requirements, not claims of implemented
capability. The existing product-intent clarification is preserved below.

## 2.0 Product intent and user control

**[design choice, user requirement] We create our own censor, for ourselves;
the application's authors do not impose theirs.** Each person decides what they
consider polarizing or unwanted and what to limit in their own browsing. Their
choices affect their own view, not other people's access to the same content.
Reducing polarization is a personal goal, not a universal editorial rule.

The user can change or disable filtering and reveal dimmed content. Supplied
categories and thresholds are starting points, not mandatory judgments. The
fixed rhetoric schema provides compatibility; it does not define what everybody
must find objectionable. Personal preference predictions are not objective
rhetoric annotations or factual verification.

### Two independent model choices

1. **Starting model:** stock basal without additional unpolar fine-tuning, a
   basal variant trained on openly licensed datasets with a public datasheet and
   model card, or a model the user fine-tuned or obtained themselves and
   imported. Stock basal is already pretrained; no choice is neutral or free of
   prior assumptions. All are first-class choices, not fallback modes.
2. **Personal training:** keep that starting model unchanged, or opt into further
   fine-tuning against the user's own criteria and collected examples. Self-hosted
   training is available in V1; Premium is a future managed provider. Neither
   personal training nor a subscription is required to use a starting model.

### Criteria and the single feedback action

The Apple app asks the user to define and confirm their filtering criteria before
personal labeling/training. Criteria describe what to reduce, relevant exceptions,
and optionally examples; supplied templates are editable suggestions. Save each
confirmed criteria revision. Changing it requires relabeling affected examples
and a newly evaluated personal model, not mixing incompatible labels.

The only content-feedback button is **minus (−), meaning "less of this"**.
There is no plus button. The user can undo a mark. **The user is never required
to label examples, choose a taxonomy class, or correct machine labels.** A minus
selects unwanted content for collection; it is not a trusted training label for
any specific criterion. Unmarked content is not an implicit positive example.

The system labels collected data against the confirmed criteria, excludes absent
or unreliable labels, and fine-tunes only on eligible examples. The authoritative
pipeline and quality gates are in [section 8.8](08-ml-architecture.md#88-personal-labeling-and-training).
The same pipeline applies to self-hosted and future Premium training.

### Sites the user filters

**[user requirement, 2026-11-13]** unpolar filters a website only through a
site plugin written for it: X and YouTube first, other sites later, one plugin
each. The user chooses which sites are filtered and turns each one on or off
separately, in the Safari extension's popup or in the app; one more switch
turns all filtering off. Turning a site off is as easy as turning it on and
applies to open pages at once. Design: [section 6](06-plugin-architecture.md#choosing-sites).

Acceptance criteria for the extension and the app:

- The popup shows the current tab's site first with its switch, then every
  supported site with its switch, its status and what unpolar reads there; the
  app's Settings shows the same list.
- On a site that is off, or while filtering is off, unpolar reads, classifies,
  dims and captures nothing; turning a site off reveals that site's dimmed
  content on open pages immediately.
- **[design choice]** Every site starts off until the user turns it on,
  including a site added by an update.
- Site plugins are bundled in the signed extension; none is downloaded.

### Apple app acceptance criteria

- Show starting-model provenance, active criteria revision and personal adaptation.
- Allow either starting model without personal training or a Premium account.
- Import a model the user trained or obtained (file, AirDrop, iCloud Drive or
  URL), validate it and activate it; no account, payment or approval from us.
- Show the Mac model and the iPhone and iPad model separately, each with its
  provenance and performance record, and let the user choose and roll back each
  one (REQ-USER-MODELS, REQ-PREMIUM-BEST).
- Allow editing criteria, disabling personal adaptation, returning to the selected
  starting model, and switching models without applying an incompatible adapter.
- Show one mandatory agreement before first use and do nothing until it is
  accepted; confirm each export or upload (section 31.5).
- Require explicit consent before external training uploads; iCloud sync alone
  never authorizes them. A personal model is never imposed on another user.
- Expose one minus control and undo; no manual annotation step in the user flow.
- Show every collected row and how many rows were collected over time; let the
  user remove rows and see exactly what an export will send before it is sent
  (REQ-DATA-VISIBILITY).
- Explain skipped/insufficient training data without asking the user to label it.

### Stable requirement references

**[design choice, 2026-11-11]** The basal starting models cannot run on iPhone
or iPad. The product owner chose one training: each starting model and each
personal adaptation is trained once, on the Mac model, and the iPhone and iPad
model is derived from it ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model),
[ADR-0025](adr/0025-one-training-derived-ios-model.md)). REQ-MODEL-CHOICE's
"stock basal" therefore means stock pico on Mac and its derived model on iOS.

This table is the only definition of requirement IDs. Tests carry these IDs as
tags and the TRACE-01 gate ([section 20](20-enforcement.md)) fails when an ID
has no tagged test or a test uses an unknown ID. They do not claim implemented
behavior. Release order is in [section 25.4](25-roadmap.md#254-releases-after-bootstrap).

| ID | Required behavior |
|---|---|
| REQ-AGENCY | The user controls and can disable their own filter; authors do not impose a universal censor. |
| REQ-MODEL-CHOICE | Stock and approved dataset-tuned starting models are complete choices without personal training. |
| REQ-PERSONAL-OPTIN | Personal adaptation is optional, criteria-bound and reversible. |
| REQ-MINUS-UNDO | Minus/undo only; minus is a collection preference, never a supplied rhetoric label. |
| REQ-REVEAL-PRECEDENCE | Content stays revealable; stale results cannot override later reveal/disable decisions. |
| REQ-SITE-CHOICE | The user chooses which supported sites unpolar filters: each site plugin is turned on or off separately, in the extension popup or the app, and starts off, including a plugin added by an update. On a site that is off, or while filtering is off, unpolar reads, classifies, dims and captures nothing, and turning a site off reveals its dimmed content on open pages immediately. Site plugins are bundled in the signed extension, never downloaded ([section 6](06-plugin-architecture.md#choosing-sites)). |
| REQ-SYSTEM-LABELING | The system labels against confirmed criteria; unreliable/insufficient data cannot train; no mandatory user annotation. |
| REQ-LOCAL-INFERENCE | Runtime inference stays on the user's supported device and fails open when unavailable. |
| REQ-TRANSFER-CONSENT | iCloud sync is not consent to external training; each external destination requires explicit authorization. |
| REQ-PII-REDACTION | Captured content is redacted on the device before it is stored: links, e-mail addresses, phone numbers and postal addresses found by Apple's data detector are replaced by placeholders, unredacted text exists only in memory, and a capture that cannot be redacted is stored without text. The project's own training corpora pass the same redaction before any run ([section 31](31-privacy-consent-and-legal-notices.md)). |
| REQ-NO-COLLECTION | The developer receives no user data: no account, analytics, telemetry, crash content or captured text, until a user explicitly opts into Premium. |
| REQ-SENSITIVE-BY-DEFAULT | Everything a user marks, writes as criteria or trains is handled as data that can reveal their political opinions: it stays on their devices, is excluded from backups, is never summarized for anyone else, and leaves only by a transfer the user confirms each time ([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)). |
| REQ-DATA-VISIBILITY | Every user, with or without Premium, can see each collected row as stored, remove any row before export, and see how many rows were collected and how that number changed over time. An export sends exactly the rows the user last saw in its preview. Collection works the same for every user. |
| REQ-INFORMED-CONSENT | Before first use the user accepts one mandatory agreement (Terms of Use, Privacy Policy and a plain-language summary) that describes everything the system does, including that what they mark can reveal their political views; until then the app and extension do nothing. There is no other agreement; data leaves the user's devices only by a transfer confirmed each time (REQ-TRANSFER-CONSENT). The app shows the license notices and states that model results can be wrong ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)). |
| REQ-FREE | unpolar is free to download and use, permanently. Filtering, inference, model choice, model import, self-hosted fine-tuning and derivation never require payment or an account; Premium managed fine-tuning is the only paid offer. |
| REQ-MODEL-ATOMIC | Switching or rolling back a model activates a compatible model, tokenizer, calibration and runtime tuple atomically; a failed activation keeps the previous tuple. |
| REQ-ONE-TRAINING | Each starting model and personal adaptation that unpolar's pipeline produces is trained once, on the Mac model. Every iPhone and iPad model that pipeline produces is derived from a trained Mac model, records its parent and is never trained on labels itself. |
| REQ-COMMERCIAL-USE | Every model, dataset and corpus that the app ships, or that the project's training or derivation runs read, is usable commercially as published, with nobody's approval, and is approved in the license register ([section 14](14-licensing-strategy.md#commercial-use-register)). Anything that would need a legal opinion, a third party's statement or a conditional statutory exception is excluded. |
| REQ-EFFICIENCY | unpolar does not noticeably drain the battery or slow browsing: inference latency, memory, energy and Safari responsiveness stay within measured per-device budgets ([section 29](29-device-performance.md)). |
| REQ-DEVICE-FLOOR | The App Store offers unpolar only on Apple silicon Macs and on iPhones and iPads at Apple's gaming performance tier (iPhone 15 Pro class and later, M1 and later iPads), with deployment target 26.0. The restriction is made only through store settings: the app never checks the device or shows a not-supported message after install. Caps and budgets are measured on the floor devices (iPhone Air, iPad Air M3, MacBook Air M4). |
| REQ-OPEN-SOURCE | All unpolar code is open source under Apache-2.0 except Premium (the managed training service and the in-app Premium package), which is closed. The app built from the public repository is complete without it. |
| REQ-PREMIUM-BEST | Premium offers a new model for a platform only when it measures better than the model that platform runs, on the same evaluation. The Mac and the iPhone and iPad models are decided separately, so an update may change one platform, the other or both. Premium records the performance of every model it produces or compares, and keeps those models and records for 30 days so the user can roll back to any of them. |
| REQ-USER-MODELS | Users can fine-tune models themselves with the open-source tools on hardware they control and import their own models into the app. The user chooses the Mac model and the iPhone and iPad model independently; a user's iPhone and iPad model need not be derived from their Mac model. The app accepts any model that passes the same hard checks as the project's models: the decision contract, the profile caps, the manifest and signature checks and the toolkit's model gates ([section 30](30-inference-placement.md), [section 8.11](08-ml-architecture.md#811-public-fine-tuning-and-distillation-toolkit)). |

## 2.1 The two operating modes

**[user requirement, 2026-11-11]** unpolar is free, permanently (REQ-FREE).
Everything except Premium is open source under Apache-2.0: Apple apps, Safari
extensions, plugins, ML inference, training and derivation tools,
synchronization and shared contracts (REQ-OPEN-SOURCE,
[ADR-0027](adr/0027-free-app-closed-premium-service.md)). All Premium code,
the service and its in-app part, is closed so it cannot be copied and resold,
and Premium is built only after releases R1 to R3 are complete. There are two operating modes. The
application must remain fully usable without our commercial infrastructure, and
a user who never pays loses nothing except managed training.

### Mode A: Community / Self-Hosted (intended V1)

The user installs the app and extension, collects their own feedback, syncs with
their **own** Apple account, and optionally trains or fine-tunes models on
**hardware they control**, following section 2.0. They transfer trained artifacts
to their own devices and run **fully local** inference. They manage filter
criteria and thresholds and can revert settings and model versions.

Training runs on a private machine or self-hosted server (Linux, CUDA, or any
appropriate ML stack). It is **not** required to run on an iPhone, iPad, or Mac.
We impose **no** Apple-specific training technology on the server. Model
publication and installation may be **manual**. V1 requires **no** account with
us, **no** commercial backend, and **no** subscription. Users may publish or
share their models wherever they choose, for example on Hugging Face, and
import any model that meets the contract in section 30 (REQ-USER-MODELS).

### Mode B: Managed Premium (after R1 to R3, closed source)

Later, a user may **opt in** to buy managed training: they explicitly send
selected training data to our cloud, we train or fine-tune a personalized model on
our infrastructure, and they download and install it, continuing to run inference
**locally**. They can revert to earlier models, stop sharing, and request
deletion of uploaded data.

**[design choice]** Premium fine-tunes the user's Mac model on their consented
data, then runs a full derivation from that fine-tuned model, so the user can
also receive their own personalized iPhone and iPad model, not only added heads
([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model)). Each
new model is offered only if it measures better than the model the user's device
runs on that platform (REQ-PREMIUM-BEST, 8.10 rule 8): an update may change
only the Mac model, only the iPhone and iPad model, or both. Every input to the Premium pipeline is
approved for commercial use in the license register (REQ-COMMERCIAL-USE).

Premium changes **where training occurs, not where inference occurs**. The
training and derivation pipeline it runs is the same open-source pipeline users
can run themselves; the closed part is the managed service around it (ingest,
orchestration, compute, delivery, billing). Users remain free to self-host
instead of paying. The subscription pays for **managed compute,
infrastructure, and convenience**.

## 2.2 The boundary that lets both modes share one app

The single most important business-architecture decision is that **the domain
model, the training input format, the model artifact format, and the on-device
inference interface do not depend on which provider produced the model.** There is
one logical training workflow with pluggable **execution providers**:

- **Self-hosted training provider** (V1).
- **Managed cloud training provider** (future).

Two small, stable contracts carry this, and no more (we do **not** build a generic
provider framework in V1):

- `TrainingExportSink`: where the app sends the aggregated training dataset. V1
  implementations: a user-defined HTTPS endpoint, iCloud Drive, or a file. Future:
  our managed ingest endpoint (opt-in).
- `ModelArtifactSource`: where the app imports a finished model artifact. V1
  implementations: file import / AirDrop / iCloud Drive, a user-defined HTTPS URL,
  or an optional private Hugging Face repo. Future: our managed artifact endpoint.

```text
Legend: [ ] stable contract   { } V1 provider   (( )) future provider

                      +-----------------------------+
   app state  ------> | [TrainingExportSink]        |
   (iCloud-aggregated)| {user HTTPS endpoint}       |
                      | {iCloud Drive} {file}       |
                      | ((managed ingest, opt-in))  |
                      +-------------+---------------+
                                    |
                     training (self-hosted V1 / managed future)
                                    v
                      +-----------------------------+
   on-device    <---- | [ModelArtifactSource]       |
   inference          | {file / AirDrop / iCloud}   |
   (unchanged)        | {user HTTPS URL}            |
                      | {private Hugging Face}      |
                      | ((managed artifact, opt-in))|
                      +-----------------------------+
```

Because inference consumes the **same** artifact format regardless of origin,
there is **one** inference implementation. Premium is "just another provider pair"
behind these two contracts. (See [section 7](07-module-catalog-contracts.md).)

## 2.3 What is V1, an interface, or future-only

V1 means "no premium services" (REQ-FREE); it is delivered in releases R1 to R3
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)).

| Element | Status |
|---|---|
| On-device inference, policy, site plugins with per-site choice, sync | **V1 component** |
| Self-hosted training (labeler + `basal-finetune` on the Mac model) and derivation of the iOS model | **V1 component** |
| `TrainingExportSink`, `ModelArtifactSource`, model/dataset metadata schema | **V1 interface** (must exist in V1 to preserve future compatibility) |
| Managed ingest endpoint, managed training pipeline, billing, auth backend | **Future only** (placeholder; not implemented in V1) |
| Automatic retrain triggers, data-window rollover orchestration | **Future only** (Premium) |

No premium-specific service, billing, auth backend, cloud pipeline, or commercial
infrastructure is implemented in V1. Opening an account or subscribing must never
auto-upload browsing data; Premium data flow begins **only** after explicit,
separate opt-in. (See [section 9](09-data-architecture.md#persistence-and-egress-policy).)

## 2.4 Premium orchestration (future context only)

When Premium exists, it adds an orchestration policy on top of the same contracts:

- **Automatic trigger**: export + retrain when there is enough new data and
  retraining is worthwhile (a measured improvement threshold).
- **Manual trigger**: up to N times per month.
- **Data-window rollover**: each fine-tune pins a **dataset revision**; after
  training, a fresh collection window opens for the next round (see docs/11).
- **Only better models**: each platform's candidate is offered only if it beats
  the model the device runs; models and records are kept 30 days for rollback
  (REQ-PREMIUM-BEST).

This orchestration is **not** built in V1. V1 is entirely manual (the user presses
Export, trains, and imports). It is described here only to show that the dataset
revision model already accommodates it with no restructuring.
