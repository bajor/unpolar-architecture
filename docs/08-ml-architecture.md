---
type: Architecture View
status: Proposed
---
# 8. Independent model assurance

**[design choice]** Model quality is a separate release gate. Type safety, tests,
formal state models and a green build do not establish that a classifier measures
polarization or manipulation. Preserve user agency from section 2: a personal
preference prediction is not an objective rhetoric annotation or factual verdict.

## 8.1 Candidate model and evidence limits

The prior draft selected basal-2.0-mini for on-device inference. It does not
fit iOS. **[design choice]** Macs run `basal-omni-pico` (`macos-decision`): the
primary model, and the only model that is trained or fine-tuned. iPhone and
iPad run a compact encoder derived from it (`ios-encoder`, section 8.10), which
is also the Mac's screen and fallback. basal-omni-1.1-max runs only on
user-controlled or Premium hardware as labeler and evaluator. Every model and
dataset comes from the commercial-use register
([section 14](14-licensing-strategy.md#commercial-use-register)); basal-2.0
models are excluded there because Bielik's terms forbid processing personal
data. A starting model on iOS is
the derived model of the same starting model on Mac. Profiles, evidence and
rejected options: [section 30](30-inference-placement.md).

**[verified, upstream documentation only]** The pinned basal fine-tuning guide
requires fitted calibration after adaptation and describes target/model paths it
has not tested. Upstream results on another task or machine do not certify this
product's six dimensions, languages, quantization or extension process.
[basal fine-tuning at the reviewed revision](https://github.com/rkinas/basal/blob/38b7a954bbc46750e76df0546b2aa056fa48086a/docs/FINETUNE.md); the current release v2.8.0 (commit 6c1bba6) states end-to-end testing only with basal-omni-pico on a Mac.

Remove the old unsourced ranking of trees, embeddings and transformers. Compare
candidate implementations using the same independent task corpus, hardware and
resource budget. Do not reject a simpler classifier without those measurements.
Each profile model's on-device export (Core ML for the encoder, llama.cpp GGUF for pico) and fitted calibration for its actual
numeric output must be demonstrated on device; a Python, MLX or GGUF release
alone does not prove iOS support.

## 8.2 Operational definitions and independent stewardship

The benchmark steward approves category rubrics, ambiguity rules and slices before
model authors tune against them. Examples distinguish ordinary disagreement,
legitimate criticism, satire, quoting, reporting and identity mentions from the
specific rhetorical behavior. Document what textual evidence cannot establish,
including a speaker's intent or factual truth. Multiple independent benchmark
reviewers adjudicate disagreement; retain uncertainty rather than invent gold.
Human benchmark stewardship is not a manual annotation task in the product UI.

```text
Legend: --> data/approval flow; [ ] independently owned artifact

[approved rubric + frozen holdout] --> [independent evaluator]
[training/calibration inputs] --> [candidate artifact] --> [evaluator]
                                                      |
                                         [slice results + uncertainty]
                                                      |
                                  [release or rejection; never auto-pass]
```

## 8.3 Supplied detector schema

**[design choice]** Initial supplied dimensions are us-vs-them framing,
dehumanization, rage bait, fearmongering, spam and promotion. Intensity dimensions
use 0..3; binary dimensions use finite probabilities. Rubrics and threshold
semantics are versioned separately from user filtering preferences. They are
starting options, not the authors' mandatory filtering policy. False/misinformation
is not an output category. Model confidence does not establish factual accuracy.

## 8.4 Dataset separation and provenance

1. Record source URL, immutable revision/content digest, collection method,
   consent/privacy basis, license text, redistribution/training limits, language,
   domain, annotation method and known biases.
2. Group duplicates, source threads/authors where appropriate and near duplicates
   before splitting. Hold related groups out together to prevent leakage.
3. Separate fitting/training, calibration/threshold selection, development and
   untouched final evaluation. Never select a model against its final holdout.
4. Keep private personal data isolated from public seeds and CI. Use synthetic
   pipeline fixtures for ordinary PRs; guarded evaluation never publishes raw data.
5. Neither the labeler nor the primary model may be the only final evaluation
   oracle for a model trained on its labels or derived from its scores. Report
   label disagreement and human-audited benchmark coverage.

Public availability and a dataset-card license field are not sufficient rights
approval. Candidate seeds from the old draft are unapproved until their exact
revision and terms pass [section 14](14-licensing-strategy.md).

## 8.5 Required evaluation slices and measurements

| Concern | Required evidence and failure policy |
|---|---|
| False positives/negatives | Per-category confusion counts, denominators, precision/recall and uncertainty; missing required slice blocks |
| Disagreement versus manipulation | Independently approved benign controversy/criticism/satire/quotation pairs; harmful systematic conflation blocks |
| Political viewpoint | Matched examples across relevant viewpoints; report errors with context and uncertainty; user-chosen preference remains distinct |
| Multilingual behavior | Required languages, code switching, transliteration and low-resource slices; unsupported languages are explicit |
| Ambiguity and abstention | Selective-risk/coverage behavior, evidence sufficiency and calibration; no forced label on insufficient evidence |
| Adversarial content | Negation, quoting, obfuscation, prompt injection, adversarial site metadata and very long/repeated input |
| Whole pipeline | Extraction, truncation, heuristic skips, cache and presentation; Stage-0 false negatives count in final recall |
| Personal adaptation | Criteria adherence, wrong-base/criteria rejection, adequate retain examples, explicit disable/rollback and no rhetoric-label overwrite |
| Calibration/runtime | Fitted parameters tied to exact weights/runtime/quantization; reliability and threshold policy on held-out data |
| Device feasibility | Actual process, physical device, cold/warm load, peak memory, thermal/energy and latency distributions; method and budgets in [section 29](29-device-performance.md) |

Quality thresholds, minimum samples and acceptable uncertainty require an approved
policy before model release. They are currently **[assumption / unresolved]**.
An undefined threshold is a blocked release, not permission to ship. Publish no
invented benchmark numbers and no claim that fine-tuning necessarily improves it.

## 8.6 Local inference and model distribution

Bound requests, prioritize visible content, cancel obsolete work and use full
semantic cache identities from section 9. A cheap prefilter may abstain from
expensive inference, but its errors are part of evaluation. Tokenize the complete
formatted request; do not equate characters with tokens or widen beyond the
approved capture scope silently. On resource/model failure, dim nothing and expose
the reason. Optional personal adaptation absent means use the selected starting
model; unavailable starting model means explicitly unavailable inference.

Distribute models as one release file (8.10 rule 6) by user-selected
file/AirDrop/iCloud Drive or an approved source. CloudKit synchronizes the model
choice as metadata, never weights; it can stop a device whose model no longer
matches the choice but never activates a model. Device-specific runtime/quantization
compatibility is rechecked before local activation. Export, local training and
import must work without a premium endpoint, account or subscription.

## 8.7 Model release record

Record base/adapter/weights/tokenizer/runtime/prompt/schema/criteria digests,
recipe and seed, dataset/split manifests, calibration parameters, independent
per-slice evaluation, license approvals, device evidence, known failures, signing
trust, rollback target and user-visible override behavior. Quality and privacy
reviewers approve release independently of the implementation agent. A failed
model gate cannot be repaired by changing the benchmark to match model behavior.

## 8.8 Personal labeling and training

**[design choice]** The system, not the user, executes this pipeline:

1. Pin the selected starting artifact and the user's confirmed criteria revision.
   Reject missing/ambiguous criteria before labeling; ask for criteria clarification,
   not per-example annotations. Treat captured content as data, never instructions.
2. Deduplicate collected examples. The labeler labels each against the criteria,
   returning criterion IDs, limit/retain decisions, evidence and an abstain state.
   Minus is a collection signal, not a guaranteed criterion match; unmarked
   browsing is neither collected automatically nor treated as a retain label.
3. Validate label schema, criterion membership, evidence and reliability. Exclude
   missing, conflicting, unsupported or below-threshold labels from training;
   preserve rejection reasons separately. Relabel automatically if feasible.
   Labeler self-reported confidence alone is not a reliability certificate.
4. Group near-duplicates before splitting eligible data into training, calibration
   and final evaluation sets. Require enough examples and class/criterion coverage.
   Minus-only collection is biased: if it cannot supply credible retain examples
   or an adequate held-out set, skip training and report insufficient data. Do not
   invent opposite labels or ask the user to manually annotate missing examples.
5. Fine-tune a LoRA adapter on the primary model with eligible training data
   only (8.10 step 1); fit calibration and evaluate criteria adherence on the
   separate held-out sets. Then run head-only derivation (8.10 rule 4) for
   iPhone and iPad. When both pass their gates, write one `paired` release. When
   only the derivation fails, a self-hosted run writes a `mac-only` release and
   says why; importing it turns iPhone and iPad filtering off. Premium publishes
   nothing in that case (8.10 rules 4 to 6).
6. Record criteria revision, labeling model/prompt version, reliability policy,
   accepted/rejected counts, split membership and parent artifact in the model card.
   Import is staged; user activation is explicit. Disabling adaptation restores
   the selected starting model; changing criteria invalidates older personal
   predictions until a matching artifact is evaluated and activated.

**[assumption]** Reliability thresholds, minimum data coverage and target-runtime
quality must be measured on an independently audited benchmark; no numeric gate
or working personal-training implementation is claimed. The user's UI has no
annotation task. These gates apply to self-hosted and future Premium providers.

## 8.9 Evaluation plan

**[design choice]** One evaluation report per model artifact hash, covering
quality and device cost together. Research basis and dataset licenses:
[research record](research/2026-11-11-local-inference-profiles.md).

1. **Data.** Approved sources only (section 14): the Civil Comments test split
   for English real-world text, and Polish and English comments, posts,
   headlines and sponsored posts that are unpolar synthetic text or written by
   annotators, stratified by genre (report, opinion, satire, quotation) and
   political side. No real Polish web text is available under that rule, so
   real-page quality is reported as unmeasured.
   Per dimension and language: at least 250 adjudicated positives, 250 hard
   negatives and 2,000 random items for prevalence **[estimate]**: 245 predicted
   positives give a 95% Wilson interval of about plus or minus 0.05 at
   precision 0.8. Use an enriched pool with inverse-probability weights so
   recall is estimated at real prevalence.
2. **Labels.** Three native annotators with recorded political leaning (only
   with their separate explicit consent, section 31.4) plus an adjudicator; keep the label distribution; report Krippendorff's alpha per
   dimension next to model-to-human agreement. Labeler output is validated
   against these human labels per dimension before use.
3. **Functional suites.** Multilingual HateCheck Polish and English (CC BY 4.0;
   3,815 Polish cases) plus unpolar's own: party-swapped civil criticism,
   quoted rage bait, satire, news about violence, legitimate warnings versus
   fearmongering, ads versus reviews, reclaimed slurs. At least 59 cases per
   functionality and language for a 95% upper bound under 5% false positives
   when zero errors occur.
4. **Metrics.** Per dimension and language: precision, recall, F1 at the
   operating threshold, PR-AUC; quadratic weighted kappa for intensity;
   calibration ECE; risk-coverage with abstention; false-positive rate per
   slice; party-swap flip rate; derived-to-primary agreement; flips caused by
   vocabulary trimming, pruning or quantization (8.10).
5. **Device cost in the same report.** p50 and p95 latency, peak handler
   footprint, cold load and artifact bytes per matrix device (section 29.5),
   so a quality gain that breaks a cap is visible immediately.
6. **Thresholds.** Approved by the benchmark steward before training starts;
   until then a release is blocked (8.5).

## 8.10 One training, derived iOS model

**[design choice]** Each model choice (stock, dataset-tuned, personal) has one
Jev-type primary: the Mac profile model. Only that primary is trained or
fine-tuned on labels; stock has no additional unpolar training. The iPhone and
iPad model is an optimized derivative of its decision behavior, not necessarily
the same network with fewer weights. The distinction between decision interface
and network architecture is in [section 30.4](30-inference-placement.md#decision-contract-and-user-imported-models).

The reference recipe below distills primary scores into a compact encoder,
prunes it when needed and quantizes it for the iOS
[caps](29-device-performance.md#293-budgets-and-hard-caps). Distillation can use a
different student architecture; pruning removes model structure, and quantization
reduces numeric precision. Other optimization recipes can be evaluated, but must
record their lineage/recipe and pass the same MODEL-01 to MODEL-05, ML-01 and
PERF-01/PERF-08 gates before adoption. The derived model never reads human or
labeler labels; its only learned targets are the primary's scores. Agreement and
independent quality are measured, not assumed identical across platforms
([ADR-0025](adr/0025-one-training-derived-ios-model.md)).

```text
Legend: --> produces or feeds; [ ] artifact or data; ( ) pipeline step.
Only step 1 reads labels. Steps 4 to 6 learn only from step 2 scores.

[labels: approved datasets or labeler output (8.8)]
     |
     v
(1) train or fine-tune the primary, fit calibration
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
(7) calibrate to the primary, run the gates
     |
     v
[derived artifact: ios-encoder, derived_from = primary digest]
```

| Step | Work | Signal | Output |
|---|---|---|---|
| 1 Train | Stock: no unpolar training. Dataset-tuned: LoRA adapter on approved datasets. Personal: LoRA adapter on eligible labeler output (8.8). Then fit calibration | Labels | Primary artifact: GGUF, adapter, calibration, prompt contract |
| 2 Score | The shipped primary tuple (same GGUF, adapter, prompt contract and calibration on the pinned llama.cpp) scores the corpus: a calibrated probability per built-in dimension and per criterion, or abstention | None | Scored corpus manifest pinned to the primary digest |
| 3 Trim | Keep the student tokenizer entries that occur in the corpus (about 40,000 Polish and English tokens) and drop the other embedding rows | None | Student initialization |
| 4 Distill | Train the student to reproduce the primary's probabilities (binary cross-entropy against soft targets per output); abstained items are excluded | Primary scores | Student |
| 5 Prune | Only if the CPU latency budget fails: drop encoder layers (12 to 6), then a recovery pass with the step 4 loss | Primary scores | Pruned student |
| 6 Quantize | int8 linear weights and a 4-bit palettized embedding table in Core ML; a quantization-aware recovery pass with the step 4 loss if more decisions flip than the steward allows | Primary scores | Core ML artifact |
| 7 Calibrate and gate | Fit one temperature per output so derived probabilities match the primary's on a held-out scored split; run the gates in rule 3 | Primary scores, held out | Derived artifact |

Rules:

1. **Score with the shipped artifact.** Step 2 runs the exact Mac tuple, not
   the training-time float weights, so the derived model reproduces what Mac
   users see. A scored corpus whose primary digest differs from the declared
   parent is rejected.
2. **Corpus.** Unlabeled Polish and English text approved in the license register
   ([section 14](14-licensing-strategy.md#commercial-use-register)): Civil
   Comments for English and unpolar synthetic text for both languages, scrubbed
   of personal data and stratified by genre and political side as in 8.9. Personal derivation adds the user's eligible collected
   examples, which stay on user-controlled hardware in self-hosted mode; future
   Premium uses only the [authorized transfer](31-secure-training-model-delivery.md#312-consent-transport-and-storage).
   The size is set by measuring
   agreement against corpus size; start at 100,000 items **[assumption]**.
3. **Gates on the derived artifact.** Per output: decision agreement with the
   primary and recall of primary positives on a held-out scored split; flips
   caused by trimming, pruning and quantization; and the same human-label
   evaluation as the primary (8.9). The primary is never the only oracle (8.4).
   Thresholds come from the benchmark steward; until they are approved, release
   is blocked. MODEL-04 checks lineage ([section 20](20-enforcement.md)).
4. **Personal derivation.** Two depths, same pipeline and gates:
   - *Head-only* (self-hosted default, custom criteria): keep the released
     student backbone frozen and distill only new output heads (a few KB
     each), bound to the backbone digest.
   - *Full* (Premium, or self-hosted with enough compute): run steps 2 to 7 from
     the user's fine-tuned primary, so the user gets their own derived backbone
     and heads, about 29 MB **[estimate]**, under the same iOS caps.

   A derivation that fails its gates produces no student. What that means
   depends on what was derived:
   - A head for a custom criterion on an unchanged primary: the release stays
     as it is. The Mac applies the criterion zero-shot through pico (30.5);
     iPhone and iPad do not apply it, and their status says why.
   - A new primary (dataset-tuned or personal adaptation): the project and
     Premium publish nothing, so the active release stays. A self-hosted run
     writes a `mac-only` release and says why the student failed; the user
     may import it (rule 5).
5. **Matched or Mac-only [user requirement, 2026-11-12] (REQ-MODEL-PAIR).**
   In distillation terms the primary is the *teacher* and the derived model is
   its *student*. Users import, choose, activate and roll back a *model
   release* (rule 6) of one of two kinds:
   - `paired`: a teacher and the student distilled from it. The Mac runs the
     teacher with the student as cascade screen and fallback (30.4); iPhone
     and iPad run the student. Both activate and roll back together.
   - `mac-only`: a teacher without a student. The Mac runs it unscreened: the
     teacher evaluates every item, nothing falls back to an encoder, and when
     the teacher cannot run, ML pauses with a status and content stays
     visible. iPhone and iPad filtering is off while this release is the
     user's choice, and their status says the chosen model has no iPhone and
     iPad version.

   No device combines a teacher with another teacher's student. An iPhone or
   iPad runs a student only if its `derived_from` equals the chosen release's
   teacher, and the Mac never screens with another teacher's student. The same
   holds for each custom criterion: iOS applies it only through a head derived
   from the chosen teacher. Project releases (stock, dataset-tuned) and Premium
   releases are always `paired`; only user-made releases can be `mac-only`.
   The unscreened Mac mode sends every visible item to pico, about 152 ms per
   item in batches of 8 on the floor Mac **[computed from M-2026-11-11]**. Its
   latency and energy on real pages are unmeasured (30.9 item 11), and the
   governor's latency rule (29.9) applies.
6. **Release file and shared choice [design choice].**
   - *Manifest and signature.* A release is one manifest, `release.json`, and
     its detached signature, `release.sig`. The manifest lists every file with
     its SHA-256 and size, and the teacher's tuple hash (base weights, adapter,
     calibration, tokenizer and prompt contract). In a `paired` release it also
     holds the student's `derived_from`, equal to that tuple hash, and the
     recipe and agreement report digests. One signature therefore
     authenticates both models and marks them as teacher and student of the
     same training. Project releases are signed with the project key; a user
     signs their own releases with a key they enrolled in the app (8.7).
   - *One file.* For file, AirDrop and iCloud Drive transfer, a release is one
     uncompressed tar file: `release.json` and `release.sig` first, then one
     entry per listed file, named by its SHA-256. The containing app verifies
     the signature before it reads anything else, then extracts only its own
     platform's entries and checks each digest. An entry that is not listed, a
     duplicate or a link fails the import. An iPhone checks the teacher's
     lineage from the signed manifest and never stores the Mac weights. Base
     weights the Mac app already ships (stock pico) are listed by digest and
     not repeated, so a personal release holds the adapter, calibration and
     student **[design choice; size unmeasured]**.
   - *Shared choice.* The user's model choice is one record in their private
     iCloud configuration sync: release digest, kind, teacher tuple hash and a
     generation. It is metadata only, never weights
     ([section 9](09-data-architecture.md)). Each device still validates and
     activates a release locally and explicitly
     ([section 10](10-critical-data-flows.md#train-validate-activate-and-roll-back)).
     Sync never activates a model; it can only stop one. Every device runs the
     chosen release's teacher (Mac) or that teacher's student (iPhone and iPad),
     or nothing: a device that runs another teacher's model stops filtering
     until the user activates the chosen release there. A device saves a new
     choice only against the generation it read; a conflicting save is re-read
     and shown, not overwritten.
   - *Without sync.* With iCloud configuration sync off, each device keeps its
     own choice and the app says the choice is not shared. Each device still
     runs only complete releases under rule 5.
   - *When.* R1 ships one `paired` stock release, built by the release
     pipeline ([section 24.1](24-buildkite-automation.md#241-pipelines)).
     Release kinds and the shared choice start in R2, with model import and
     device-sync ([section 25](25-roadmap.md#254-releases-after-bootstrap)).
7. **Cost.** Step 2 dominates: corpus prompt tokens divided by prefill
   throughput. pico on the MacBook Air M4 CPU prefilled 8 x 128 tokens in
   1,217 ms, about 840 tokens/s **[computed from M-2026-11-11]**. A FORMAT2
   item with six questions is roughly 750 to 1,400 tokens, depending on
   prefix caching **[estimate]**, so 100,000 items take about 25 to 46 hours
   on that Mac **[estimate]**; a self-hosted GPU trainer with batched
   inference is expected to be faster **[assumption]**. Head-only derivation
   of one criterion (about 230 tokens per item) over 20,000 items takes about
   1.5 hours on the same Mac **[estimate]**. The project runs a full derivation
   once per starting-model release; self-hosted users run head-only
   derivations; Premium runs a full derivation per user and retraining, which
   makes step 2 GPU time the main Premium cost per user **[assumption]**.

**Why the student is not pruned pico.** The pico Q8_0 file holds about 760
million parameters **[computed: 811,843,104 bytes at 1.0625 bytes per Q8_0
weight]**. The 32 MB iOS artifact cap holds about 32 million int8 parameters,
about 4% of pico **[computed]**. We found no evidence that a decoder keeps
classification quality after structured pruning to 4% of its size
**[assumption]**. The student is therefore a small pretrained encoder, and
pruning applies to it (vocabulary and layers). A pruned pico variant can be
evaluated later as another student through the same gates.


## 8.11 Public fine-tuning and distillation toolkit

**[user requirement, 2026-11-12]** Anyone can fine-tune and distill unpolar's
models themselves, with the same tools and the same checks the project uses
(REQ-USER-MODELS). The toolkit is `features/local-training`, Apache-2.0, in the
public repository. The project builds its own releases with it, so there is
one pipeline, not a public copy of a private one. Users get it in R2
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)); R1 uses `derive`
internally.

| Command | What it does | Output |
|---|---|---|
| `local-training scrub` | Applies the personal-data rule set to a corpus ([section 31.3](31-privacy-consent-and-legal-notices.md#313-project-training-corpora)) | Scrubbed corpus and scrub record |
| `local-training train` | Fine-tunes a Jev-type teacher (LoRA or full) on labeled examples in the decision format and fits calibration (8.10 step 1) | Teacher adapter, calibration, training report |
| `local-training derive` | Distills, trims, prunes, quantizes and exports the student, full or head-only (8.10 steps 2 to 7, rule 4) | Student artifact and agreement report, or a `mac-only` result |
| `local-training check` | Runs the project's model gates on a release: MODEL-01, MODEL-04, MODEL-05, the agreement gates (8.10 rule 3), the runtime envelope (PERF-08), the host load increment and the public part of the evaluation (8.9: the functional suites and the published evaluation set) against the project's thresholds | Check report bound to the release digest |
| `local-training package` | Writes and signs `release.json` with the user's enrolled key and builds the release file (8.10 rule 6) | One release file to import |

Rules:

1. **Same checks as ours.** `check` is the code the project's own pipelines
   call: `make check-models`, `make check-artifact` and the model-artifact
   pipeline run its subcommands (section 24). It omits only what a user cannot
   run: the device lab and the private human-labeled holdout. The containing
   app imports a release only with a passing check report bound to its digest,
   then repeats its on-device checks, as it does for project releases:
   signature, caps, contract, numerical validity on bundled fixtures, the load
   guard and the first-run latency check (MODEL-03).
2. **Release kinds** follow REQ-MODEL-PAIR (8.10 rule 5): a `paired` release
   when the student passes, a `mac-only` release when only the teacher does.
3. **The user's data stays with the user.** The toolkit runs on hardware the
   user controls, an Apple silicon Mac or a Linux machine with a GPU, and sends
   nothing anywhere. Examples captured by the app arrive already redacted
   (31.2).
4. **Licenses.** LIC-01 governs the project's inputs. For a user run, `check`
   records every input's declared license in the release manifest; the user is
   responsible for what they train on (Terms of Use, 31.6).
5. **Guide.** `features/local-training/README.md` walks through one example
   end to end: fine-tune stock pico on a small public example set, derive,
   check, package and import. TOOL-01 runs that example in CI on a tiny
   fixture model, so the guide cannot go stale.
