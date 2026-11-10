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

The prior draft selected basal-2.0-mini for on-device inference. That is not
deployable on iPhone: it is a 1.5B-parameter model with a 1.1 GB smallest file,
far above the Safari extension memory ceiling. **[design choice]** The device
model is a small multilingual encoder "student" distilled from basal-2.0-max
labels; basal-2.0-max (and optionally basal-2.0-mini) run only on user-controlled
hardware as teacher and evaluator. Placement, evidence and rejected options are
in [section 30](30-inference-placement.md). Stock and dataset-tuned starting
variants remain independent of optional personal adaptation; what "stock" means
for a distilled student is an open product decision (section 30.4).

**[verified, upstream documentation only]** The pinned basal fine-tuning guide
requires fitted calibration after adaptation and describes target/model paths it
has not tested. Upstream results on another task or machine do not certify this
product's six dimensions, languages, quantization or extension process.
[basal fine-tuning at the reviewed revision](https://github.com/rkinas/basal/blob/38b7a954bbc46750e76df0546b2aa056fa48086a/docs/FINETUNE.md).

Remove the old unsourced ranking of trees, embeddings and transformers. Compare
candidate implementations using the same independent task corpus, hardware and
resource budget. Do not reject a simpler classifier without those measurements.
The student's Core ML (or Core AI) export and fitted calibration for its actual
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
5. A teacher must not supply the only final evaluation oracle for a student it
   labeled. Report label disagreement and human-audited benchmark coverage.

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
2. Deduplicate collected examples. The teacher labels each against the criteria,
   returning criterion IDs, limit/retain decisions, evidence and an abstain state.
   Minus is a collection signal, not a guaranteed criterion match; unmarked
   browsing is neither collected automatically nor treated as a retain label.
3. Validate label schema, criterion membership, evidence and reliability. Exclude
   missing, conflicting, unsupported or below-threshold labels from training;
   preserve rejection reasons separately. Relabel automatically if feasible.
   Teacher self-reported confidence alone is not a reliability certificate.
4. Group near-duplicates before splitting eligible data into training, calibration
   and final evaluation sets. Require enough examples and class/criterion coverage.
   Minus-only collection is biased: if it cannot supply credible retain examples
   or an adequate held-out set, skip training and report insufficient data. Do not
   invent opposite labels or ask the user to manually annotate missing examples.
5. Retrain the device student's heads or small adapter on eligible training
   data only (section 30.4); fit
   calibration and evaluate criteria adherence on the separate held-out sets.
   Publish only if the quality gates pass. Otherwise keep the active model.
6. Record criteria revision, labeling model/prompt version, reliability policy,
   accepted/rejected counts, split membership and parent artifact in the model card.
   Import is staged; user activation is explicit. Disabling adaptation restores
   the selected starting model; changing criteria invalidates older personal
   predictions until a matching artifact is evaluated and activated.

**[assumption]** Reliability thresholds, minimum data coverage and target-runtime
quality must be measured on an independently audited benchmark; no numeric gate
or working personal-training implementation is claimed. The user's UI has no
annotation task. These gates apply to self-hosted and future Premium providers.
