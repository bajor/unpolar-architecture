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

Distribute a complete validated model/calibration/profile tuple by user-selected
file/AirDrop/iCloud Drive or an approved source. CloudKit synchronizes metadata,
not a forced activation or weight binary. Device-specific runtime/quantization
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
   iPhone and iPad. Publish the adapted primary and its derived artifact
   together, only if both pass their gates. Otherwise publish neither and keep
   the active pair (8.10 rule 4).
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
2. **Labels.** Three native annotators with recorded political leaning (with
   their explicit written consent, section 14) plus an adjudicator; keep the label distribution; report Krippendorff's alpha per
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

   A derivation that fails its gates publishes nothing for iOS. What happens on
   Mac depends on what was derived:
   - A head for a custom criterion on an unchanged primary: the criterion is
     Mac-only. pico evaluates it zero-shot (30.5), the active pair is
     unchanged, and the iOS status says why.
   - A new primary (dataset-tuned or personal adaptation): the new primary is
      not published either, so Mac and iOS keep running the same adaptation
      (rule 5). The active pair stays and the status says why.
5. **One release pair.** The derived manifest records `derived_from` (the
   primary digest), the recipe digest and the agreement report digest. On Mac
   the pair activates and rolls back together, because the derived model is the
   cascade screen and fallback (30.4). On iOS the derived artifact activates
   alone and shows its primary's provenance. A screen or fallback whose
   `derived_from` names another primary is never used. The one Mac primary
   that activates without a derived artifact is a user-imported model that
   came without one (REQ-USER-MODELS, 30.4): it runs unscreened, evaluating
   every item itself, with no encoder fallback, and when it cannot run, ML
   pauses with a status and content stays visible. **Rejected for this
   pipeline:** publishing a new primary alone after a failed derivation. Mac
   and iOS would run different adaptations, and the Mac would depend on the
   unscreened mode, whose latency and energy are unmeasured.
6. **Cost.** Step 2 dominates: corpus prompt tokens divided by prefill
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
