# 8. ML Architecture

## 8.1 The model: basal (typed-decision, "jev type")

The classifier is **basal** by Remigiusz Kinas: a small, fast, **calibrated
typed-decision** model. Instead of generating text, it reads a **state** (a comment
as JSON) and answers a **typed question**, returning a **probability for each
allowed answer in one forward pass**. [verified in the local `basal` repo, README
and docs/API.md]

Why this fits the product better than a generic classifier:

- **Calibrated probabilities out of the box.** basal reports how sure it is (ECE is
  part of its published evaluation). Calibrated confidence is exactly what a
  dimming policy needs so it can act only when sure. [verified: README "Results"
  reports ECE]
- **Dynamic classes.** Categories are described **in the request** in plain
  language. V1 can ship on **stock basal + taxonomy prompts** with **zero
  fine-tuning**, then improve by fine-tuning. Fine-tuning is an optimization, not a
  prerequisite. [verified: README "a dynamic classifier"]
- **Question types that match the taxonomy.** `score` (ordered levels 0..N +
  expected level) for intensity; `noul` (probability of yes) for binary flags;
  `multi` (independent probability per label) when several can co-occur.
  [verified: README question-type table]
- **Apache-2.0** and ships **MLX** (Apple Silicon) and **GGUF** (llama.cpp) ports.
  [verified: README license + model table]

## 8.2 One family, two roles (teacher / student)

```text
Legend: [ ] model instance   ==> produces

  SELF-HOSTED TRAINING SERVER (Linux/CUDA, no Apple limit)
     [basal-2.0-max 11B  = TEACHER]
         ==> auto-labels the user's exported comments into the 6 categories
         ==> labelled JSONL  --(+ user +/- corrections)-->  basal-finetune
                                                                   |
                                                           LoRA adapter (small)
                                                                   v
  APPLE DEVICE (capable only)
     [basal-2.0-mini 1.5B = STUDENT] + imported LoRA adapter
         ==> on-device ClassificationResult per comment
```

```mermaid
flowchart LR
  subgraph Server[User training server]
    T[basal-2.0-max 11B\nTEACHER / labeler]
    L[labelled JSONL]
    FT[basal-finetune\nLoRA]
    T --> L
    L --> FT
  end
  FB[user +/- corrections] --> FT
  FT --> AD[LoRA adapter artifact]
  subgraph Device[Apple device - capable]
    S[basal-2.0-mini 1.5B\nSTUDENT]
    AD --> S
    S --> CR[ClassificationResult]
  end
```

- **Student** `basal-2.0-mini` (1.5B), MLX-8bit on-device; GGUF fallback.
- **Teacher** `basal-2.0-max` (11B) on the server, used only to **label** data.
- Same artifact format and taxonomy for both. The teacher provides the **rhetoric
  labels** (objective-ish, shared); the user's +/- provides **preference** and
  corrects obvious labeling mistakes. This is why weak feedback does not become the
  sole supervision for propaganda detection. (See docs/10 and ADR-0006.)

Both are the **basal-2.0 family** (fine-tuned from **Bielik v3, Apache-2.0**),
chosen over `basal-omni` (Gemma-based) so the shipped weights are cleanly
redistributable under Apache-2.0. [verified: README NOTICE] On lower-capability
"capable" devices, `basal-omni-pico` (0.8B) is an optional smaller student (note:
Qwen-based license nuance). (docs/14)

## 8.3 The fixed taxonomy (6 categories)

Top product priority: **fight polarization**; isolate the radical/manipulative
extreme; leave the middle of normal discussion alone. The `score` type is the
mechanism: each rhetoric dimension is scored by **intensity 0-3**, and the policy
dims **only the top of the scale**, so normal heated opinion sits in the middle and
is never dimmed.

| # | Category | basal type | Dim when | Fights |
|---|---|---|---|---|
| 1 | Us-vs-them / polarizing framing | `score` 0-3 | level 3 (strong in-group/out-group hostility) | **polarization (top priority)** |
| 2 | Dehumanization toward a group | `score` 0-3 | level 2-3 | extremism, hate |
| 3 | Rage bait / outrage farming | `score` 0-3 | level 3 | engagement manipulation |
| 4 | Fearmongering | `score` 0-3 | level 3 | manipulative fear framing |
| 5 | Spam / low-value bot content | `noul` | high P(yes) | noise |
| 6 | Advertisement / promotion | `noul` | high P(yes) | covert marketing |

**Deliberately excluded:** "misinformation / false". The system classifies
**rhetoric**, not **truth**, and must not claim factual verification without
evidence verification (ADR-0003). Satire, strong opinion, controversy, and
legitimate criticism are expected to score **low** on all six by design, and this
is a measured requirement, not an assumption (precision/recall targets in docs/19).

### Scale semantics (example for us-vs-them)

- **0** neutral/topical, **1** partisan but civil, **2** charged in-group framing,
  **3** hostile dehumanizing us-vs-them. Only **3** dims by default; the user can
  loosen or tighten per category in the policy layer.

## 8.4 Candidate techniques considered (and why basal wins)

| Technique | Accuracy on rhetoric | Latency/RAM on-device | Feature cost | Verdict |
|---|---|---|---|---|
| Decision tree / Random Forest | low on nuanced rhetoric | very low | needs hand features/embeddings | too weak for irony/negation |
| Gradient-boosted trees | moderate | low | needs embeddings as features | viable only as a personalization head |
| Linear classifier | low-moderate | very low | needs embeddings | baseline only |
| Embeddings + light head | moderate-good | medium | embedding pass per item | strong, but two artifacts + uncalibrated |
| Compact NLP / small transformer | good | medium-high | tokenization + forward | close to basal, but not calibrated/typed |
| Transformer (general) | good | high | high | too heavy on-device |
| Hybrid / multi-stage | best cost/accuracy | tunable | mixed | **chosen shape** (pre-filter + basal) |

basal **is** the "compact NLP + calibration + typed output" option, pre-built,
Apache-2.0, with Apple ports and a fine-tune path. It removes the need to build,
calibrate, and maintain our own classifier. The remaining engineering is the
**multi-stage orchestration** around it. (ADR-0006)

> No accuracy or latency numbers are invented here. basal's own Werdykt macro
> accuracy and ECE are reported in its README; **our** taxonomy's precision/recall
> and on-device latency must be **measured** (docs/18, docs/19).

## 8.5 Multi-stage inference (the real on-device design)

Running a 1.5B model on hundreds of comments is the central risk (docs/18). The
design is explicitly multi-stage:

```text
 comment --> [Stage 0: cheap gate]  -- obviously neutral? --> skip (no dim)
                   | borderline / candidate
                   v
             [Stage 1: basal-2.0-mini]  one request, batched
                   |
                   v
             ClassificationResult (cached by dedupKey)
```

- **Stage 0 cheap gate:** a lightweight lexical/heuristic pre-filter (and the
  content-hash cache) removes clearly-neutral and already-seen comments so basal
  runs only on candidates. [design choice; thresholds must be tuned empirically]
- **Stage 1 basal:** batched requests, **visible-first** priority, **cancellation**
  of off-screen/obsolete work, **content-hash caching**, and **confidence gating**
  (do not dim when `confidence` low or `evidenceSufficient` false).
- **Adaptive text length:** classify the first N characters by default (N
  configurable), but widen the window for short comments, quotes/replies, and
  negation-heavy text where the first N chars under-determine the label. The
  "right N" is a parameter worth varying and must be measured. [assumption]

## 8.6 Inference boundary and fallback

- basal runs **natively** (MLX on Apple Silicon, or GGUF/llama.cpp), **not** in
  Safari JavaScript. The content script sends **batched** text to the native host;
  the native host returns results. Treat the JS↔native hop as metered (docs/06).
- **Core ML vs MLX/GGUF:** basal ships MLX and GGUF, not a Core ML package, so the
  native host most likely uses **MLX (Apple Silicon)** or **llama.cpp (GGUF)**, not
  a Core ML conversion. [verified basal ships MLX/GGUF; Core ML conversion is an
  open option, not assumed]
- **Capable devices only:** V1 declares a minimum device tier (recent Apple
  Silicon + sufficient RAM). Below it, the feature shows an explicit "unsupported
  on this device" state. (docs/12, docs/18)
- **Fallbacks:** no adapter present → run **stock basal + taxonomy prompts**; model
  unavailable or over budget → **fail-open** (dim nothing, never hide); incompatible
  taxonomy version → do not activate, keep the previous model.

## 8.7 Separation of ML concerns

The brief's four concerns are kept in separate modules/repos so each can change
alone (ADR-0005):

| Concern | Where | Changes independently of |
|---|---|---|
| **Manipulation detection** | basal student/teacher + taxonomy | plugins, policy |
| **Personalization** | Policy Engine thresholds (+ optional user-weighted fine-tune) | the detector's definitions |
| **Topic clustering** | Category/Cluster Manager (suggests categories) | detection + policy |
| **Policy evaluation** | Policy Engine (pure function) | the model and the DOM |

Personalization deliberately lives mostly in **policy**, not in retraining the
detector to match a user's politics. This is the anti-filter-bubble guardrail
(docs/01 risk 3, docs/10 feedback flow).
