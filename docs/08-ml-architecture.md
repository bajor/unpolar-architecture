---
type: Architecture View
status: Proposed
---
# 8. Models: filters, training and device checks

**[user requirement, 2026-11-14, amended 2026-11-20]** No model is evaluated
for quality or compared with another model, and nobody labels collected data
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)). The user writes
the filters the model is asked
([ADR-0033](adr/0033-user-filters-with-gates.md)). A model is accepted when
it passes the device checks (8.5), and the user judges it by using it (8.2).
Its answers are predictions, not objective annotations or factual verdicts.

**[design choice]** R1 consumes prebuilt artifacts and owns their validation
([ADR-0034](adr/0034-inference-ships-in-r1.md));
the production recipes below start in R3. The named candidates are not verified
R1 defaults ([release prerequisite](25-roadmap.md#254-releases-after-bootstrap)).

## 8.1 Models and evidence limits

**[user requirement, 2026-11-20; design choice where marked]** Only basal
models (REQ-BASAL-MODELS, [ADR-0032](adr/0032-basal-runtime-prompts.md)).
Macs run stock `basal-omni-pico` (`macos-decision`): the primary model, and
the only model that is trained or fine-tuned. iPhone and iPad run a model
derived from it with the same architecture (`ios-decision`, 8.10): `pico-t`,
pico with a trimmed vocabulary, or a distilled student if the spike requires
one **[design choice]**. Off the device, the basal engine fine-tunes and
calibrates (`basal-finetune`, `basal-calibrate`) and is the oracle the app's
runtime is checked against (DEC-01). No step needs a larger basal model: the
12B cluster-naming LLM of the previous design is removed (8.8). Every model
and dataset the project uses comes from the commercial-use register
([section 14](14-licensing-strategy.md#commercial-use-register)). A starting
model on iOS is the derived model of the same starting model on Mac.
Profiles, evidence and rejected options:
[section 30](30-inference-placement.md).

**[verified, upstream documentation only]** The pinned basal fine-tuning guide
trains a LoRA adapter on labelled decisions in the model's own prompt format,
with the loss on the option codes, drops the calibration because "the adapter
changes how confident the model is", and recommends refitting it with
`basal-calibrate` on the held-out lines; it was tested end to end only with
basal-omni-pico on a Mac
([FINETUNE.md at `50ce7997`](https://github.com/rkinas/basal/blob/50ce7997520b336e214d6f916aa3e0e4ed83cdc7/docs/FINETUNE.md)).
basal's GGUF engines refuse an adapter at run time: the adapter is fused into
the weights with `basal-fuse-adapter` and converted with `basal-export-gguf`
([SERVING.md at `50ce7997`](https://github.com/rkinas/basal/blob/50ce7997520b336e214d6f916aa3e0e4ed83cdc7/docs/SERVING.md)).
**[design choice]** unpolar follows that route, fuses and exports every
adapter before any device runs it, refits the temperatures on the exported
model because the user's thresholds compare against these probabilities (8.3),
and reads none of the accuracy reports (8.2).

Each profile model's on-device runtime (llama.cpp through `BasalRuntime`, from
the pinned inference repository,
[ADR-0037](adr/0037-inference-repository.md)) must be demonstrated on device;
a Python, MLX or GGUF release alone does not prove iOS support.

## 8.2 What replaces evaluation

**[user requirement, 2026-11-14, kept on 2026-11-20]** There is no benchmark
steward, no annotator, no human-labeled holdout, no quality threshold, no
quality metric and no comparison between models. What remains is mechanical:

- **Device checks** (8.5) decide whether a model can run: size, memory,
  runtime envelope, conformance with basal's contract, numerical validity
  after conversion, lineage and signature.
- **The user decides** whether a model and a filter are useful: a covered
  item can always be revealed (REQ-REVEAL-PRECEDENCE), the app says which
  filter covered it, "Try it" shows a filter's answers on the user's own
  collected rows before the filter is saved, and each device can roll back
  or return to its starting model (section 10).
- **The app is honest about it:** it shows the filters a model was trained
  on (8.7) and says that results can be wrong (section 31.5).
- **Reports are not used.** `basal-finetune` prints held-out accuracy before
  and after training and `basal-calibrate` prints its own figures; the
  framework neither stores, shows, compares nor gates on them (8.8).

What nobody measures, and the consequences, are recorded once in
[section 18](18-risks-and-unknowns.md).

## 8.3 Filters and the cover decision

1. **User filters [user requirement, 2026-11-20].** The user writes each
   filter: a question, its answers, the answers that hide an item and a
   threshold (REQ-USER-FILTERS). How filters become requests is defined once
   in [section 30.5](30-inference-placement.md#305-filters-at-inference);
   the types are in [section 7](07-module-catalog-contracts.md).
2. **Starter library [design choice].** Example filters the user can add
   and edit, none active by default: the six former stock dimensions
   (us-vs-them framing, dehumanization, rage bait, fearmongering, spam and
   promotion) written as questions in Polish and English. **[decision
   needed]** Which examples ship (30.7). False or misleading information is
   not an example: the model sees only the post.
3. **Suggested filters.** Personal training (8.8) may return suggestions:
   a question, the cluster size behind it and the release it came from. A
   suggestion is active only after the user adds it to a domain, or replaces
   that domain's filter with it, and the user may edit it first.
4. **Decision rule [user requirement, 2026-11-20].** For each asked filter
   the model gives a calibrated probability per answer; the filter covers the
   item when the probabilities of its hiding answers add up to more than its
   threshold. The temperatures come from the model's calibration file; a
   personal model carries its own refit file (8.8). The rule is part of
   the decision contract (30.4) and the same on every platform.
5. **Presentation.** When any filter covers an item, unpolar covers it
   (dims or blurs it), shows which filter covered it, and the user can
   reveal it (section 2.0). Model confidence does not establish factual
   accuracy.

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
| Right profile, basal contract (`basal.json` format 2, single-token option codes, calibration file), manifest, lineage to a registered basal base and signature; validation the app runs on the device from its pinned contract, not a required producer report | MODEL-03, DEC-02 |
| Lineage of a derived model | MODEL-04 |
| Converted model numerically valid on fixture inputs; a trimmed model matches its source on prompts whose tokenization uses only kept merges | MODEL-05 |
| The app's runtime renders basal's prompts and gives basal's answers | DEC-01 |
| The tokenizer used in training, distillation and on the device is the one the model ships; Swift and Python give the same token IDs | TOK-01 |
| Shapes inside the runtime envelope; one sequence per `llama_decode` | PERF-08 |
| The longest prompt of the allowed filters fits the context; no prompt text, question list or category head shipped | DEC-02 |
| Load increment, peak footprint and latency within the device budgets | PERF-01, the app's load guard and first-run latency check ([section 29](29-device-performance.md)) |

Gate definitions: [section 20](20-enforcement.md).
The inference repository owns these checks and publishes them as the
versioned model import contract in its `contract/` directory, with the
`decisions check` command that runs them
([ADR-0037](adr/0037-inference-repository.md)). The product's
`tools/repo check-models` and `check-artifact` and the training repository's
`local-training check` all run `decisions check` from the tag they pin and
never reimplement it (TOOL-01, MODEL-08,
[ADR-0036](adr/0036-separate-training-repository.md)). The app runs the same
`ModelAdmission` on the device, from the DecisionKit version it was built
with. A producer report never replaces the app's validation, load guard or
first-run latency check, and importing a model requires no report at all.

## 8.6 Local inference and model distribution

Inference rules have their homes elsewhere: filters and requests in
[section 30.5](30-inference-placement.md#305-filters-at-inference),
scheduling and the runtime in
[section 30.2](30-inference-placement.md#302-shared-design), cache identity
in [section 9](09-data-architecture.md#cache-identity-and-lifetime) and
failure behavior in
[section 30.6](30-inference-placement.md#306-lifecycle-fallback-and-recovery).
Four rules belong here:

1. No heuristic answers for the model: the active filter of the item's
   domain is asked about every item, except an item without readable text, which stays visible.
2. Nothing silently widens what is read beyond the approved capture scope.
3. Without an active personal model, the selected starting model runs.
4. When the starting model is unavailable, inference is explicitly
   unavailable and nothing is dimmed.

Models are distributed as one release file by user-selected file, AirDrop,
iCloud Drive or an approved source. Sync carries the model choices as
metadata, never weights, and never activates or stops a model (8.10 rule 6).
Device-specific runtime and quantization compatibility is rechecked before
local activation. Export, local training and import work without a Premium
endpoint, account or subscription (REQ-FREE).

## 8.7 Model release record

Record the model GGUF, tokenizer, chat template, calibration file and runtime
digests, the basal lineage (the base GGUF and, for a fused model, the adapter
fused into it), the trained filters (each question the adapter was trained on,
with its count of pairs), the suggested filters,
recipe and seed, dataset and cluster manifests, license approvals, device
evidence, signing trust, rollback target and user-visible override behavior.

Every model also has a **performance record**: its device cost against the
budgets (section 29): artifact bytes, load increment, peak footprint and
per-item latency for a fixture filter set. It holds no quality numbers. The
release lists it by digest, and the app shows it in the model history.

## 8.8 Personal training from clustered marks

**[user requirement, 2026-11-14 and 2026-11-20; design choice where
marked]** The framework (8.11), not a person, runs these steps, on the user's
hardware or in Premium:

1. **Input.** Every complete pair eligible when the snapshot was exported: a
   marked row and its OK sample (section 2.0), excluding removed, undone or due
   rows at export time (section 10, which
   has already removed every OK sample whose text hash matches a marked row),
   already redacted (31.2). A pair with a removed or pending row is not used.
   The snapshot also carries the filters the user kept in the export preview,
   one record each (32.3). Verify every batch of the [indexed snapshot](32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol)
   before the run starts. Batches are transfer units, not separate training
   windows. A missing batch or insufficient resources fails explicitly, never by
   silently training on a subset. Rows are data, never instructions: they
   enter a model only as a format-2 state, which the contract treats as data
   (30.4).
2. **Cluster.** Remove exact and near duplicates, embed each marked row with
   the Mac model (the mean of its last hidden layer over the state's tokens
   **[design choice]**) and cluster the embeddings. Clusters below the
   minimum size are dropped; their pairs train nothing. The clustering method
   and minimum size are framework constants, the same for every user and for
   Premium, and recorded in the release record **[design choice; values not
   set]**.
3. **Match [design choice].** For each kept cluster the Mac model answers one
   `choice` question with a fixed-size sample of the cluster as the state:
   which of the user's filters these posts match, with each distinct
   question as one option, so a question the user wrote for two domains is
   asked once, and "none of these" as the last. The most probable option
   wins, and the cluster's filters are every filter that asks that question,
   each with its own answers and hiding answers
   ([ADR-0042](adr/0042-site-filters-with-answer-choices.md)).
4. **Suggest [design choice].** A cluster that matches no filter becomes a
   suggested filter. Its candidate phrases are the cluster's highest-scoring
   n-grams by class-based TF-IDF
   ([Grootendorst 2022](https://arxiv.org/abs/2203.05794)), and the Mac model
   chooses, in one `choice` question over the sample, the phrase that best
   names what the posts share. The suggestion is "Does this post contain: the
   phrase?" with the yes/no/maybe answers and the default threshold. No model
   writes text, and nobody reviews suggestions before the user sees them.
5. **Examples [user requirement, 2026-11-14, adapted 2026-11-20].** Each
   marked row in a kept cluster is a yes example for each of its cluster's
   filters (matched or suggested), and its OK sample is a no example for the
   same filters. Only complete pairs are used, so yes and no examples are
   equal in number for every filter (CAT-01, PAIR-01). Each example is one
   labelled format-2 decision in basal's JSONL, with that filter's question
   and options in the prompt.
   The gold answer of a yes example is the hiding answer the Mac model finds
   most probable for that row, and of a no example the non-hiding answer it
   finds most probable for its OK sample **[design choice]**; for a
   yes/no/maybe filter that is yes, and no or maybe.
6. **Train.** `basal-finetune` on the examples, starting from the user's
   starting model: a LoRA adapter on the decoder's linear layers, the loss
   on the option codes, both option orders, and its default held-out quarter
   split by pair. No category head and nothing baked: the question stays in
   every prompt, so the adapter improves answers to the user's questions and
   the model can still be asked new ones.
7. **Fuse, export and calibrate [design choice].** `basal-finetune` already
   writes the merged weights next to the adapter (`basal-fuse-adapter` does
   the same for an adapter that arrives alone), and basal's GGUF engines
   refuse an unfused adapter (8.1). `basal-export-gguf --outtype q8_0` writes
   the Mac GGUF from those merged weights; its default F16 output would be
   about 1.5 GB **[computed: 811.8 MB / 1.0625 x 2 bytes]**, over the 900 MB
   Mac cap. `fused_adapter_sha256` records the adapter that was merged. `basal-calibrate` then refits the temperatures on the held-out
   quarter against that GGUF served by `basal-serve --mode gguf`, and the
   release ships that file. Its accuracy and threshold reports are discarded
   (8.2).
8. **Derive.** The iPhone and iPad model follows 8.10.
9. **Check and package.** `check` runs the device checks (8.5); `package`
   writes one release with the models, the trained and suggested filters and
   the release record (8.7, 8.10 rule 6).
10. **Too little data.** When no cluster reaches the minimum size, or the
    held-out quarter is below the framework's minimum for refitting
    temperatures **[design choice; value not set]**, the framework writes no
    release and reports how many complete pairs it found. It never asks the
    user to label anything.

Import is staged, and activation is explicit on each device. Disabling
adaptation restores the starting model. New exports contain currently retained
eligible pairs and the current filters. A run consumes its complete snapshot,
not later device changes; an adapter's trained filters change only by
training again, and it can still be asked any filter (REQ-PERSONAL-OPTIN).
Self-hosted runs and Premium use the same steps and constants
(REQ-PREMIUM-SAME-TOOLS).

## 8.9 Evaluation plan

This section was removed on 2026-11-14 with every quality evaluation
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)). Device cost is
measured as before (8.5, [section 29](29-device-performance.md)).

## 8.10 One training, derived iOS model

**[design choice]** For each model choice (stock, dataset-tuned, personal) the
system trains exactly one model: the Mac profile model, called the primary
model ([section 30.4](30-inference-placement.md#304-macos-profile-macos-decision)).
The iPhone and iPad model is the derived model. It keeps pico's architecture,
tokenizer family and format-2 contract, so it is asked the same filters
(REQ-ONE-TRAINING, [ADR-0025](adr/0025-one-training-derived-ios-model.md),
[ADR-0032](adr/0032-basal-runtime-prompts.md)). The derived model never reads
a gold answer. The spike (30.10) chooses one of two kinds once:

- **Trim (first choice).** No corpus is needed. `pico-t` keeps every byte
  token, the chat template's control tokens, the 255 format-2 codes and every
  token whose text uses only Latin letters (Polish diacritics included),
  digits, punctuation, whitespace or emoji and whose BPE merge rank is at
  most a cut-off set for about 40,000 kept tokens; it then
  adds every token and merge on the merge chain of each kept token, so the
  kept set is closed under its merges, and drops the other embedding rows
  and merges. **[measured, M-2026-11-24]** Applied to stock pico the rule
  keeps 40,000 of 248,320 tokens and 39,433 of 247,587 merges at cut-off
  merge rank 39,905, with all 256 byte tokens, all 33 control and
  user-defined tokens and all 255 option codes, and writes a 575,619,136-byte
  artifact. Q8_0 stores 1,088 bytes per 1,024-value row, so whole rows of the
  tied `token_embd.weight` are sliced without requantizing, and the two models
  return bit-identical probabilities when they are fed the same token pieces.
  It runs once per primary: once for the
  stock base, and once for each dataset-tuned or personal Mac model, whose
  fused weights it trims the same way. No training runs for iOS.
- **Distill (fallback).** When `pico-t` misses the iPhone budgets: a student
  with fewer layers of pico's architecture (keeping the 3:1 ratio of
  linear-attention to attention layers), initialized from pico's layers and
  the trimmed embedding, trained to reproduce the Mac model's raw code
  distributions (before its temperatures) on format-2 prompts. It ships the
  teacher's calibration file, so the temperatures are applied once.
- **A trim preserves answers only where the pieces survive [measured,
  M-2026-11-24].** The arithmetic is exact, and the segmentation is not. At a
  40,000-token cut-off no realistic prompt tokenizes identically: none of ten
  Polish and none of ten English fixtures, because Polish needs 1.39 to 1.45
  times more tokens and English 1.027 times. On those prompts the calibrated
  probabilities move by up to 0.320 (Polish) and 0.384 (English), so the
  derived model answers the user's own filters differently from the primary it
  came from. A larger kept set narrows the gap (100,000 tokens cuts the Polish
  inflation to 1.16 times) and does not fit the caps
  ([section 29.3](29-device-performance.md#293-budgets-and-hard-caps)).
- **Calibration of a trim.** Because of the row above, `pico-t` carries its
  own calibration file, refit against its own GGUF, rather than its primary's,
  and its derivation record names that file's digest. MODEL-05 keeps the
  exact-pieces check as a correctness test of the trim and reports the
  divergence over the fixture corpus as each model tokenizes it
  ([section 20](20-enforcement.md#203-gate-catalog)); the product owner sets
  the divergence that is acceptable, since no model is evaluated
  ([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)).

```text
Legend: --> produces or feeds; [ ] artifact or data; ( ) pipeline step.
Only step 1 reads gold answers. Step 4 learns only from step 3 answers.

[labelled format-2 decisions: approved datasets or matched clusters (8.8)]
     |
     v
(1) train the primary: basal-finetune, fuse, export, calibrate
    (stock: none)
     |
     v
[primary: stock or fused pico GGUF + calibration file, ships on Mac]
     |
     +-----------------------------+
     v                             v
(2) trim the vocabulary       (3) the primary answers a question bank
    (once per primary)            over an unlabeled corpus
     |                            (only when a student is needed)
     v                             v
[pico-t of the primary]       (4) distill the student on those answers,
     |                            then prune and quantize if needed
     |                             |
     +-------------+---------------+
                   v
(5) export, run the device checks, write the derivation record
                   |
                   v
[derived artifact: ios-decision, derived_from = primary digest]
```

| Step | Work | Signal | Output |
|---|---|---|---|
| 1 Train | Stock: none, stock pico. Dataset-tuned: `basal-finetune` on approved labelled datasets. Personal: `basal-finetune` on the matched pairs (8.8). Then `basal-export-gguf --outtype q8_0` on the merged weights and `basal-calibrate` against that GGUF on the held-out split | Gold answers | Fused Mac GGUF and calibration file |
| 2 Trim | Apply the trim rule above to the primary's tokenizer, close the kept set under its merges, and rewrite the tokenizer and the GGUF embedding; once per primary | None | `pico-t` GGUF and its trimmed tokenizer |
| 3 Answer | Student only. The shipped primary tuple answers a question bank over the corpus: for a personal derivation the user's trained and suggested filters, plus the starter library and generic decision questions **[design choice]** | None | Answer corpus manifest pinned to the primary digest |
| 4 Distill | Student only. Train the student to reproduce the primary's raw code distributions per prompt (KL divergence, before temperatures), then prune layers if over the latency budget and quantize to Q8_0, each with a recovery pass on the same loss | Primary answers | Student GGUF |
| 5 Export and record | Run the device checks (rule 3). Write the derivation record: parent tuple hash, recipe digest, trim rule version or answer corpus digest, tokenizer digest and the digest of the calibration file it ships | None | Derived artifact and derivation record |

Rules:

1. **Answer with the shipped artifact.** Step 3 runs the exact Mac tuple
   (the exported GGUF and its calibration file) through
   `basal-serve --mode gguf`, not training-time float weights, so the student
   reproduces what Mac users see. An answer corpus whose primary digest
   differs from the declared parent is rejected.
2. **Corpora.** Only a student needs a corpus. It is unlabeled text approved
   in the license register
   ([section 14](14-licensing-strategy.md#commercial-use-register)): Civil
   Comments for English, scrubbed of personal data. No approved Polish source
   exists, and the synthetic corpus cannot be produced because basal models
   do not write text (section 14). A personal derivation adds the user's own
   collected rows, which stay on user hardware or in Premium. Start at
   100,000 items **[assumption]**.
3. **Device checks only.** A derived artifact passes the device checks (8.5)
   and records its lineage (MODEL-04). `pico-t` must also match pico on
   prompts whose tokenization uses only kept merges (MODEL-05), which is a
   conversion check.
   A student is not evaluated against labels or compared with its teacher for
   quality, and no threshold gates it.
4. **Personal derivation.**
   - *With `pico-t`* (default): step 2 trims the user's fused Mac GGUF. No
     training runs; the trimmed file passes the device checks before release.
   - *With a student*: steps 3 and 4 distill a student adapter from the
     user's fused primary over the user's rows and filters; it is fused into
     the student and exported before release, under the same iOS caps.

   A derivation that fails the device checks produces no iOS model. A
   self-hosted or Premium run then writes a release with only the Mac model
   and says why; iPhone and iPad keep the model they run. For a new starting
   model (stock or dataset-tuned) the project ships no release, because every
   starting model must be a complete choice on every device
   (REQ-MODEL-CHOICE).
5. **Independent Mac and iOS models [user requirement, 2026-11-12]
   (REQ-USER-MODELS).** In distillation terms the primary is the *teacher* and
   a derived model is its *student*. The user chooses the Mac model and the
   iPhone and iPad model separately. Any basal-derived model is allowed if it
   passes the app-owned device checks (8.5, MODEL-03), also exposed through
   the R3 toolkit. A user's iPhone and iPad model need not be derived from
   their Mac model. The project's and Premium's iPhone and iPad models are
   always derived from a trained Mac model (REQ-ONE-TRAINING). Both devices
   ask the same filters (synced from R1); a Mac model and an iPhone and iPad
   model chosen separately answer them separately.
6. **Release file and model choices [design choice].**
   - *Manifest and signature.* A release is one manifest, `release.json`, and
     its detached signature, `release.sig`. It holds a Mac model, an iPhone
     and iPad model, or both. The manifest lists every file with its SHA-256
     and size, each model's tuple hash (model GGUF, tokenizer, chat
     template, calibration file and runtime), the basal lineage, and the
     trained and suggested filters. Each model states its `derivation`:
     `none` for a basal model as published or a fused Mac model, `trim` or
     `student` for a derived one, which also records `derived_from` (its
     teacher's tuple hash) and the derivation record digest, so the signature
     shows which training it came from. Project
     releases are signed with the project key; a user signs their own
     releases with a key they enrolled in the app (8.7). Signature format,
     trust and the wire schema:
     [section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust).
   - *One file.* For file, AirDrop and iCloud Drive transfer, a release is one
     uncompressed tar file: `release.json` and `release.sig` first, then one
     entry per listed file, named by its SHA-256. The containing app verifies
     the signature before it reads anything else, then extracts only its own
     platform's entries and checks each digest. An entry that is not listed, a
     duplicate or a link fails the import. An iPhone never stores the Mac
     weights. Model files the apps already ship (stock pico on Mac, `pico-t`
     on iPhone and iPad) are listed by digest and not repeated. A personal or
     dataset-tuned release holds full fused files: a Mac GGUF of about 812 MB
     and an iPhone and iPad GGUF of about 585 MB **[computed from the Q8_0
     sizes; assumption: the trimmed size]**, and each device keeps its active
     and previous models.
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
     prebuilt defaults, local user imports and synced choices in R1; project
     model production in R3.
7. **Cost.** With `pico-t` the iOS side of a personal model is a
   vocabulary trim of its fused weights, with no training **[assumption: a
   conversion of minutes]**. Training is `basal-finetune` on pico, which
   basal ran on a Mac in about 4 GB of unified memory **[verified,
   FINETUNE.md]**; its time for a user's pair count is unmeasured. A student
   distillation is dominated by step 3. `basal-serve --mode gguf` decodes
   each pico prompt from its first token (basal `engine.py`, `GGUFBackend`;
   [research 2026-11-20, 3.4](research/2026-11-20-basal-on-apple-devices.md#34-what-can-run-the-runtime-contract)),
   so 100,000 items with 5
   questions each, of 40 template tokens, a 150-token state and a 40-token
   question, are 115 million prompt tokens: about 40 hours at the roughly
   800 tokens per second the floor Mac CPU prefilled with one sequence
   **[computed from M-2026-11-11; assumption: lengths and question count]**.
   A self-hosted GPU is expected to be faster **[assumption]**. The 12B
   naming pass of the previous design is gone. Premium runs the same steps;
   only a student makes derivation a per-user cost **[assumption]**.
8. **Premium uses the same tools [user requirement, 2026-11-14]
   (REQ-PREMIUM-SAME-TOOLS).** Premium (after R3,
   [section 25.4](25-roadmap.md#254-releases-after-bootstrap)) runs the
   framework (8.11) pinned by tag, with the same steps, constants and device
   checks as a self-hosted run:
   1. Each run trains on everything the user uploaded so far (8.8) and
      derives the iPhone and iPad model (rule 4).
   2. Premium delivers the release and its trained and suggested filters
      without evaluating or comparing it. The user activates it explicitly on
      each device (section 2.0) and can roll back on the device as before
      ([section 10](10-critical-data-flows.md#train-validate-activate-and-roll-back)).
   3. Premium keeps the data a user uploaded, and the releases it produced
      for that user, until the user asks from the app for their removal.

   Premium adds no model capability that self-hosting lacks
   ([ADR-0027](adr/0027-free-app-closed-premium-service.md)).

**Why the iOS model keeps pico's architecture.** The owner requires the same
architecture on every device and questions asked at run time (ADR-0032).
The earlier encoder could not be asked a new question. The trim removes only
what a basal readout never needs on Polish and English text, and structured
pruning with distillation is the published route when more must go
([research 2026-11-20, 4.4](research/2026-11-20-basal-on-apple-devices.md#44-options-for-ios)).

## 8.11 Open-source training framework

**[user requirement, 2026-11-12, 2026-11-14, 2026-11-20 and 2026-11-25]**
Anyone can train and derive unpolar models with the same framework and checks
the project and Premium use (REQ-USER-MODELS, REQ-PREMIUM-SAME-TOOLS). The
framework is `local-training`, a Python package under Apache-2.0 in its own
public repository, `et/unpolar/unpolar-training`
([ADR-0036](adr/0036-separate-training-repository.md)), which calls the basal
engine's own `basal-finetune`, `basal-calibrate` and `basal-serve` pinned by
tag. The project builds its own releases with it and Premium runs it pinned by
tag, so there is one pipeline, not a public copy of a private one. The complete
framework starts in R3
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)); for R1 it runs
only the vocabulary trim that produces the iOS default `pico-t` (8.10), with
`check` and `package`, outside the app and outside the product repository.

| Command | What it does | Output |
|---|---|---|
| `local-training scrub` | Removes links, e-mail addresses, phone numbers, postal addresses, handles and the personal names Apple's name tagger finds from a corpus with the app's redaction configuration (`NSDataDetector`, the handle pattern and `NLTagger`), through a Swift helper on macOS ([section 31.3](31-privacy-consent-and-legal-notices.md#313-project-training-corpora)) | Scrubbed corpus and scrub record |
| `local-training cluster` | Deduplicates and embeds the marked rows, clusters them, drops small clusters, matches each kept cluster to one of the exported filters or writes a suggested filter by basal decisions, and writes the labelled format-2 decisions (8.8 steps 2 to 5) | Labelled decisions, trained and suggested filter lists, cluster manifest |
| `local-training train` | Runs `basal-finetune` on the labelled decisions from the starting model, then `basal-export-gguf --outtype q8_0` on its merged weights and `basal-calibrate` against that GGUF on the held-out split (8.8 steps 6 and 7); for a dataset-tuned starting model the same on approved datasets | Fused Mac GGUF, calibration file and training record |
| `local-training derive` | Trims the vocabulary of a primary (the stock base once, and each fused primary), or distills a student, full or as a student adapter fused before export (8.10) | Derived artifact and derivation record, or a failure report |
| `local-training check` | Runs the device checks on a release: MODEL-01, MODEL-04, MODEL-05, TOK-01, DEC-01 and DEC-02 through `decisions check`, built for macOS from the inference tag the lock pins, with the runtime envelope (PERF-08) and the host load increment (8.5) | Check report bound to the release's tuple hashes and the contract version |
| `local-training package` | Writes and signs `release.json` with the user's enrolled key, including the trained and suggested filters, and builds the release file (8.10 rule 6) | One release file to import |

Rules:

1. **Same checks as ours, pinned.** `check` runs the checks the inference
   repository publishes (8.5), which the project's pipelines also run, from
   the tag recorded in `model-import.lock.json`: the lock names that tag, the
   contract `VERSION` and a tree hash per contract path, `check` builds
   `decisions` from it, and `package` refuses a release without a passing
   report from it. The REQ table the framework's own tests are checked against
   comes from the product commit in `product.lock.json`. MODEL-08 fails a
   missing, stale or edited pin, so a run cannot be checked against an old
   contract or requirement set. `check` omits only the device lab, which a user
   cannot run. Importing an artifact never requires the framework, the lock or
   a report, and always repeats the app's own checks (MODEL-03).
2. **Device limits built in [user requirement, 2026-11-14].** Every model the
   framework writes fits the devices it targets: `derive` trims, prunes and
   quantizes until the iOS model fits the iOS caps (8.10), `train` writes a
   fused model only for a basal base whose profile envelope is measured, and
   `package` refuses a model without a passing check report. Premium uses the
   same commands and limits.
3. **Release contents** follow 8.10 rules 5 and 6: a release holds the models
   that pass `check`.
4. **The user's data stays with the user.** The framework runs on hardware the
   user controls and sends nothing anywhere; basal's tools run on the same
   machine. An Apple silicon Mac runs every command; `check` and `package`
   build the pinned inference repository, which Swift Package Manager fetches.
   A Linux machine with a GPU runs `cluster`, `train` and `derive`; `scrub`,
   `check` and `package` need macOS, because they use Apple's data detector and
   name tagger and the same decision runtime as the app, built for macOS **[design choice]**. Examples captured by the app
   arrive already redacted (31.2). A user with only a Linux GPU therefore runs
   the three Linux commands there, then copies the model files, their own
   data, to a Mac of theirs for `check` and `package`. Premium's pipeline does
   the same: its Linux GPU runs `cluster`, `train` and `derive`, and a macOS
   step runs `check` and `package` (REQ-PREMIUM-SAME-TOOLS). The training
   repository's own CI follows the same split: its Apple-only tests carry the
   pytest marker `apple`, run only on the `macos` queue and are excluded from
   the Linux run (TOOL-01, [section 20.7](20-enforcement.md#207-the-training-repository)).
5. **Licenses.** LIC-01 governs the project's inputs, including the basal
   engine and the basal base models, over each repository's own register
   (section 14). For a user run, `check` records every
   input's declared license in the release manifest; the user is responsible
   for what they train on (Terms of Use, 31.6).
6. **In the app [user requirement, 2026-11-14].** The app's model screen says
   that the framework exists, links to its public repository and guide, and
   lists the steps: export the collected data and filters (section 10), run
   `cluster`, `train`, `check` and `package` (and `derive` when the iOS model
   is a student), then import the release. The guide names the machine each
   step needs.
7. **Guide.** The training repository's `README.md` walks through one example
   end to end: cluster a small public example set against fixture filters,
   match and suggest, fine-tune and calibrate stock pico, check, package and
   import. TOOL-01 runs that example in that repository's CI on a tiny fixture
   model in basal's format, so the guide cannot go stale. It states that the
   whole pipeline needs this repository, the pinned inference repository and a
   Mac, and that importing a model needs neither.
