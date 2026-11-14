---
type: Architecture View
status: Proposed
---
# 30. Inference profiles: which model runs where

**[design choice, partly measured]** Inference runs inside the Safari native
extension handler on every platform, through one shared interface, with two
platform profiles: a compact encoder on iPhone and iPad, and a small basal
decision model on Mac. Only the Mac model is trained; the iPhone and iPad model
is derived from it by distillation, pruning and quantization
([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model)).
[M-2026-11-11](measurements/2026-11-11-extension-model-load/index.md) loaded
the iOS encoder shape on all three floor devices and pico on the Mac inside the
handler, with synthetic inputs. Memory and latency below are tagged
**[measured]** where that run covers them; quality, energy and real tokenized
text are not measured. **Request length is a performance contract:** the
number of tokens in every formatted request decides latency and how many items
run in parallel, so each Mac model ships with a prompt budget, and no budget
number is set before a measurement spike
([section 30.10](#3010-prompt-budget-post-limit-prompt-size-and-parallelism),
REQ-PROMPT-BUDGET). The App Store admits Apple silicon Macs and gaming-tier
iPhones and iPads; only the floor devices are measured
([section 29.5](29-device-performance.md#295-device-coverage)). Caps and validation:
[section 29](29-device-performance.md). Research record:
[2026-11-11 research](research/2026-11-11-local-inference-profiles.md).
Decision records: [ADR-0022](adr/0022-inference-placement.md),
[ADR-0023](adr/0023-device-coverage-and-model-caps.md),
[ADR-0026](adr/0026-app-store-device-restriction.md),
[ADR-0025](adr/0025-one-training-derived-ios-model.md).

## 30.1 Facts that decide it

| Fact | Evidence | Consequence |
|---|---|---|
| The mobile handler limit is 188.7 MB (180 MiB), enforced by `per-process-limit` kills; the Mac kernel reports 1,048.6 MB but did not kill at 2,152 MB | **[measured]** [M-2026-11-11](measurements/2026-11-11-extension-model-load/index.md), [M-2026-11-10](measurements/2026-11-10-extension-memory-probe/index.md) | Caps in section 29.3: iOS 130 MB, macOS 730 MB |
| Read-only mapped weights charge under 0.5 MB, even for the 812 MB pico file; copied weights charge their full size | **[measured]** M-2026-11-11 | Weights are always mapped (29.4); model file size is not the memory problem |
| Runtime buffers decide fit: llama.cpp's compute buffer (497 MiB reserved at microbatch 512, 124 MiB at 128), KV cache (24 MiB) and recurrent state (19 MiB per sequence) pushed the mobile handler to 157 to 188 MB | **[measured]** M-2026-11-11 | The measured pico configuration did not fit iOS; the reference profile uses a derived encoder |
| The target encoder (29.5 MB) runs in the handler on CPU at a peak of 11.7 MB, batch 8 in 18 to 21 ms | **[measured]** M-2026-11-11 | CPU is enough on the floor devices |
| Core ML on GPU (`cpuAndGPU`, `all`) on iPad reached 124 to 187 MB, ran slower than CPU, and lost the handler with the full-size control | **[measured]** M-2026-11-11 | GPU compute units are forbidden on iOS (PERF-08) |
| iOS 27 restricts background Neural Engine access "similar to GPU usage restrictions" | **[verified]** [iOS 27 release notes](https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27-release-notes) | The iOS budget must pass on CPU; the Neural Engine is optional |
| "Safari extensions run in the background" (Apple engineer, about Foundation Models rate limits) | **[verified]** [Apple Developer Forums](https://developer.apple.com/forums/thread/789788) | Background restrictions may apply to the handler; with the page visible the Neural Engine worked **[measured]**; hidden and background states are unmeasured |
| On iOS the containing app is usually not running while its extension runs, and the extension cannot call it | **[verified]** [App Extension Programming Guide](https://developer.apple.com/library/archive/documentation/General/Conceptual/ExtensibilityPG/ExtensionOverview.html) | No app-hosted inference on iOS |
| Smallest basal file: `basal-omni-pico` Q8_0 GGUF, 811,843,104 bytes, Apache-2.0, base Qwen3.5-0.8B (Apache-2.0), Polish and English. basal-2.0 models descend from Bielik v3, whose terms forbid processing personal data ([register](14-licensing-strategy.md#commercial-use-register)); the next basal-omni size, 1.0-mini, is 6,172 MB at Q6_K | **[verified]** [pico GGUF files](https://huggingface.co/Remek/basal-omni-pico-GGUF/tree/main), [pico card](https://huggingface.co/Remek/basal-omni-pico) | pico is the only commercially usable basal model for the Mac profile |
| Basal decision API takes free-text criteria per call, one forward pass per prompt, typed answers (`choice`, `noul`, `score`, `multi`) | **[verified]** [basal README at 6c1bba6](https://github.com/rkinas/basal/blob/6c1bba625bd7df46ef193cb779bc5ba959a8bb10/README.md) | On Mac a category is one more question (30.4) |
| No Polish-capable generative model fits the iOS cap; SmolLM2-135M is English only | **[verified]** model cards in the research record | iOS uses an encoder, not an LLM |
| Fine-tuned small encoders beat zero-shot LLMs on these classification tasks | **[verified]** [Zhu 2024](https://arxiv.org/abs/2406.08660), [Ziems 2023](https://arxiv.org/abs/2305.03514) | A small encoder is a viable target for the derived model; whether it keeps the primary's quality is not measured (8.2) |

## 30.2 Shared design

```text
Legend: --> call or message; [ ] component; { } platform-specific part.

[content script] --> [background: visible-first batching, max 8 items,
                      one request in flight per tab, stale items dropped]
                          |  sendNativeMessage (bounded batch)
                          v
     [native handler: InferencePort on one serial model executor]
                          |
            +-------------+--------------+
            v                            v
 {iOS: Core ML encoder,         {macOS: encoder screen on CPU,
  CPU by default}                then pico on llama.cpp CPU}
            |                            |
            +-------------+--------------+
                          v
       [ClassificationObservation per item] --> [pure Swift policy]
                          |
                          v
       [generation-bound presentation commands] --> [content script]
```

- **One interface.** `InferencePort.classify(batch, categories) -> [ClassificationObservation]`
  ([section 7](07-module-catalog-contracts.md)). Policy, presentation,
  caching, capture and the JavaScript side are identical on both platforms.
- **Profile manifest.** Each model artifact carries a manifest: `profile`
  (`ios-encoder` or `macos-decision`), its category list, capabilities
  (`fixed_dimensions`, `derived_heads`), artifact bytes and digest, the
  ledger load increment and transient, tokenizer, runtime, and the shapes it
  supports. An `ios-encoder` manifest also carries `derived_from` (the primary
  artifact digest), the derivation recipe digest and the derivation record
  digest (8.10). `ArtifactValidation` rejects a manifest
  whose bytes exceed the profile cap (MODEL-03), whose profile does not match
  the platform, or whose derived lineage is missing or names an unknown
  primary (MODEL-04).
- **Profile selection** happens at runtime from capability and measurement,
  not from a device list: iOS always uses `ios-encoder`; macOS uses
  `macos-decision` when it loads within the memory guard and passes the
  first-run latency self-check, and otherwise the same `ios-encoder` artifact.
- **Preparation** follows the [Core ML installation protocol](31-secure-training-model-delivery.md#315-core-ml-preparation-and-recoverable-activation)
  in the containing app. The handler only maps prepared artifacts.
- **Concurrency [design choice].** The handler owns each loaded model through
  one serial executor: one load or one batch at a time, never two loads at
  once, and no parallel predictions on one model. The background keeps at most
  one classification request in flight per tab and drops items that left the
  viewport before sending. On Mac the encoder screen and pico run one after
  the other on the same executor, never in parallel.

### Backend selection

From M-2026-11-11; PERF-08 enforces the "forbidden" and envelope entries.

| Backend | iOS and iPadOS | macOS | Evidence |
|---|---|---|---|
| Core ML `cpuOnly` | **Default** | Encoder screen and fallback | **[measured]** Completed on all devices; peak at most 11.7 MB; batch 8 x 128 tokens p50 18.0 to 20.7 ms |
| Core ML `cpuAndNeuralEngine` | Optional, off until the energy run (30.9) shows a gain | Optional for the encoder | **[measured]** Completed on all devices; warm batch 8 p50 9.6 to 10.2 ms; the first load of an artifact took 1.5 to 2.8 s with a process peak of 101.6 MB, later loads in new processes 24 to 50 ms |
| Core ML `cpuAndGPU`, `all` | **Forbidden** | Not used | **[measured]** iPad: 124 to 187 MB, slower than CPU, full-size control lost the handler; `all` may choose the GPU |
| llama.cpp CPU, mapped, repacking off | Not used: pico does not fit | **Default** for pico | **[measured]** Peak 248 MB (1 sequence), 414 MB (8 sequences) |
| llama.cpp Metal | Not used | Not used until measured | **[measured]** iPad: GPU selected, no first logits; Mac: not measured |

**[design choice]** CPU is the iOS default because it already meets any
interactive budget on the floor devices (8 items in about 20 ms), its peak is
about 12 MB instead of the 101.6 MB first Neural Engine load, and it behaves
the same on iOS 26 and 27 and in the background. **[assumption]** The Neural
Engine may use less energy; that is the only open reason to enable it.

## 30.3 iOS and iPadOS profile: `ios-encoder`

| Item | Recommendation and evidence |
|---|---|
| Training | None of its own. Derived from the active `macos-decision` artifact: the primary scores an unlabeled corpus and the student learns those scores (8.10) |
| Student initialization | `intfloat/multilingual-e5-small` (MIT, 117,654,272 parameters, Polish listed) **[verified]** [card](https://huggingface.co/intfloat/multilingual-e5-small); compare the `sdadas/mmlw-e5-small` initialization (Apache-2.0) for Polish |
| Size reduction | Derivation steps 3 to 6: 40,000-row vocabulary, int8 linear weights, 4-bit palettized embeddings. Compiled size 29,498,546 bytes (batch 1) and 30,186,685 bytes (batch 8) **[measured]**, as estimated |
| Outputs | One yes-or-no output per category, distilled from the primary: six for the stock model, one head per personal category (30.5). Not a Jev-type model: it cannot take free-form questions, because no decoder fits the handler |
| Runtime | Core ML `mlprogram`, compiled ahead of time, mapped from the App Group container. One artifact holds batch 1 and batch 8 with shared weights so the 32 MB cap covers both **[design choice; size unmeasured]**. Conversion uses a finite additive attention mask: the float32 minimum overflowed in float16 and produced NaN outputs **[measured]** (MODEL-05). Core AI only after the deployment target reaches 27 ([Core AI caching](https://developer.apple.com/documentation/coreai/managing-model-specialization-and-caching)) |
| Compute | `cpuOnly` by default; `cpuAndNeuralEngine` only after the energy run; never `cpuAndGPU` or `all` (Backend selection, 30.2) |
| Envelope | Sequence 128 tokens; batch 1 or 8. These are the measured shapes; others need a PERF-01 run before PERF-08 admits them |
| Memory | CPU: 3.5 to 4.7 MB after load, peak at most 11.7 MB **[measured]**. Neural Engine: first load of an artifact peaks at 100.4 to 101.6 MB, later loads about 7 MB **[measured]**. Tokenizer not measured. Ledger total 121 MB of the 130 MB cap (29.4) |
| Latency | CPU p50: batch 1 3.2 to 3.6 ms, batch 8 18.0 to 20.7 ms (p95 at most 24.2 ms). Neural Engine warm p50: batch 1 1.3 to 1.9 ms, batch 8 9.6 to 10.2 ms **[measured, floor devices, synthetic tokens, tokenizer excluded]** |
| Fallback inside the profile | Neural Engine to CPU, then batch 8 to 1, then pause (29.9) |

Rejected for iOS: pico on iPhone and iPad (mapped weights fit, but llama.cpp's
runtime buffers took the handler to the limit: every iPhone run was killed and
1 of 10 iPad tuning runs completed, without repeating **[measured]**; smaller
microbatches and contexts are untested and not pursued), HerBERT and
Polish-only RoBERTa (no English, about 124 MB int8), xlm-roberta-base (about
117 MB even trimmed), Gemma 3 270M
(needs trimming; Gemma Terms restrict derivatives), Foundation Models (no
Polish, Apple Intelligence devices only, rate-limited in Safari extensions),
JavaScript inference (non-persistent background).

## 30.4 macOS profile: `macos-decision`

| Item | Recommendation and evidence |
|---|---|
| Contract | Jev-type typed-decision model (30.4 below): state and typed questions in, one probability per answer out, nothing generated; yes or no per category by the rule in 8.3 |
| Model | `Remek/basal-omni-pico-GGUF`, file `basal-omni-pico-Q8_0.gguf`, 811,843,104 bytes, SHA-256 `f8ef7349c730fca055c01255cdaa5c7b94848285d634b61996bbde5835437354` **[measured]** |
| Role | The primary model: the only model trained or fine-tuned, and the source of every `ios-encoder` artifact (8.10) |
| Why pico | Only commercially usable basal file under the 900 MB artifact cap (basal-2.0 models are excluded by Bielik's terms; basal-omni-1.0-mini is 6,172 MB); Werdykt 65.96% versus 61.84% for basal-2.0-mini; the only variant basal's fine-tuning guide tested on a Mac ([FINETUNE.md](https://github.com/rkinas/basal/blob/6c1bba625bd7df46ef193cb779bc5ba959a8bb10/docs/FINETUNE.md)). Trade-off: worse calibration (ECE 0.138 versus 0.035), which shifts yes-or-no answers near one half; unpolar fits no calibration (8.1), so this is not corrected |
| Runtime | llama.cpp release `b12110` XCFramework, pinned by SHA-256, CPU backend. A Swift implementation of basal's prompt contract (FORMAT2), checked against its published test vectors, including the escaping that stops page text forging chat turns. Metal only after it is measured on the Mac |
| Envelope | Memory mapping on, `mlock` off, weight repacking off, `kv_unified` on whenever more than one sequence is used, `n_ctx` 2,048, `n_batch` and `n_ubatch` 512, 4 threads. The sequence count (1 or 8, the measured counts) and the prompt length come from the model's prompt budget (30.10): sequences times request token limit at most `n_ctx`, and request token limit at most `n_ubatch`. The measured batch is 8 x 128 tokens; 8 sequences of 512 tokens would need 4,096 slots and do not fit. **[measured]** Repacking on copied 506 MiB of weights into process memory (peak 1,009 to 1,165 MB) and made prefill about 10 times slower; a split KV cache with 8 sequences gave each 256 tokens and `llama_decode` failed |
| Prompting | The stock model asks its six built-in categories as `noul` or `score` questions; a personal model asks one `noul` question per category (about 105 tokens each **[unmeasured]**), so its prompt differs from every other model's; the rubric goes in a cached state prefix shared across items; the item text is cut to the model's post token limit and the complete request to its request token limit (30.10) |
| Cascade | The `ios-encoder` artifact derived from this primary screens every item first on CPU (both resident, both in the ledger); pico evaluates only items whose screen probability reaches the screen level, in batches of up to 8 sequences. The screen level is set during derivation from the primary's scores (8.10 step 7) |
| Memory | 1 sequence: 177 MB after load, peak 234 to 248 MB. 8 sequences: 325 MB after load, peak 390 to 414 MB **[measured]**. Ledger total with the encoder screen 429 MB of the 730 MB cap (29.4) |
| Latency | Prefill 256 tokens 345 to 358 ms, 512 tokens 626 to 648 ms; 8 x 128 tokens 1,217 ms, about 152 ms per item; first load of a session 4.9 s, later 0.30 s **[measured: MacBook Air M4 on AC power, chat template with synthetic text, not FORMAT2]**. Real FORMAT2 requests of 750 to 1,400 tokens are unmeasured. At the measured 730 to 840 tokens per second they would take about 0.9 to 1.9 s each **[computed; linear extrapolation, assumption]**, so the 152 ms figure does not describe real pages until the 30.10 spike replaces it |
| Process | The handler, model loaded lazily and kept while the process lives. **[measured]** Feasible in the handler on the floor Mac; an `SMAppService` login item over XPC is needed only if macOS enforces its 1,000 MiB limit below the profile's needs (needs user consent under App Review 2.4.5) |
| Fallback | `ios-encoder` on Mac through Core ML on CPU: when pico misses the latency budget, under memory pressure, on load or decode failure. Only an encoder whose derivation record names the active Mac model; without one the Mac model runs unscreened, with no fallback (8.10 rule 5) |

Rejected for Mac: `basal-2.0-mini` and basal 4.5B (Bielik terms forbid
processing personal data; the 4.5B base was also initialized from Qwen2.5-3B
under the Qwen Research License), basal-omni-1.0-mini (6,172 MB), MLX (wires
weights that cannot be swapped, which matters on admitted 8 GB Macs), general LLMs
not trained on the decision format (accuracy and calibration unknown), Llama
3.2 (Polish not supported; naming and notice obligations).

### Decision contract and user-imported models

**[user requirement, 2026-11-11]** unpolar uses Jev-type models, and users can
train and import their own (REQ-USER-MODELS).

**[design choice, terminology]** "Jev-type" describes the decision interface:
state and typed questions in, probabilities over allowed answers out, without
free-text generation. It does not name a network architecture. A transformer
is a network architecture using attention layers; typed decision readout does
not imply that those layers are absent. Model behavior, architecture, runtime
and optimization method are separate properties.

**[verified, published configurations checked 2026-11-11 UTC]** The selected
pico family uses Qwen3.5 with a mixture of recurrent/linear-attention and
full-attention layers ([pico configuration](https://huggingface.co/Remek/basal-omni-pico/blob/65380bbdc549ce33fed697287c796173c4ee1af5/config.json),
[model description](https://huggingface.co/Remek/basal-omni-pico/blob/65380bbdc549ce33fed697287c796173c4ee1af5/README.md)).
The reference iOS student starts from a BERT-style transformer encoder
([e5 configuration](https://huggingface.co/intfloat/multilingual-e5-small/blob/614241f622f53c4eeff9890bdc4f31cfecc418b3/config.json)).
These facts do not establish the original Jev service's internal architecture;
jevos is a separate open-source implementation, not evidence of those internals.

- **Jev-type contract (Mac).** The input is a state (the item text and the
  rubric) and typed questions: `noul` (yes or no), `choice`, `score` and
  `multi`. The output is a probability per answer, read from the
  option-code logits at the first answer position; nothing is generated. This
  is basal's prompt format 2 and the question types of the Jev decision API
  **[verified]** ([pico card](https://huggingface.co/Remek/basal-omni-pico),
  [jevos card](https://huggingface.co/feder-cr/jev)). Every primary model,
  replacement or user model on Mac must meet it.
- **iPhone and iPad.** No Jev-type model fits the handler (30.3), so the iOS
  model is the derived encoder; personal categories reach it as derived heads.
- **User models.** The containing app imports them through
  `ModelArtifactSource` (section 2.2) as a model release (8.10 rule 6) with a
  Mac model (GGUF and manifest: contract version, tokenizer, category list,
  SHA-256), an iPhone and iPad model, or both. The user chooses each platform's
  model separately, and the iPhone and iPad model need not be derived from the
  Mac model (8.10 rule 5).
  `ArtifactValidation` checks format, profile, caps and contract (MODEL-03);
  the memory guard and governor apply as for bundled models. Users make them
  with the open-source toolkit (`local-training train`, `derive`, `check` and
  `package`, section 8.11) on their own hardware, or any tool that produces the
  same contract; either way the release needs a passing `local-training check`
  report, the same checks as the project's releases. A user's model and
  data are theirs: the license register governs only what the project ships
  and runs.
- **[assumption]** A user's Mac model with another architecture than pico has
  unmeasured memory. The 730 MB peak cap and the runtime guard still apply; a
  model that exceeds them is unloaded, and its own derived encoder takes over
  if it has one; otherwise ML pauses with a status.

## 30.5 Personal categories

A personal category comes from an LLM-named cluster of the user's collected
rows (8.8). The Mac model learns it as one `noul` question in its LoRA
adapter. iOS never learns it from examples; it receives a head distilled from
the primary's answers (head-only derivation, 8.10 rule 4), about 3 KB, bound
to the backbone digest. If that head fails the device checks, the category is
Mac-only and the iPhone and iPad status says so.

Rejected for iOS: embedding prototypes fitted to user examples and heads
trained on examples, because each is a second training path whose behavior can
differ from the Mac model. A category can be aimed at one political side,
because the user's own marks define it; it changes only the user's own view
(section 2.0). Derived heads and category lists are user data: they follow the
consent rules of section 9.

## 30.6 Lifecycle, fallback and recovery

**Lifecycle [design choice, measured where tagged].**

1. The containing app prepares artifacts (30.2). The handler maps a model
   lazily on the first classification request in a process and keeps it while
   the process lives.
2. Cost of a cold start **[measured]**: encoder on CPU 154 to 228 ms for the
   first load in a process and 4.7 to 31 ms in a later process; pico 4.9 s for
   the first load of a session (cold page cache) and 0.30 s later.
3. The first Neural Engine load of an artifact (1.5 to 2.8 s, 101.6 MB peak)
   happened once; later processes loaded the same artifact in 24 to 50 ms
   **[measured]**. **[assumption]** Whether the containing app can warm that
   cache for the extension is unmeasured.
4. **[measured]** On iPad, the handler kept the encoder loaded in the same
   process across sequential idle gaps of 1 to 300 s with the page visible.
   This is not a lifetime guarantee: hidden, background and locked states and
   longer gaps are unmeasured, so every request must work after a cold start.

**Recovery [design choice].** Memory kills are `per-process-limit` terminations
**[measured]**; the dying process gets no signal. So recovery happens in the
next process:

1. Before each batch, the handler writes an in-flight marker (PID, kernel start
   time, profile, step-down level) to the App Group container and removes it
   after the reply.
2. A new process that finds a marker from another PID treats it as a
   termination during inference and steps down one level (29.9). Two such
   terminations within 60 s pause ML for the page; the level resets after 10
   minutes without a termination.
3. The background treats a native request without a reply as unclassified,
   fails open and retries that batch at most once, at the next level.
4. A llama.cpp decode failure fails the batch open and clears the context
   before the next batch.

| Condition | Behavior |
|---|---|
| Model missing, invalid, over the cap or wrong profile | Never loaded; nothing dimmed; status explains why |
| Not enough memory before load (29.9) | Skip ML for the request; fail open |
| Memory warning or footprint near the cap | Drop caches, then unload the model |
| Latency over budget | Step down (29.9), then pause |
| Neural Engine unavailable | Same artifact on CPU |
| Mac decision model fails or is too slow | `ios-encoder` on Mac; personal categories only through derived heads |
| Handler terminated | Recovery steps above; repeated terminations pause ML until the next page load |

## 30.7 Fitness for the task

- unpolar detects rhetoric, not truth: propaganda techniques "can be judged
  intrinsically, without the need to retrieve supporting information"
  ([Da San Martino 2020](https://arxiv.org/abs/2009.02696)). Techniques that
  need outside knowledge (cherry picking, quote mining) are out of scope.
- Of the six supplied dimensions, us-vs-them, dehumanization and fearmongering
  map to established constructs and datasets. Rage bait, spam and promotion do
  not, and no Polish data was found for them. **[decision needed]** Which of
  the six the stock model asks in R1: all six, or only the three grounded
  ones. There is no per-category switch (section 2.0), so a category the
  stock model asks always covers the items it answers yes for.
- The main documented false positives are quotation and counter-speech (for
  example 15.6% and 18.4% correct for a commercial classifier on counter-speech
  tests ([HateCheck](https://aclanthology.org/2021.acl-long.4/))), satire, news
  reports about violence, and identity-term bias. Mitigations: genre and
  quote features in the prompt contract, and reveal (REQ-REVEAL-PRECEDENCE).
  With no evaluation their effect is not measured (section 18).
- Minus marks never train the stock model; they train only the user's
  personal model (section 8.8).

## 30.8 Training, derivation and licenses

- Mac: the only training. pico LoRA is possible with basal's tooling (Python,
  Apple silicon, 16 GB or more; basal's guide recommends at least 500
  training and 300 held-out decisions per question type and a calibration
  refit, which unpolar does not use, 8.1); not a shipped in-app feature in
  R1.
- iOS: no training on labels. Every artifact comes from the derivation
  pipeline in section 8.10; full derivations by the project per starting-model
  release, head-only derivations on user hardware for personal categories.
- Licenses: e5-small MIT, mmlw-e5-small Apache-2.0, pico Apache-2.0 (add Qwen
  attribution; basal's NOTICE does not list it).
  The derived model card carries the student's license and the primary's
  attribution, because the derived weights learned from pico's outputs; whether
  they are a derivative work of pico is a legal question (section 14). Every
  model, dataset and corpus must be in the
  [commercial-use register](14-licensing-strategy.md#commercial-use-register)
  (LIC-01).
- Premium: fine-tunes the user's primary and runs a full derivation per user,
  so the user receives their own derived iOS model (section 2.1, 8.10 rule 4).

## 30.9 Measurements and decisions still needed

Answered by M-2026-11-11: the mobile limit and its kill reason, how mapped and
copied weights count, Core ML CPU and Neural Engine on all floor devices, GPU
behavior on iPad, pico on all three devices, and iPad lifetime with a model
resident. Still open:

1. iPhone P1: every compute unit with every output checked, and lifetime with
   the encoder resident under iOS 27 rules.
2. Mac P1: lifetime with pico resident, Metal, and whether macOS enforces its
   1,000 MiB ledger limit under memory pressure.
3. Energy: a 5-minute battery run on CPU and on the Neural Engine; decides
   whether the Neural Engine is enabled on iOS.
4. Real inputs: tokenizer memory and latency on tokenized Polish and English
   fixture text, and FORMAT2 prompts through the Swift port on pico.
5. One encoder artifact with both batch shapes sharing weights: bytes against
   the 32 MB cap and the same memory and latency.
6. Hidden-page, background and locked states; handler lifetime beyond 300 s.
7. The increased-memory-limit entitlement on the extension (informational; no
   design depends on it).
8. A TestFlight install on the floor iPad with `iphone-performance-gaming-tier`
   before the first submission (29.5).
9. One full derivation from stock pico (8.10): step 2 throughput and the
   device checks of the result.
10. Decide: which stock categories R1 asks (30.7); Neural Engine on iOS after
    item 3.
11. The unscreened Mac mode (a Mac model without a measured screen, 8.10
    rule 5): latency and energy on real pages with pico evaluating every
    visible item.
12. **The prompt-budget spike (30.10.5), before any budget number is set.**
    It replaces item 4 for the Mac model and blocks the Mac profile's release
    until done.

**Acceptance:** each profile's model passes MODEL-01 to MODEL-05, PERF-01 and
PERF-08 on the required devices of section 29.5, with 3 consecutive
fresh-process completions (29.8), and recovers as in 30.6 in a
forced-termination test. Every Mac model also passes PROMPT-01 to PROMPT-03.

## 30.10 Prompt budget: post limit, prompt size and parallelism

**[design choice; every number below is unset until the spike in 30.10.5
measures it]** (REQ-PROMPT-BUDGET, [ADR-0030](adr/0030-prompt-budget.md)).
Performance decides whether the Mac model is usable, and request length decides
performance. This section is the only definition of the prompt budget; other
documents link here.

### 30.10.1 Why length is a performance contract

1. **The cache is shared.** With `kv_unified` on, all sequences of one pass
   share `n_ctx` slots. M-2026-11-11 **[measured]**: a split cache gave each of
   8 sequences 256 tokens and `llama_decode` failed. A pass fits only when the
   request tokens of all its sequences total at most `n_ctx`.
2. **A request is more than the post.** The formatted request is the item text
   plus the rubric prefix, one question per category and the answer markers
   (30.4, Prompting). For six categories it is estimated at 750 to 1,400
   tokens **[estimate]** (8.10 item 7).
3. **Prefill time follows total tokens.** The measured rows give about 730
   tokens per second for 256 tokens, 800 for 512 and 840 for 8 x 128
   **[computed from M-2026-11-11; one run per shape]**. Per-item latency is
   therefore roughly request tokens divided by throughput, and parallel
   sequences added little throughput in these shapes. The request token limit
   is the main latency control; the sequence count is secondary.
4. **A request longer than assumed breaks the plan.** The batch splits into
   more passes (slower), a single prompt above `n_ubatch` or `n_ctx` fails to
   decode, or latency passes its budget. The budget makes these states
   unconstructable instead of tested after the fact.

### 30.10.2 The budget record

Each Mac model release carries one budget per model. It depends on the
model's own category list, so it is part of the model, not a global constant.

| Field | Meaning | Set by |
|---|---|---|
| `post_token_limit` | Most item-text tokens, counted with this model's tokenizer after FORMAT2 escaping; longer text is cut to its first tokens | `package` |
| `prompt_overhead_tokens` | Tokens of the formatted request without any post: prefix, one question per category, answer markers | Computed from the category list, tokenizer and prompt contract |
| `request_token_limit` | `prompt_overhead_tokens + post_token_limit` | Derived |
| `parallel_sequences` | Sequences in one pass: one of the measured counts (1 and 8 today) | Derived |
| `pass_latency_p95_ms` | Measured p95 of one pass of worst-case requests on the floor Mac | PERF-01 record |

A budget that breaks an invariant cannot be constructed, packaged or
activated **[design choice]**:

1. `request_token_limit` is at most `n_ubatch`.
2. `parallel_sequences` times `request_token_limit` is at most `n_ctx`. Until
   the spike measures prefix sharing, the rubric prefix counts once per
   request **[assumption, conservative]**.
3. `post_token_limit` is between `min_post_tokens` and `max_post_tokens`
   (framework constants, unset).
4. `pass_latency_p95_ms` is at most `prompt_budget.pass_latency_p95_max_ms`
   in `perf/budgets.yaml` (29.3). A null budget blocks release (29.8).

`package` picks the largest measured `parallel_sequences` whose
`post_token_limit` (the room left in `min(n_ctx / sequences, n_ubatch)` after
the overhead, capped at `max_post_tokens`) is at least `min_post_tokens` and
meets invariant 4. If none does, the category list is too long. The framework
then keeps the largest clusters up to `max_categories` (derived, unset),
records the clusters left out in the release record and never drops one
silently **[design choice]**.

```text
Legend: [ ] stored value; ( ) computed step; --> feeds.

[category list] --+
[tokenizer] ------+--> (count overhead) --> [prompt_overhead_tokens]
[prompt contract] +                                   |
[n_ctx, n_ubatch, latency budget,                     v
 min and max post tokens] ----------> (choose sequences and post limit)
                                                      |
                                                      v
                          [prompt budget in release.json and tuple hash]
                              |                |                |
                              v                v                v
                       training rows    inference cut    batch planner
```

### 30.10.3 The cut and the request

1. **Bound the extraction.** The site plugin and capture read at most
   `item_text_byte_cap` UTF-8 bytes of an item (a model-independent upper
   bound, unset). Nothing beyond it is read, stored, trained on or sent.
2. **Cut by tokens.** Normalize and escape the text as FORMAT2 requires,
   tokenize it with the model's tokenizer and keep the first
   `post_token_limit` tokens, ending on a whole character.
3. **Check the whole request.** Format the request with the model's questions
   and tokenize the complete text, because token merges at the joins can
   change the count (8.6). A request above `request_token_limit` is cut by one
   more token and rebuilt. If it cannot fit, the item is `Unavailable` and
   stays visible; nothing over the limit reaches the runtime.
4. **Plan the batch.** The planner admits requests, visible items first, while
   the count is at most `parallel_sequences` and the token total is at most
   `n_ctx`.
5. **Cache identity.** The post and request token limits are part of the
   inference-cache key (section 9).

Training, derivation scoring and every benchmark build requests with the same
function and the model's own budget (8.8, 8.10). One implementation exists per
language, and both pass the same golden fixtures (PROMPT-01).

### 30.10.4 The budget travels with the model

Personal models have different categories, so their prompts and their room
for the post differ. A release therefore ships the prompt budget with the
model, and it is part of the tuple hash with the base weights, adapter,
category list, tokenizer and prompt contract (8.10 rule 6). Activation
swaps the tuple atomically (REQ-MODEL-ATOMIC), so the post limit and the
parallelism always match the model that runs. `ArtifactValidation` recomputes
the budget and rejects a mismatch (MODEL-03, PROMPT-02). The iPhone and iPad
encoder keeps its fixed 128-token window (30.3); derivation scores the shorter
prefix of the two cuts, so the student reproduces the teacher on the text it
sees **[design choice]**.

### 30.10.5 The spike: measure first, then set numbers

**[design choice]** No budget number is written to `perf/budgets.yaml`, a
manifest or any document before this spike produces it. Until then, values are
`null`, release builds fail on `null` (29.8), tests use labeled fixture budgets
that prove logic and not performance (PROMPT-03), and no document claims that
8 real requests fit or what they cost. The spike runs on the floor Mac
(MacBook Air M4, `llama.cpp` `b12110`) under the 29.8 protocol, with the real
FORMAT2 port, and records device, OS build, runtime and tokenizer digest.

1. **Overhead.** Tokens of the prefix and of one question, for 1, 3, 6, 12 and
   24 categories, with the pico tokenizer, on English and Polish fixtures.
   Gives `prompt_overhead_tokens` as a function of category count.
2. **Prefix sharing.** Whether the rubric prefix is stored once for all
   sequences in the unified cache, and what that saves in slots and time.
3. **Latency and parallelism.** Pass latency (p50, p95) for 1, 2, 4 and 8
   sequences at several request lengths and equal total tokens. Decides
   whether more than 1 and 8 sequences are allowed and whether parallelism
   helps at all (30.10.1 item 3).
4. **Memory.** Peak footprint against the 730 MB cap for those shapes, and for
   `n_ctx` 2,048 and 4,096; the recurrent state per sequence.
5. **Bytes per token.** Worst case over Polish diacritics, emoji sequences,
   placeholders such as `[URL]` and FORMAT2 control strings. Sets
   `item_text_byte_cap` from `max_post_tokens`.
6. **Length distribution.** Share of fixture items (Civil Comments, unpolar
   synthetic text) that each post limit cuts. It describes input length only,
   not model quality (ADR-0029); real pages may differ **[assumption]**.
7. **Tokenizer on the host.** Whether the pinned tokenizer loads without model
   weights, which PROMPT-01 needs on Buildkite hosts (HYG-01 keeps weights out
   of git).
8. **Decision.** The per-item latency budget, `min_post_tokens`,
   `max_post_tokens`, the allowed sequence counts, `max_categories` and
   `item_text_byte_cap`, each cited to its measurement record.

**Acceptance:** a measurement record under `docs/measurements/` with every
row repeatable on 3 consecutive fresh-process runs (29.8), every value in
`perf/budgets.yaml` `prompt_budget` citing that record (PROMPT-03), and a
maintainer unblock for the protected path (POL-01).
