# 3. System Context Diagram

This section shows the external actors and systems and how data crosses trust
boundaries. Future-only components are clearly labeled.

Legend: `[ ]` system we build, `< >` external system, `==>` online runtime flow,
`-->` manual / offline transfer, dashed / `(future)` = not built in V1.

```text
                               +-----------+
                               |   User    |
                               +-----+-----+
                                     | installs, browses, rates (+/-), tunes
                                     v
 +=========================== Apple device (capable only) ====================+
 |                                                                            |
 |   < Safari >                                                               |
 |   +------------------------+        +---------------------------------+    |
 |   | [Site plugin]          | =====> | [unpolar app]                   |    |
 |   |  YouTube / Reddit / X  |  text  |  extraction normalizer          |    |
 |   |  (content script +     | <===== |  policy engine                  |    |
 |   |   native messaging)    | dim cmd|  [On-device basal-2.0-mini]     |    |
 |   +------------------------+        |  feedback + revision store      |    |
 |                                     +----------------+----------------+    |
 +=================================================+==========================+
                                                   | state only (no binaries)
                                                   v
                                      < iCloud / CloudKit private DB >
                                                   ^   syncs the user's
                                                   |   other capable devices
                 (1) explicit Export of aggregated dataset
                                                   |
                                                   v
   +------------------- Infrastructure the USER controls --------------------+
   |   [unpolar-training]  (Linux / CUDA / Apple Silicon)                   |
   |     dedup  ->  [basal-2.0-max teacher] labels  ->  basal-finetune      |
   |     => versioned LoRA adapter + model card                            |
   +-----------------------------------+------------------------------------+
                                       |
          (2) manual import: file / AirDrop / iCloud Drive / private HF
                                       v
                       back into the app (validated, reversible)

   - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
   (future, opt-in only) < Managed Premium training service >
      same TrainingExportSink / ModelArtifactSource contracts, our compute
```

```mermaid
flowchart TB
  User((User))
  subgraph Device[Apple device - capable only]
    direction TB
    subgraph Safari
      Plugin[Site plugin\nYouTube / Reddit / X\ncontent script + native messaging]
      App[unpolar app\nextraction - policy - feedback - revisions\nOn-device basal-2.0-mini]
    end
    Plugin <-->|text / dim commands| App
  end
  User -->|browse, rate, tune| Device
  App -->|state only, no binaries| ICloud[(iCloud / CloudKit\nprivate database)]
  ICloud <-->|sync| Other[User's other capable devices]
  App -->|1. explicit Export\nof aggregated dataset| Train[unpolar-training\nuser-controlled server\ndedup + basal-2.0-max teacher\n+ basal-finetune]
  Train -->|2. manual import\nfile / AirDrop / iCloud / HF| App
  Premium[Managed Premium service\nFUTURE - opt-in only\nsame contracts]:::future -.-> App
  classDef future stroke-dasharray:5 5,stroke:#888,color:#888;
```

## Trust boundaries

| Boundary | What crosses it | Who controls the far side |
|---|---|---|
| Safari content script ↔ native app | extracted text, metadata, presentation commands | the app (same vendor, same device) |
| App ↔ iCloud/CloudKit | feedback events, categories, policies, config, revision + dataset/model **metadata** (never browsing streamed to us) | the **user's** Apple account |
| App ↔ user training server | the explicitly exported, aggregated dataset (comment text the user rated + metadata) | the **user** |
| Training server ↔ app | a validated model artifact (LoRA adapter) | the **user** |
| App ↔ Premium (future) | selected training data, **opt-in only**; downloaded artifact | **us** (only after explicit consent) |

Key properties enforced by these boundaries:

- **We receive nothing in V1.** No data reaches our servers. There is no server.
- **iCloud and Premium are different flows.** Syncing to the user's own iCloud is
  not sending data to us. Premium upload is a separate, explicit action. (docs/13)
- **Model binaries never traverse CloudKit.** They move by explicit import only.
- **Offline is first-class.** With a model and policy present, the whole runtime
  loop works with no network. [design choice]

## External dependencies summary

| Dependency | Used for | V1? | Notes |
|---|---|---|---|
| Apple Safari Web Extensions | plugin runtime | yes | packaging constraints in docs/06 [verified] |
| Apple Core ML / MLX / Metal | on-device inference host | yes | basal ships MLX + GGUF; host choice in docs/12 [verified basal ships MLX/GGUF] |
| Apple CloudKit | cross-device state sync | yes | private DB, not an object store (docs/13) [verified] |
| basal (Remigiusz Kinas) | the model family | yes | Apache-2.0; Hugging Face weights [verified in local repo] |
| Hugging Face | base weights + optional private artifact host | yes (optional for artifacts) | one provider among several |
| Open datasets | initial fine-tune | yes | licenses in docs/14 [verified via HF API] |
