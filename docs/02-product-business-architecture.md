# 2. Product and Business Architecture

## 2.1 The two operating modes

The entire codebase is open source: Apple apps, Safari extensions, plugins, ML
inference, training, synchronization, shared contracts, and the future managed
training backend. There are two operating modes. The application must remain
fully usable without our commercial infrastructure.

### Mode A — Community / Self-Hosted (V1, the only built mode)

The user installs the app and extension, collects their own feedback, syncs with
their **own** Apple account, and trains or fine-tunes models on **hardware they
control**. They transfer trained artifacts to their own devices and run **fully
local** inference. They manage categories and policies and can revert settings and
model versions.

Training runs on a private machine or self-hosted server (Linux, CUDA, or any
appropriate ML stack). It is **not** required to run on an iPhone, iPad, or Mac.
We impose **no** Apple-specific training technology on the server. Model
publication and installation may be **manual**. V1 requires **no** account with
us, **no** commercial backend, and **no** subscription.

### Mode B — Managed Premium (future placeholder only)

Later, a user may **opt in** to buy managed training: they explicitly send
selected training data to our cloud, we train or fine-tune a personalized model on
our infrastructure, and they download and install it, continuing to run inference
**locally**. They can revert to earlier models, stop sharing, and request
deletion of uploaded data.

Premium changes **where training occurs, not where inference occurs**. The premium
code is also open source: users remain free to self-host instead of paying. The
subscription pays for **managed compute, infrastructure, and convenience**, not
for access to proprietary training code.

## 2.2 The boundary that lets both modes share one app

The single most important business-architecture decision is that **the domain
model, the training input format, the model artifact format, and the on-device
inference interface do not depend on which provider produced the model.** There is
one logical training workflow with pluggable **execution providers**:

- **Self-hosted training provider** (V1).
- **Managed cloud training provider** (future).

Two small, stable contracts carry this, and no more (we do **not** build a generic
provider framework in V1):

- `TrainingExportSink` — where the app sends the aggregated training dataset. V1
  implementations: a user-defined HTTPS endpoint, iCloud Drive, or a file. Future:
  our managed ingest endpoint (opt-in).
- `ModelArtifactSource` — where the app imports a finished model artifact. V1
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

```mermaid
flowchart LR
  ST[App state\niCloud-aggregated] --> EX[[TrainingExportSink]]
  EX --> V1S{{V1: user endpoint /\niCloud Drive / file}}
  EX -.-> PRS(((Future: managed ingest\nopt-in)))
  V1S --> TR[Training\nself-hosted V1]
  PRS -.-> TRC[Training\nmanaged future]
  TR --> MS[[ModelArtifactSource]]
  TRC -.-> MS
  MS --> INF[On-device inference\nunchanged in both modes]
```

Because inference consumes the **same** artifact format regardless of origin,
there is **one** inference implementation. Premium is "just another provider pair"
behind these two contracts. (See ADR-0007 and docs/12.)

## 2.3 What is V1, an interface, or future-only

| Element | Status |
|---|---|
| On-device inference, policy, plugins, sync | **V1 component** |
| Self-hosted training (teacher labeling + `basal-finetune`) | **V1 component** |
| `TrainingExportSink`, `ModelArtifactSource`, model/dataset metadata schema | **V1 interface** (must exist in V1 to preserve future compatibility) |
| Managed ingest endpoint, managed training pipeline, billing, auth backend | **Future only** (placeholder; not implemented in V1) |
| Automatic retrain triggers, data-window rollover orchestration | **Future only** (Premium) |

No premium-specific service, billing, auth backend, cloud pipeline, or commercial
infrastructure is implemented in V1. Opening an account or subscribing must never
auto-upload browsing data; Premium data flow begins **only** after explicit,
separate opt-in. (See docs/13 privacy boundary and ADR-0008.)

## 2.4 Premium orchestration (future context only)

When Premium exists, it adds an orchestration policy on top of the same contracts:

- **Automatic trigger**: export + retrain when there is enough new data and
  retraining is worthwhile (a measured improvement threshold).
- **Manual trigger**: up to N times per month.
- **Data-window rollover**: each fine-tune pins a **dataset revision**; after
  training, a fresh collection window opens for the next round (see docs/11).

This orchestration is **not** built in V1. V1 is entirely manual (the user presses
Export, trains, and imports). It is described here only to show that the dataset
revision model already accommodates it with no restructuring.
