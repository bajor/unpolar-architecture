---
type: Architecture View
status: Proposed
---
# 8. Models: categories, training and device checks

**[user requirement, 2026-11-14]** No model is evaluated for quality or
compared with another model, and nobody labels data
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)). A model is
accepted when it passes the device checks (8.5), and the user judges it by
using it (8.2). Its answers are predictions, not objective annotations or
factual verdicts.

**[design choice]** R2 consumes prebuilt artifacts and owns their validation;
the production recipes below start in R3. The named candidates are not verified
R2 defaults ([release prerequisite](25-roadmap.md#254-releases-after-bootstrap)).

## 8.1 Models and evidence limits

**[design choice]** Macs run `basal-omni-pico` (`macos-decision`): the primary
model, and the only model that is trained or fine-tuned. iPhone and iPad run a
compact encoder derived from it (`ios-encoder`, 8.10), which is also the Mac's
screen and fallback. `basal-omni-1.1-max` runs only on user-controlled or
Premium hardware, where it names clusters (8.8) and writes the project's
synthetic text; it never ships. Every model and dataset the project uses comes
from the commercial-use register
([section 14](14-licensing-strategy.md#commercial-use-register)). A starting
model on iOS is the derived model of the same starting model on Mac. Profiles,
evidence and rejected options: [section 30](30-inference-placement.md).

**[verified, upstream documentation only]** The pinned basal fine-tuning guide
recommends fitted calibration after adaptation and describes target/model paths
it has not tested
([basal fine-tuning at the reviewed revision](https://github.com/rkinas/basal/blob/38b7a954bbc46750e76df0546b2aa056fa48086a/docs/FINETUNE.md));
the current release v2.8.0 (commit 6c1bba6) states end-to-end testing only with
basal-omni-pico on a Mac. **[design choice]** unpolar fits no calibration,
because fitting one needs labeled held-out data (8.3).

Each profile model's on-device export (Core ML for the encoder, llama.cpp GGUF
for pico) must be demonstrated on device; a Python, MLX or GGUF release alone
does not prove iOS support.

## 8.2 What replaces evaluation

**[user requirement, 2026-11-14]** There is no benchmark steward, no
annotator, no human-labeled holdout, no quality threshold, no quality metric
and no comparison between models. What remains is mechanical:

- **Device checks** (8.5) decide whether a model can run: size, memory,
  runtime envelope, numerical validity after conversion, lineage and
  signature.
- **The user decides** whether a model is useful: a covered item can always
  be revealed (REQ-REVEAL-PRECEDENCE), and each device can roll back or return
  to its starting model (section 10).
- **The app is honest about it:** it shows the categories a model detects
  (8.3) and says that results can be wrong (section 31.5).

What nobody measures, and the consequences, are recorded once in
[section 18](18-risks-and-unknowns.md).

## 8.3 Categories and the yes-or-no decision

1. **Stock categories.** Stock pico detects six built-in categories:
   us-vs-them framing, dehumanization, rage bait, fearmongering, spam and
   promotion. They are starting options, not the authors' mandatory filtering
   policy. False or misleading information is not a category.
2. **Personal categories.** A personal model detects only the categories the
   naming LLM gave its clusters (8.8): a short name and a one-sentence
   description each. The release lists them, and the app shows them.
3. **Decision rule [design choice].** For each category the model's head
   gives one probability ([ADR-0031](adr/0031-baked-classifier-no-prompt.md)),
   and the answer is yes when it is above one half. In the stock bake the
   head learns the prompted teacher's probability that the category is
   present: for a yes-or-no question (`noul`) the probability of yes, for an
   intensity question (`score`, 0 to 3) the total of the scores above 0. The
   rule is part of the decision contract (30.4), the same on every platform,
   and nobody tunes it.
4. **Presentation.** When any category's answer is yes, unpolar covers the
   item (dims or blurs it) and the user can reveal it (section 2.0). Model
   confidence does not establish factual accuracy.

## 8.4 Dataset provenance

1. For every dataset and corpus the project uses, record source URL, immutable
   revision or content digest, collection method, consent or privacy basis,
   license text, redistribution and training limits, language and known
   biases ([section 14](14-licensing-strategy.md)).
2. Keep private personal data out of public seeds and CI. Ordinary PRs use
   synthetic pipeline fixtures.

Public availability and a dataset-card license field are not sufficient rights
approval. Candidate seeds from the old draft are unapproved until their exact
revision and terms pass [section 14](14-licensing-strategy.md).

## 8.5 Device checks

Every model, whether the project, Premium or a user made it, passes the same
checks before a device runs it (REQ-USER-MODELS):

| Check | Gate |
|---|---|
| Artifact within its profile cap | MODEL-01, MODEL-02 |
| Right profile, decision contract, manifest and signature; app-owned validation, not a required producer report | MODEL-03 |
| Lineage of a derived model | MODEL-04 |
| Converted model numerically valid on fixture inputs | MODEL-05 |
| The tokenizer used in training, scoring and derivation is the one the model ships and runs with; Swift and Python give the same token IDs | TOK-01 |
| Shapes inside the runtime envelope | PERF-08 |
| Mac request budget present, recomputed from the tokenizer and wrapper, never exceeded by a request, and no prompt shipped | BUDGET-01, BUDGET-02, BUDGET-03 |
| Load increment, peak footprint and latency within the device budgets | PERF-01, the app's load guard and first-run latency check ([section 29](29-device-performance.md)) |

Gate definitions: [section 20](20-enforcement.md).
R2 `model-management` owns these checks; `tools/repo check-models` and
`check-artifact` call them without training code. R3 `local-training check`
reuses the same implementation and fixtures. A producer report never replaces
the app's validation, load guard or first-run latency check.

## 8.6 Local inference and model distribution

Inference rules have their homes elsewhere: batching, visible-first order and
cancellation in [section 30.2](30-inference-placement.md#302-shared-design),
the cut and the request check in
[section 30.10.3](30-inference-placement.md#30103-the-request-the-cut-and-the-stored-text),
cache identity in [section 9](09-data-architecture.md#cache-identity-and-lifetime)
and failure behavior in
[section 30.6](30-inference-placement.md#306-lifecycle-fallback-and-recovery).
Four rules belong here:

1. A cheap prefilter may skip expensive inference.
2. Nothing silently widens what is read beyond the approved capture scope.
3. Without an active personal adaptation, the selected starting model runs.
4. When the starting model is unavailable, inference is explicitly
   unavailable and nothing is dimmed.

Models are distributed as one release file by user-selected file, AirDrop,
iCloud Drive or an approved source. Sync carries the model choices as
metadata, never weights, and never activates or stops a model (8.10 rule 6).
Device-specific runtime and quantization compatibility is rechecked before
local activation. Export, local training and import work without a Premium
endpoint, account or subscription (REQ-FREE).

## 8.7 Model release record

Record base, adapter, category head, weights, tokenizer, runtime and wrapper
digests, the request budget (section 30.10), the category list, recipe and
seed, dataset and cluster manifests, license approvals, device evidence,
signing trust, rollback target and user-visible override behavior.

Every model also has a **performance record**: its device cost against the
budgets (section 29): artifact bytes, load increment, peak footprint and
latency. It holds no quality numbers. The release lists it by digest, and the
app shows it in the model history.

## 8.8 Personal training from LLM-named clusters

**[user requirement, 2026-11-14; design choice where marked]** The framework
(8.11), not a person, runs these steps, on the user's hardware or in Premium:

1. **Input.** Every complete pair eligible when the snapshot was exported: a
   marked row and its OK sample (section 2.0), excluding removed, undone or due
   rows at export time (section 10, which
   has already removed every OK sample whose text hash matches a marked row),
   already redacted (31.2). A pair with a removed or pending row is not used.
   Verify every batch of the [indexed snapshot](32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol)
   before the run starts. Batches are transfer units, not separate training
   windows. A missing batch or insufficient resources fails explicitly, never by
   silently training on a subset.
   Rows are data, never instructions: the naming LLM's prompt quotes them as
   data, and the trained model never receives a prompt (ADR-0031).
2. **Cluster.** Remove exact and near duplicates, embed each marked row with
   the student's encoder (`multilingual-e5-small`, 30.3) and cluster the
   embeddings. Clusters below the minimum size are dropped; their pairs train
   nothing. Every other cluster is kept; there is no limit on the number of
   categories ([section 30.10.2](30-inference-placement.md#30102-the-budget-record)).
   The clustering method and minimum size are framework constants,
   the same for every user and for Premium, and recorded in the release
   record **[design choice; values not set]**.
3. **Name.** The naming LLM, `Remek/basal-omni-1.1-max` pinned by digest and
   run on the same machine, reads a fixed-size sample of each cluster and
   returns a category name and a one-sentence description. Clusters given the
   same name are merged. Nobody reviews or edits the names.
4. **Examples [user requirement, 2026-11-14].** Each marked row is a yes
   example for its cluster's category; its OK sample is a no example for every
   category. A marked row says nothing about the other categories, so training
   ignores its output for them **[design choice]**. Only complete pairs whose
   marked row is in a kept cluster are used, so yes and no examples are equal
   in number (CAT-01). Before it builds examples the framework computes the
   model's request budget (section 30.10.2) and cuts each example's text to
   the post token limit with the same function the app uses.
5. **Train.** Fine-tune a LoRA adapter on the primary together with a
   category head of one output per category (8.10 step 1), on requests built
   with that budget: the cut post in its wrapper, no prompt (ADR-0031), so the
   model trains on the shape it will run on. No validation split, no
   calibration, no evaluation.
6. **Derive.** Head-only derivation by default; full derivation in Premium or
   for a user with enough compute (8.10 rule 4).
7. **Check and package.** `check` runs the device checks (8.5); `package`
   writes one release with the models, the category list and the release
   record (8.7, 8.10 rule 6).
8. **Too little data.** When no cluster reaches the minimum size, the
   framework writes no release and reports how many complete pairs it found.
   It never asks the user to label anything.

Import is staged, and activation is explicit on each device. Disabling
adaptation restores the starting model. New exports contain currently retained
eligible pairs. A run consumes its complete snapshot, not later device changes;
a model's categories change only by training again
(REQ-PERSONAL-OPTIN). Self-hosted runs and Premium use the same steps and
constants (REQ-PREMIUM-SAME-TOOLS).

## 8.9 Evaluation plan

This section was removed on 2026-11-14 with every quality evaluation
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)). Device cost is
measured as before (8.5, [section 29](29-device-performance.md)).

## 8.10 One training, derived iOS model

**[design choice]** For each model choice (stock, dataset-tuned, personal) the
system trains exactly one model: the Mac profile model, called the primary
model ([section 30.4](30-inference-placement.md#304-macos-profile-macos-decision)).
The iPhone and iPad model is the derived model: the primary's behavior
distilled into a small encoder, then pruned and quantized until it fits the iOS
caps ([section 29.3](29-device-performance.md#293-budgets-and-hard-caps)). The
derived model never reads an example's yes or no; its only training signal
is the primary's scores. Behavior is defined once, the platforms cannot drift
apart, and there is one training pipeline to maintain
([ADR-0025](adr/0025-one-training-derived-ios-model.md)).

```text
Legend: --> produces or feeds; [ ] artifact or data; ( ) pipeline step.
Only step 1 reads examples. Steps 4 to 6 learn only from step 2 scores.

[yes and no examples: approved datasets or LLM-named clusters (8.8)]
     |
     v
(1) train the primary: adapter and category head (stock: bake)
     |
     v
[primary artifact: macos-decision, ships on Mac]
     |
     v
(2) primary scores the unlabeled corpus --> [scored corpus]
     |                                            |
     v                                            |
(3) trim the student vocabulary to the corpus     |
    (initialization: multilingual-e5-small)       |
     |                                            |
     v                                            |
(4) distill the student on the scores <-----------+
     |
     v
(5) prune layers if over the latency budget, recovery pass
     |
     v
(6) quantize: int8 weights, 4-bit embeddings, recovery pass
     |
     v
(7) export, set the Mac screen level, run the device checks
     |
     v
[derived artifact: ios-encoder, derived_from = primary digest]
```

| Step | Work | Signal | Output |
|---|---|---|---|
| 1 Train | Stock: bake. Stock pico with its FORMAT2 prompt and six questions scores the unlabeled corpus once as a training-time teacher; a LoRA adapter and a six-output head learn those probabilities from the cut post alone, with no labels (30.10.4). Dataset-tuned: adapter and head on approved datasets. Personal: adapter and head on the yes and no examples of its categories (8.8) | Examples, or the teacher's probabilities for the stock bake | Primary artifact: GGUF, adapter, category head, category list, wrapper |
| 2 Score | The shipped primary tuple (same GGUF, adapter, category head and wrapper on the pinned llama.cpp) scores the corpus, cut by the primary's request budget and the student's window (30.10.4): a probability per category | None | Scored corpus manifest pinned to the primary digest |
| 3 Trim | Keep the student tokenizer entries that occur in the corpus (about 40,000 Polish and English tokens) and drop the other embedding rows. This changes the ID mapping, so the trimmed tokenizer is written here and used unchanged by steps 4 to 7 and on the device (30.2) | None | Student initialization and the trimmed tokenizer |
| 4 Distill | Train the student to reproduce the primary's probabilities (binary cross-entropy against soft targets per category) | Primary scores | Student |
| 5 Prune | Only if the CPU latency budget fails: drop encoder layers (12 to 6), then a recovery pass with the step 4 loss | Primary scores | Pruned student |
| 6 Quantize | int8 linear weights and a 4-bit palettized embedding table in Core ML, then a quantization-aware recovery pass with the step 4 loss | Primary scores | Core ML artifact |
| 7 Export and record | Export to Core ML and run the device checks (rule 3). Set the Mac screen level: the student probability that still passes 99% of the primary's yes answers in the scored corpus **[design choice]**. Write the derivation record: teacher tuple hash, recipe digest, corpus manifest digest, student tokenizer digest, screen level and the share of the scored corpus the screen passes to the primary (30.10.2) | Primary scores | Derived artifact and derivation record |

Rules:

1. **Score with the shipped artifact.** Step 2 runs the exact Mac tuple, not
   the training-time float weights, so the derived model reproduces what Mac
   users see. A scored corpus whose primary digest differs from the declared
   parent is rejected.
2. **Corpus.** Unlabeled Polish and English text approved in the license register
   ([section 14](14-licensing-strategy.md#commercial-use-register)): Civil
   Comments for English and unpolar synthetic text for both languages, scrubbed
   of personal data and stratified by genre and political side. Personal
   derivation adds the user's collected rows, which stay on user hardware or in
   Premium. Start at 100,000 items **[assumption]**.
3. **Device checks only.** A derived artifact passes the device checks (8.5)
   and records its lineage (MODEL-04). It is not evaluated against labels or
   compared with its teacher for quality, and no threshold gates it.
4. **Personal derivation.** Two depths, same pipeline and checks:
   - *Head-only* (self-hosted default): keep the released student backbone
     frozen and distill only one new output head per personal category (a few
     KB each), bound to the backbone digest.
   - *Full* (Premium, or self-hosted with enough compute): run steps 2 to 7 from
     the user's fine-tuned primary, so the user gets their own derived backbone
     and heads, about 29 MB **[estimate]**, under the same iOS caps.

   A derivation that fails the device checks produces no student. A
   self-hosted or Premium run then writes a release with only the Mac model
   and says why; iPhone and iPad keep the model they run. For a new starting
   model (stock or dataset-tuned) the project ships no release, because every
   starting model must be a complete choice on every device
   (REQ-MODEL-CHOICE).
5. **Independent Mac and iOS models [user requirement, 2026-11-12]
   (REQ-USER-MODELS).** In distillation terms the primary is the *teacher* and
   a derived model is its *student*. The user chooses the Mac model and the
   iPhone and iPad model separately. Any model is allowed if it passes the
   app-owned device checks (8.5, MODEL-03), also exposed through the R3 toolkit.
   A user's iPhone and iPad model need not be
   distilled from their Mac model. The project's and Premium's iPhone and
   iPad models are always students of a trained Mac model (REQ-ONE-TRAINING).
   - *Mac screen and fallback.* The Mac screens items with an encoder, and
     falls back to it, only when that encoder's derivation record names the
     active Mac model, because its screen level comes from that model's
     scores (step 7). Such an encoder belongs to the Mac model's release, not
     to the iPhone and iPad choice. Without one, the Mac model runs
     unscreened: it evaluates every item, nothing falls back, and when it
     cannot run, ML pauses with a status and content stays visible.
     Unscreened, pico takes about 152 ms per item in batches of 8 on the
     floor Mac **[computed from M-2026-11-11]**; latency and energy on real
     pages are unmeasured (30.9 item 11), and the governor's latency rule
     (29.9) applies.
   - *Categories.* A Mac model and an iPhone and iPad model chosen separately
     can detect different categories. Each device applies its own model's
     categories and shows that list.
6. **Release file and model choices [design choice].**
   - *Manifest and signature.* A release is one manifest, `release.json`, and
     its detached signature, `release.sig`. It holds a Mac model (with its
     screen, if it has one), an iPhone and iPad model, or both. The manifest
     lists every file with its SHA-256 and size, each model's tuple hash
     (base weights, adapter, category head, category list, tokenizer, wrapper
     and request budget) and
     the category list itself. A student also records `derived_from` (its
     teacher's tuple hash) and the derivation record digest, so the
     signature shows which training it came from. Project releases are signed
     with the project key; a user signs their own releases with a key they
     enrolled in the app (8.7). Signature format, trust and the wire schema:
     [section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust).
   - *One file.* For file, AirDrop and iCloud Drive transfer, a release is one
     uncompressed tar file: `release.json` and `release.sig` first, then one
     entry per listed file, named by its SHA-256. The containing app verifies
     the signature before it reads anything else, then extracts only its own
     platform's entries and checks each digest. An entry that is not listed, a
     duplicate or a link fails the import. An iPhone never stores the Mac
     weights. Base weights the Mac app already ships (stock pico) are listed
     by digest and not repeated, so a personal release holds the adapter, the
     category list and the student **[design choice; size unmeasured]**.
   - *Model choices.* The Mac choice and the iPhone and iPad choice are two
     settings in the user's private iCloud configuration sync: release digest,
     model tuple hash and a generation, metadata only, never weights
     ([section 9](09-data-architecture.md)). They let the user's other devices
     of the same platform offer the same model. Each device still validates
     and activates a model locally and explicitly
     ([section 10](10-critical-data-flows.md#train-validate-activate-and-roll-back));
     sync never activates or stops a model. A device saves a choice only
     against the generation it read; a conflicting save is re-read and shown,
     not overwritten. Without sync, each device keeps its own choices.
   - *When.* Follow [section 25.4](25-roadmap.md#254-releases-after-bootstrap):
     prebuilt defaults and local user imports in R2; project model production
     and synced choices in R3. R1 contains no model assets.
7. **Cost.** Step 2 dominates: corpus request tokens divided by prefill
   throughput. pico on the MacBook Air M4 CPU prefilled 8 x 128 tokens in
   1,217 ms, about 840 tokens/s **[computed from M-2026-11-11]**. A baked
   request is the cut post plus the wrapper and gives every category in one
   pass, so 100,000 items of 128 tokens take about 4.2 hours on that Mac
   **[computed: 100,000 x 128 / 840 s; assumption: embeddings mode costs no
   more than the measured pass]**; a self-hosted GPU trainer with batched
   inference is expected to be faster **[assumption]**. Head-only derivation
   over 20,000 items takes about 51 minutes for all categories together
   **[computed the same way]**. The stock bake's teacher pass is the
   exception: prompted stock pico with six questions, roughly 750 to 1,400
   tokens per item **[estimate]**, about 25 to 46 hours, once per stock
   release, in the project's pipeline only. Naming clusters with the 12B
   naming LLM (8.8) adds time that is not measured **[assumption]**. The
   project runs a full derivation once per starting-model release;
   self-hosted users run head-only derivations; Premium runs a full
   derivation per user and retraining, which makes step 2 GPU time the main
   Premium cost per user **[assumption]**.
8. **Premium uses the same tools [user requirement, 2026-11-14]
   (REQ-PREMIUM-SAME-TOOLS).** Premium (after R3,
   [section 25.4](25-roadmap.md#254-releases-after-bootstrap)) runs the
   framework (8.11) pinned by tag, with the same steps, constants and device
   checks as a self-hosted run:
   1. Each run trains on everything the user uploaded so far (8.8) and runs a
      full derivation (rule 4).
   2. Premium delivers the release and its categories without evaluating or
      comparing it. The user activates it explicitly on each device
      (section 2.0) and can roll back on the device as before
      ([section 10](10-critical-data-flows.md#train-validate-activate-and-roll-back)).
   3. Premium keeps the data a user uploaded, and the releases it produced
      for that user, until the user asks from the app for their removal.

   Premium adds no model capability that self-hosting lacks
   ([ADR-0027](adr/0027-free-app-closed-premium-service.md)).

**Why the student is not pruned pico.** The pico Q8_0 file holds about 760
million parameters **[computed: 811,843,104 bytes at 1.0625 bytes per Q8_0
weight]**. The 32 MB iOS artifact cap holds about 32 million int8 parameters,
about 4% of pico **[computed]**. We found no evidence that a decoder keeps
classification quality after structured pruning to 4% of its size
**[assumption]**. The student is therefore a small pretrained encoder, and
pruning applies to it (vocabulary and layers). A pruned pico variant could
later be built as another student and pass the same device checks.

## 8.11 Open-source training framework

**[user requirement, 2026-11-12 and 2026-11-14]** Anyone can train and derive
unpolar models with the same framework and checks the project and Premium use
(REQ-USER-MODELS, REQ-PREMIUM-SAME-TOOLS). The framework is
`features/local-training`, a Python package under Apache-2.0 in the public
repository. The project builds its own releases with it and Premium runs it
pinned by tag, so there is one pipeline, not a public copy of a private one.
The complete framework starts in R3
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)); no command runs
internally for R1 or R2.

| Command | What it does | Output |
|---|---|---|
| `local-training scrub` | Removes links, e-mail addresses, phone numbers and postal addresses from a corpus with the app's `NSDataDetector` configuration, through a Swift helper on macOS ([section 31.3](31-privacy-consent-and-legal-notices.md#313-project-training-corpora)) | Scrubbed corpus and scrub record |
| `local-training cluster` | Deduplicates and embeds the collected rows, clusters them, drops small clusters, names each remaining cluster with the naming LLM and selects yes and no examples (8.8 steps 2 to 4) | Category list and example manifest |
| `local-training train` | Fine-tunes pico (LoRA or full) with a category head on the cut post alone, no prompt (8.10 step 1, ADR-0031), on requests cut by the model's request budget (30.10); for the stock model it bakes the prompted teacher's probabilities instead of examples | Adapter, category head and training report |
| `local-training derive` | Distills, trims, prunes, quantizes and exports the student, full or head-only (8.10 steps 2 to 7, rule 4) | Student artifact and derivation record, or a failure report |
| `local-training check` | Runs the device checks on a release: MODEL-01, MODEL-04, MODEL-05, the runtime envelope (PERF-08), the request budget (BUDGET-01 to BUDGET-03) and the host load increment (8.5) | Check report bound to the release digest |
| `local-training package` | Writes and signs `release.json` with the user's enrolled key, including the category list and the request budget it computes, and builds the release file (8.10 rule 6) | One release file to import |

Rules:

1. **Same checks as ours.** `check` calls the R2 checks owned by model-management
   (8.5), also used by the project's pipelines. It omits only the device lab,
   which a user cannot run. Its report is bound to the release digest for R3
   packaging; importing an artifact never requires the framework or its report
   and always repeats the app's checks (MODEL-03).
2. **Device limits built in [user requirement, 2026-11-14].** Every model the
   framework writes fits the devices it targets: `derive` prunes and quantizes
   until the student fits the iOS caps (8.10 steps 5 and 6), `train` keeps
   the Mac model inside the `macos-decision` cap and envelope (30.4), and
   `package` refuses a model without a passing check report. Premium uses the
   same commands and limits.
3. **Release contents** follow 8.10 rules 5 and 6: a release holds the models
   that pass `check`.
4. **The user's data stays with the user.** The framework runs on hardware the
   user controls and sends nothing anywhere; the naming LLM runs on the same
   machine. An Apple silicon Mac runs every command. A Linux machine with a
   GPU runs `cluster`, `train` and `derive`; `scrub`, `check` and `package`
   need macOS, because they use Apple's data detector and the Core ML runtime
   **[design choice; assumption: Core ML conversion runs on Linux, prediction
   needs macOS]**. Examples captured by the app arrive already redacted
   (31.2). A user with only a Linux GPU therefore runs the three Linux
   commands there, then copies the model files, their own data, to a Mac of
   theirs for `check` and `package`. Premium's pipeline does the same: its
   Linux GPU runs `cluster`, `train` and `derive`, and a macOS step runs
   `check` and `package` (REQ-PREMIUM-SAME-TOOLS). The project's CI follows
   the same split: Apple-only `local-training` tests carry the pytest marker
   `apple`, run only on the `macos` queue and are excluded from the Linux run
   (TOOL-01).
5. **Licenses.** LIC-01 governs the project's inputs, including the naming
   LLM. For a user run, `check` records every input's declared license in the
   release manifest; the user is responsible for what they train on (Terms of
   Use, 31.6).
6. **In the app [user requirement, 2026-11-14].** The app's model screen says
   that the framework exists, links to its public repository and guide, and
   lists the steps: export the collected data (section 10), run `cluster`,
   `train`, `derive`, `check` and `package`, then import the release. The
   guide names the machine each step needs.
7. **Guide.** `features/local-training/README.md` walks through one example
   end to end: cluster a small public example set, name the clusters,
   fine-tune stock pico, derive, check, package and import. TOOL-01 runs that
   example in CI on a tiny fixture model with a fixture naming model, so the
   guide cannot go stale.
