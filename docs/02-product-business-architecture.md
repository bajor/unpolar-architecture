---
type: Requirements
---
# 2. Product and Business Architecture

**[design choice]** These are product requirements, not claims of implemented
capability. Section 2.0 is the product owner's text.

## 2.0 Product intent and user control

**[design choice, user requirement] We create our own censor, for ourselves;
the application's authors do not impose theirs.** Each person decides what they
consider polarizing or unwanted and what to limit in their own browsing. Their
choices affect their own view, not other people's access to the same content.
Reducing polarization is a personal goal, not a universal editorial rule.

The user can change or disable filtering and reveal covered content. The stock
model's six built-in categories are a starting point, not a mandatory
judgment, and no model has thresholds or other settings to tune. A model's
answers are predictions, not objective annotations or factual verification.

### Two independent model choices

1. **Starting model:** stock basal without additional unpolar fine-tuning, a
   basal variant trained on openly licensed datasets with a public datasheet and
   model card, or a model the user fine-tuned or obtained themselves and
   imported. Stock basal is already pretrained; no choice is neutral or free of
   prior assumptions. All are first-class choices, not fallback modes.
2. **Personal training:** keep that starting model unchanged, or train a
   personal model from the data the user collected (below). Self-hosted
   training is available in V1; Premium is a future managed provider. Neither
   personal training nor a subscription is required to use a starting model.

### Collected data, categories and the single feedback action

**[user requirement, 2026-11-14]** Nobody labels data, writes criteria or sets
thresholds, and no model is evaluated for quality or compared with another
model. The user judges a model by using it
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)).

The only content-feedback button is **minus (−), meaning "less of this"**.
There is no plus button. The user can undo a mark. **[user requirement,
2026-11-14]** A minus collects the marked item and one OK sample: a random
item the user scrolled past on the same site without marking it. Both are
redacted on the device (section 31.2), and undo removes both. No other
unmarked content is collected. **[user requirement, 2026-11-14]** Every row
is stored cut to one window, the most the model reads, so equal items have
equal text. An item taken as an OK sample may later be marked by the user, so
every export hashes the rows and removes each OK sample whose hash matches a
marked row; nothing is hashed at capture.

**[user requirement, 2026-11-18]** Automatic retention is disabled by default:
collected data stays until the user removes it. The Collected data screen shows
every row and lets the user remove one row or everything. The user can instead
enable automatic removal and choose how many days to keep collected data, or turn
it off again. Expiry and its limits are defined in
[section 9](09-data-architecture.md#retention-policy).
A Premium user can separately ask Premium, from the app, to remove uploaded data.

A personal model comes from the open-source training framework, which the
user runs on their own hardware or Premium runs for them:

1. It clusters the collected rows and drops clusters with too few rows.
   There is no limit on the number of categories.
2. A local open-weights LLM names each remaining cluster. Each name is a
   category.
3. It trains the Mac model on complete pairs: each marked row is a yes
   example for its category, and its OK sample is a no example for every
   category, so yes and no examples are equal in number. Then it derives the
   iPhone and iPad model from the Mac model.
4. The user receives the models and the categories they were trained on.
   There is nothing else to configure.

On a page, the active model answers yes or no for each of its categories.
When any answer is yes, unpolar covers the item (dims or blurs it), and the
user can reveal it. The app says that the framework exists, where it is
published and how to use it: export the collected data, run the framework,
import the release. Pipeline: [section 8.8](08-ml-architecture.md#88-personal-training-from-llm-named-clusters).

### Sites the user filters

**[user requirement, 2026-11-13]** unpolar filters a website only through a
site plugin written for it: X and YouTube first, other sites later, one plugin
each. The user chooses which sites are filtered and turns each one on or off
separately, in the Safari extension's popup or in the app; one more switch
turns all filtering off. Turning a site off is as easy as turning it on and
applies to open pages at once from the popup, and from the app as soon as
Safari returns to the foreground **[amended 2026-11-14, accepted by the
owner: the app cannot push to the extension]**. Design: [section 6](06-plugin-architecture.md#choosing-sites).

Acceptance criteria for the extension and the app:

- The popup shows the current tab's site first with its switch, then every
  supported site with its switch, its status and what unpolar reads there; the
  app's Settings shows the same list.
- On a site that is off, or while filtering is off, unpolar reads, classifies,
  dims and captures nothing; turning a site off reveals that site's dimmed
  content on open pages at once from the popup, and from the app before the
  page next dims or captures anything after Safari returns to the foreground.
- **[design choice]** Every site starts off until the user turns it on,
  including a site added by an update.
- Site plugins are bundled in the signed extension; none is downloaded.

### Apple app acceptance criteria

- Show each active model's provenance and the categories it detects.
- Allow either starting model without personal training or a Premium account.
- Import a model the user trained or obtained (file, AirDrop, iCloud Drive or
  URL), validate it and activate it; no account, payment or approval from us.
- Show the Mac model and the iPhone and iPad model separately, each with its
  provenance and categories, and let the user choose and roll back each one
  (REQ-USER-MODELS).
- Explain the open-source training framework and link to its guide.
- Allow disabling personal adaptation, returning to the selected starting
  model, and switching models without applying an incompatible adapter.
- Show one mandatory agreement before first use and block reading, filtering,
  capture and transfers until accepted; keep existing-data erasure controls
  available without new collection consent. Confirm each export or upload (31.5).
- Require explicit consent before external training uploads; iCloud sync alone
  never authorizes them. A personal model is never imposed on another user.
- Expose one minus control and undo; no manual annotation step in the user flow.
- Show every collected row and how many rows were collected over time; let the
  user remove one row or everything, and see exactly what an export will send
  before it is sent (REQ-DATA-VISIBILITY). With iCloud sync off, warn before
  an export that it holds only data collected on this device.

### Stable requirement references

**[design choice, 2026-11-11]** The basal starting models cannot run on iPhone
or iPad. The product owner chose one training: each starting model and each
personal adaptation is trained once, on the Mac model, and the iPhone and iPad
model is derived from it ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model),
[ADR-0025](adr/0025-one-training-derived-ios-model.md)). REQ-MODEL-CHOICE's
"stock basal" therefore means stock pico on Mac and its derived model on iOS.
Because the Mac model ships without a prompt, stock pico on Mac runs with a
project-made adapter and category head that bake in its six questions
([section 30.10.4](30-inference-placement.md#30104-the-model-carries-its-questions));
the owner confirms this reading ([section 18](18-risks-and-unknowns.md)).

This table is the only definition of requirement IDs. Tests carry these IDs as
tags and the TRACE-01 gate ([section 20](20-enforcement.md)) fails when an ID
has no tagged test or a test uses an unknown ID. They do not claim implemented
behavior. Release order is in [section 25.4](25-roadmap.md#254-releases-after-bootstrap).

| ID | Required behavior |
|---|---|
| REQ-AGENCY | The user controls and can disable their own filter; authors do not impose a universal censor. |
| REQ-MODEL-CHOICE | Stock and approved dataset-tuned starting models are complete choices without personal training. |
| REQ-PERSONAL-OPTIN | Personal adaptation is optional, bound to the categories it was trained on, and reversible. |
| REQ-MINUS-UNDO | Minus/undo only; minus is a collection preference, never a supplied rhetoric label. Each minus also collects one OK sample, a random item the user scrolled past on the same site without marking it; undo removes both. An export never contains an OK sample whose text hash matches a marked row's; hashes are computed only during the export. |
| REQ-REVEAL-PRECEDENCE | Content stays revealable; stale results cannot override later reveal/disable decisions. |
| REQ-SITE-CHOICE | The user chooses which supported sites unpolar filters: each site plugin is turned on or off separately, in the extension popup or the app, and starts off, including a plugin added by an update. On a site that is off, or while filtering is off, unpolar reads, classifies, dims and captures nothing, and turning a site off reveals its dimmed content on open pages: at once when done in the extension popup, and, when done in the app, before the page next dims or captures anything after Safari returns to the foreground. Site plugins are bundled in the signed extension, never downloaded ([section 6](06-plugin-architecture.md#choosing-sites)). |
| REQ-SYSTEM-LABELING | The system, not a person, produces categories: the training framework clusters the collected rows, drops clusters with too few rows and has a local open-weights LLM name each remaining cluster; the number of categories is not limited. Training uses complete pairs only: each marked row is a yes example for its category and its OK sample a no example for every category, so yes and no examples are equal in number. Nobody annotates examples, writes criteria or sets thresholds, and no model is evaluated for quality or compared with another. A model answers yes or no per category, and any yes covers the item. |
| REQ-LOCAL-INFERENCE | Runtime inference stays on the user's supported device and fails open when unavailable. |
| REQ-ENCRYPTED-TRANSIT | App-controlled training exports, provider traffic and model delivery are encrypted in transit without plaintext fallback; file handoffs disclose the boundary of app control ([section 32](32-secure-training-model-delivery.md)). |
| REQ-TRANSFER-CONSENT | iCloud sync is not consent to external training; each external destination requires explicit authorization. |
| REQ-PII-REDACTION | Captured content is redacted on the device before it is stored: links, e-mail addresses, phone numbers and postal addresses found by Apple's data detector are replaced by placeholders, unredacted text exists only in memory, and a capture that cannot be redacted is stored without text. The project's own training corpora pass the same redaction before any run ([section 31](31-privacy-consent-and-legal-notices.md)). |
| REQ-NO-COLLECTION | The developer receives no user data: no account, analytics, telemetry, crash content or captured text, until a user explicitly opts into Premium. |
| REQ-SENSITIVE-BY-DEFAULT | Everything a user marks, the OK samples collected with the marks, and what is trained from them, including the categories of their personal models, is handled as data that can reveal their political opinions: it stays under the user's control, which means on their devices and, only after they turn on iCloud sync, in their own private iCloud database; it is excluded from backups, is never summarized for anyone else, and reaches anyone else, or any place outside that boundary, only by a transfer the user confirms each time ([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)). |
| REQ-DATA-VISIBILITY | Every user, with or without Premium, can see each collected row as stored, remove any row before export, and see how many rows were collected and how that number changed over time. An export sends exactly the rows the user last saw in its preview, without a whole-snapshot row or byte cap; large snapshots use bounded batches without forced deletion or dropped rows. Automatic retention is off by default. The user may enable removal after a chosen positive number of days, change that duration or disable it; manual removal remains available. Collection works the same for every user. |
| REQ-INFORMED-CONSENT | Before first use the user accepts one mandatory agreement (Terms of Use, Privacy Policy and a plain-language summary) that describes everything the system does, including that what they mark can reveal their political views. Missing, outdated or withdrawn acceptance blocks reading, filtering, capture and transfers, not existing-data erasure or retention controls. There is no other agreement; data leaves the user's devices only by a transfer confirmed each time (REQ-TRANSFER-CONSENT). The app shows the license notices and states that model results can be wrong ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)). |
| REQ-FREE | unpolar is free to download and use, permanently. Filtering, inference, model choice, model import, self-hosted fine-tuning and derivation never require payment or an account; Premium managed fine-tuning is the only paid offer. |
| REQ-MODEL-ATOMIC | Switching or rolling back a model activates a compatible model, tokenizer, category list and runtime tuple atomically; a failed activation keeps the previous tuple. |
| REQ-ONE-TRAINING | Each starting model and personal adaptation that unpolar's pipeline produces is trained once, on the Mac model. Every iPhone and iPad model that pipeline produces is derived from a trained Mac model, records its parent and is never trained on labels itself. |
| REQ-COMMERCIAL-USE | Every model, dataset and corpus that the app ships, or that the project's training or derivation runs read, is usable commercially as published, with nobody's approval, and is approved in the license register ([section 14](14-licensing-strategy.md#commercial-use-register)). Anything that would need a legal opinion, a third party's statement or a conditional statutory exception is excluded. |
| REQ-EFFICIENCY | unpolar does not noticeably drain the battery or slow browsing: inference latency, memory, energy and Safari responsiveness stay within measured per-device budgets ([section 29](29-device-performance.md)). |
| REQ-REQUEST-BUDGET | The Mac model ships without a prompt: its rubric and questions are baked in by training. Every Mac model carries a request budget bound to its tokenizer and wrapper, and a category head with one row per category ([section 30.10](30-inference-placement.md#3010-request-budget-post-limit-request-size-and-parallelism)): the item text is cut to its first post-token-limit tokens, the complete request never exceeds the request token limit, and a batch never exceeds the context the model runs in. Training, inference, stored rows and every benchmark use the same cut. No budget number is set without a measurement. |
| REQ-DEVICE-FLOOR | The App Store offers unpolar only on Apple silicon Macs and on iPhones and iPads at Apple's gaming performance tier (iPhone 15 Pro class and later, M1 and later iPads), with deployment target 26.0. The restriction is made only through store settings: the app never checks the device or shows a not-supported message after install. Caps and budgets are measured on the floor devices (iPhone Air, iPad Air M3, MacBook Air M4). |
| REQ-OPEN-SOURCE | All unpolar code is open source under Apache-2.0 except Premium (the managed training service and the in-app Premium package), which is closed. The app built from the public repository is complete without it. |
| REQ-PREMIUM-SAME-TOOLS | Premium trains with the same open-source framework and the same device checks as self-hosted training, and delivers the resulting models with their categories; it neither evaluates nor compares models. It keeps the data a user uploaded, and the models it produced for that user, until the user asks from the app for their removal. |
| REQ-USER-MODELS | Users can fine-tune models themselves with the open-source tools on hardware they control and import their own models into the app. The user chooses the Mac model and the iPhone and iPad model independently; a user's iPhone and iPad model need not be derived from their Mac model. The app accepts any model that passes the same device checks as the project's and Premium's models: the decision contract, the profile caps and runtime envelope, numerical validity, and the manifest and signature checks. The app says that the framework exists and how to use it ([section 30](30-inference-placement.md), [section 8.11](08-ml-architecture.md#811-open-source-training-framework)). |

## 2.1 The two operating modes

**[user requirement, 2026-11-11]** unpolar is free, permanently (REQ-FREE).
Everything except Premium is open source under Apache-2.0: Apple apps, Safari
extensions, plugins, ML inference, training and derivation tools,
synchronization and shared contracts (REQ-OPEN-SOURCE,
[ADR-0027](adr/0027-free-app-closed-premium-service.md)). All Premium code,
the service and its in-app part, is closed so it cannot be copied and resold,
and Premium is built only after releases R1 to R3 are complete. There are two
operating modes. The application must remain fully usable without our
commercial infrastructure, and a user who never pays loses nothing except
managed training.

### Mode A: Community / Self-Hosted (intended V1)

The user installs the app and extension, collects their own feedback, syncs with
their **own** Apple account, and optionally trains or fine-tunes models on
**hardware they control**, following section 2.0. They transfer trained artifacts
to their own devices and run **fully local** inference. They choose sites and
models and can revert settings and model versions.

Clustering, naming and training run on a private machine or self-hosted
server: an Apple silicon Mac, or Linux with a GPU. Training never runs on an
iPhone or iPad and uses **no** Apple-specific training technology; the device
checks and packaging need a Mac, because they run Core ML and Apple's data
detector ([section 8.11](08-ml-architecture.md#811-open-source-training-framework)). Model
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
release is delivered with its categories, without evaluation or comparison,
and the user activates it explicitly on each device (REQ-PREMIUM-SAME-TOOLS,
8.10 rule 8). Every input to the Premium pipeline is approved for commercial
use in the license register (REQ-COMMERCIAL-USE).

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
The table below describes the complete V1 target, not the R1 feature set.
Requirement portions and their delivery gates follow that release matrix.

| Element | Status |
|---|---|
| On-device inference, policy, site plugins with per-site choice, sync | **V1 component** |
| Self-hosted training (the open-source framework: clustering, LLM naming, fine-tuning of the Mac model) and derivation of the iOS model | **V1 component** |
| `TrainingExportSink`, `ModelArtifactSource`, model/dataset metadata schema | **V1 interface** (must exist in V1 to preserve future compatibility) |
| Managed ingest endpoint, managed training pipeline, billing, auth backend | **Future only** (placeholder; not implemented in V1) |
| Automatic retrain triggers, data-window rollover orchestration | **Future only** (Premium) |

No premium-specific service, billing, auth backend, cloud pipeline, or commercial
infrastructure is implemented in V1. Opening an account or subscribing must never
auto-upload browsing data; Premium data flow begins **only** after explicit,
separate opt-in. (See [section 9](09-data-architecture.md#persistence-and-egress-policy).)

## 2.4 Premium orchestration (future context only)

When Premium exists, it adds an orchestration policy on top of the same contracts:

- **Automatic trigger**: export + retrain when enough new rows were collected
  since the last training.
- **Manual trigger**: up to N times per month.
- **Dataset revision**: each fine-tune pins the **dataset revision** it used
  ([section 11](11-versioning-architecture.md)); the next round trains on the
  provider's retained eligible uploads, excluding provider-confirmed deletions.
  Local retention does not recall completed uploads
  ([section 9](09-data-architecture.md#retention-policy)).
- **Same tools, no comparison**: each release is delivered with its
  categories; uploaded data and produced models are kept until the user asks
  for their removal (REQ-PREMIUM-SAME-TOOLS).

This orchestration is **not** built in V1. V1 is entirely manual (the user presses
Export, trains, and imports). It is described here only to show that the dataset
revision model already accommodates it with no restructuring.
