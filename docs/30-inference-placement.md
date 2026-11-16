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
number of tokens in every request decides latency and how many items run in
parallel. The Mac model ships without a prompt (its questions are baked in by
training) and with a request budget, and no budget number is set before a
measurement spike
([section 30.10](#3010-request-budget-post-limit-request-size-and-parallelism),
REQ-REQUEST-BUDGET). The App Store admits Apple silicon Macs and gaming-tier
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
| Basal decision API takes free-text criteria per call, one forward pass per prompt, typed answers (`choice`, `noul`, `score`, `multi`) | **[verified]** [basal README at 6c1bba6](https://github.com/rkinas/basal/blob/6c1bba625bd7df46ef193cb779bc5ba959a8bb10/README.md) | The project's stock bake can ask stock pico its six questions offline (30.10.4); the app sends no questions ([ADR-0031](adr/0031-baked-classifier-no-prompt.md)) |
| A fixed prompt can be distilled into the weights and dropped at inference; a causal LLM with a classification head on its last token matches or beats instruction tuning for text classification | **[verified]** [Choi 2022](https://arxiv.org/abs/2206.11349), [Snell 2022](https://arxiv.org/abs/2209.15189), [Yousefiramandi and Cooney](https://arxiv.org/abs/2512.12677v1) | The Mac model reads only the post and returns one probability per category from a head on its last token (ADR-0031) |
| llama.cpp returns pooled embeddings for any model, including last-token pooling | **[verified]** [PR #7477 (mirror)](https://cdn04132025.gitlink.org.cn/replica/llama.cpp/commit/80ea089d771f0c2d97afa8bead80ded412f600d7) | The app reads pico's last hidden state and applies the category head natively; whether `b12110` does this with a LoRA adapter is measured in 30.10.5 |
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

- **One interface.** `InferencePort.classify(batch) -> [ClassificationObservation]`, with the categories fixed by the active model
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
- **Preparation** happens in the containing app when it runs: verify digests,
  compile to `.mlmodelc`, write to the App Group container, run the
  self-check, and write a **preparation stamp** next to the artifact. The
  handler only maps prepared artifacts whose stamp matches its own build.
- **Preparation stamp [design choice].** The stamp holds the artifact digest,
  the app build number, the `ArtifactValidation` version, the OS build, and the
  runtime and tokenizer versions. A background App Store or OS update replaces
  the extension without launching the app, so artifacts prepared and validated
  by the previous build stay in the App Group container, and without the stamp
  the new extension would map them with none of the new build's checks.
  Before mapping, the handler reads the small stamp file, with no hashing of
  the model, and compares it with constants compiled into its own build. A
  mismatch is `Unavailable(needsPreparation)`: nothing is mapped, the item is
  not dimmed (REQ-LOCAL-INFERENCE), and the status says "Open unpolar to finish
  updating". The app prepares again at its next launch. **[assumption]** A
  compiled `.mlmodelc` can depend on the OS build; whether a background refresh
  task could prepare after an update without a launch is unmeasured, so
  nothing relies on it. The handler never prepares itself: the first Neural
  Engine load peaked at 101.6 MB and the first pico load took 4.9 s
  **[measured]** (30.6), too much for the extension.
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
| ONNX Runtime Web, `wasm` provider, in the extension's JavaScript | Candidate for the encoder only; off until the spike | Not used | Not measured: findings W1 to W10 and spike S1 to S8 in [30.11](#3011-webassembly-evaluated-not-adopted-in-r1) |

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
| Outputs | One yes-or-no output per category, distilled from the primary: six for the stock model, one head per personal category (30.5). It cannot be asked anything: it has one fixed output per category, because no decoder fits the handler |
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
JavaScript and WebAssembly inference (section 30.11, [ADR-0032](adr/0032-wasm-candidate-backend.md)).

## 30.4 macOS profile: `macos-decision`

| Item | Recommendation and evidence |
|---|---|
| Contract | Prompt-free decision model (30.4 below, [ADR-0031](adr/0031-baked-classifier-no-prompt.md)): the post goes in, one probability per trained category comes out of a category head on the last token's hidden state, nothing is generated; the rubric and questions are baked into the weights by training; yes or no per category by the rule in 8.3 |
| Model | `Remek/basal-omni-pico-GGUF`, file `basal-omni-pico-Q8_0.gguf`, 811,843,104 bytes, SHA-256 `f8ef7349c730fca055c01255cdaa5c7b94848285d634b61996bbde5835437354` **[measured]** |
| Role | The primary model: the only model trained or fine-tuned, and the source of every `ios-encoder` artifact (8.10) |
| Why pico | Only commercially usable basal file under the 900 MB artifact cap (basal-2.0 models are excluded by Bielik's terms; basal-omni-1.0-mini is 6,172 MB); Werdykt 65.96% versus 61.84% for basal-2.0-mini; the only variant basal's fine-tuning guide tested on a Mac ([FINETUNE.md](https://github.com/rkinas/basal/blob/6c1bba625bd7df46ef193cb779bc5ba959a8bb10/docs/FINETUNE.md)). Trade-off: worse calibration of its prompted answers (ECE 0.138 versus 0.035), which shifts yes-or-no answers near one half; the stock bake reproduces those answers and unpolar fits no calibration (8.1), so this is not corrected |
| Runtime | llama.cpp release `b12110` XCFramework, pinned by SHA-256, CPU backend. Embeddings mode with pooling `last` and the model's LoRA adapter. A Swift request builder (fixed wrapper token IDs and the cut post; 30.10.3), checked against golden token fixtures shared with the training framework (BUDGET-01). The category head (categories times hidden size floats, about 4 KB per category at hidden size 1,024 **[assumption: hidden size from third-party configs of Qwen3.5-0.8B; confirm from the GGUF]**) runs natively with Accelerate. Page text is tokenized with special-token parsing off, so it cannot forge a control token. Metal only after it is measured on the Mac |
| Envelope | Memory mapping on, `mlock` off, weight repacking off, `kv_unified` on whenever more than one sequence is used, `n_ctx` 2,048, `n_batch` and `n_ubatch` 512, 4 threads. The sequence count (1 or 8, the measured counts) and the request length come from the model's request budget (30.10): sequences times request token limit at most `n_ctx`, and request token limit at most `n_ubatch`. The measured batch is 8 x 128 tokens; 8 sequences of 512 tokens would need 4,096 slots and do not fit. **[measured]** Repacking on copied 506 MiB of weights into process memory (peak 1,009 to 1,165 MB) and made prefill about 10 times slower; a split KV cache with 8 sequences gave each 256 tokens and `llama_decode` failed |
| Request | Fixed wrapper tokens and the item text cut to the model's post token limit: no rubric, question, category text or instruction. The model learned its categories in training (30.10.4), and all categories come from one pass, so the request length does not depend on the number of categories (30.10) |
| Cascade | The `ios-encoder` artifact derived from this primary screens every item first on CPU (both resident, both in the ledger); pico evaluates only items whose screen probability reaches the screen level, in batches of up to 8 sequences. The screen level is set during derivation from the primary's scores (8.10 step 7) |
| Memory | 1 sequence: 177 MB after load, peak 234 to 248 MB. 8 sequences: 325 MB after load, peak 390 to 414 MB **[measured]**. Ledger total with the encoder screen 429 MB of the 730 MB cap (29.4) |
| Latency | Prefill 256 tokens 345 to 358 ms, 512 tokens 626 to 648 ms; 8 x 128 tokens 1,217 ms, about 152 ms per item; first load of a session 4.9 s, later 0.30 s **[measured: MacBook Air M4 on AC power, chat template with synthetic text, not FORMAT2]**. A prompt-free request is the post plus a few tokens, so the measured 8 x 128 shape is the closest to real use, but it used synthetic text, a chat template and the logits output, not last-token pooling; latency of real requests is unmeasured until the 30.10 spike |
| Process | The handler, model loaded lazily and kept while the process lives. **[measured]** Feasible in the handler on the floor Mac; an `SMAppService` login item over XPC is needed only if macOS enforces its 1,000 MiB limit below the profile's needs (needs user consent under App Review 2.4.5) |
| Fallback | `ios-encoder` on Mac through Core ML on CPU: when pico misses the latency budget, under memory pressure, on load or decode failure. Only an encoder whose derivation record names the active Mac model; without one the Mac model runs unscreened, with no fallback (8.10 rule 5) |

Rejected for Mac: `basal-2.0-mini` and basal 4.5B (Bielik terms forbid
processing personal data; the 4.5B base was also initialized from Qwen2.5-3B
under the Qwen Research License), basal-omni-1.0-mini (6,172 MB), MLX (wires
weights that cannot be swapped, which matters on admitted 8 GB Macs), general LLMs
not trained on the decision format (accuracy and calibration unknown), Llama
3.2 (Polish not supported; naming and notice obligations).

### Decision contract and user-imported models

**[user requirement, 2026-11-11, changed 2026-11-14]** unpolar uses basal
Jev-type decision models, and users can train and import their own
(REQ-USER-MODELS). On 2026-11-14 the owner decided that the questions are baked
into the model, so the app ships and sends no prompt
([ADR-0031](adr/0031-baked-classifier-no-prompt.md)).

- **Prompt-free contract (Mac).** The input is a request (30.10.3): fixed
  wrapper tokens and the item text cut to the model's post token limit. The
  output is the hidden state at the last token (llama.cpp pooling `last`)
  multiplied by the model's category head: one probability per category;
  nothing is generated. The manifest names the wrapper, the head and the
  category list, with one head row per category. Asking the questions at run
  time is not part of the contract: the model learned its task in training.
  Every primary model, replacement or user model on Mac must meet it.
- **The base stays Jev-type.** The framework starts from pico, whose FORMAT2
  questions and option-code readout **[verified]**
  ([pico card](https://huggingface.co/Remek/basal-omni-pico),
  [jevos card](https://huggingface.co/feder-cr/jev)) are used only as the
  stock bake's teacher (30.10.4), never in the app.
- **iPhone and iPad.** No decision model of this size fits the handler (30.3),
  so the iOS model is the derived encoder; personal categories reach it as
  derived heads.
- **User models.** The containing app imports them through
  `ModelArtifactSource` (section 2.2) as a model release (8.10 rule 6) with a
  Mac model (GGUF and manifest: contract version, tokenizer, category list,
  wrapper version, request budget, SHA-256), an iPhone and iPad model, or both.
  The user chooses each platform's model separately, and the iPhone and iPad
  model need not be derived from the Mac model (8.10 rule 5).
  `ArtifactValidation` checks format, profile, caps and contract (MODEL-03);
  the memory guard and governor apply as for bundled models. Users make them
  with the open-source toolkit (`local-training train`, `derive`, `check` and
  `package`, section 8.11) on their own hardware, or any tool that produces the
  same contract; either way the release needs a passing `local-training check`
  report, the same checks as the project's releases. A model that expects its
  rubric and questions in a prompt does not meet the contract until training
  bakes them in. A user's model and data are theirs: the license register
  governs only what the project ships and runs.
- **[assumption]** A user's Mac model with another architecture than pico has
  unmeasured memory. The 730 MB peak cap and the runtime guard still apply; a
  model that exceeds them is unloaded, and its own derived encoder takes over
  if it has one; otherwise ML pauses with a status.

## 30.5 Personal categories

A personal category comes from an LLM-named cluster of the user's collected
rows (8.8). The Mac model learns it as one output of its category head,
trained with its LoRA adapter. iOS never learns it from examples; it receives a head distilled from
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

1. The containing app prepares artifacts and their stamps (30.2). The handler
   maps a model lazily on the first classification request in a process, only
   if the stamp matches its build, and keeps it while the process lives.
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
| Prepared by another build (after an update) | Never mapped; `Unavailable(needsPreparation)`; nothing dimmed; status asks the user to open the app |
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
  quote handling the stock teacher's rubric taught, which the bake carries
  over, and reveal (REQ-REVEAL-PRECEDENCE).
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
   fixture text, and requests (wrapper and post) through the Swift builder on pico.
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
12. **The request-budget spike (30.10.5), before any budget number is set.**
    It replaces item 4 for the Mac model and blocks the Mac profile's release
    until done.
13. The iOS tokenizer measurement (30.11.5): library choice, footprint, token
    parity with the training framework and no network access. It replaces
    item 4 for the iOS encoder and blocks the iOS profile's release.
14. The WebAssembly spike (30.11.4), only if the owner schedules it. It blocks
    nothing in R1; WASM-01 keeps WebAssembly out until it is recorded.

**Acceptance:** each profile's model passes MODEL-01 to MODEL-05, PERF-01 and
PERF-08 on the required devices of section 29.5, with 3 consecutive
fresh-process completions (29.8), and recovers as in 30.6 in a
forced-termination test. Every Mac model also passes BUDGET-01 to BUDGET-03.

## 30.10 Request budget: post limit, request size and parallelism

**[design choice; every number below is unset until the spike in 30.10.5
measures it]** (REQ-REQUEST-BUDGET, [ADR-0031](adr/0031-baked-classifier-no-prompt.md)).
Performance decides whether the Mac model is usable, and request length decides
performance. The Mac model ships without a prompt: its rubric and questions are
baked into its weights by training, so a request is only the post plus a few
fixed tokens. This section is the only definition of the request and its
budget; other documents link here.

### 30.10.1 Why length is a performance contract

1. **The cache is shared.** With `kv_unified` on, all sequences of one pass
   share `n_ctx` slots. M-2026-11-11 **[measured]**: a split cache gave each of
   8 sequences 256 tokens and `llama_decode` failed. A pass fits only when the
   request tokens of all its sequences total at most `n_ctx`.
2. **A request is the post plus a few fixed tokens.** It holds the wrapper
   tokens and the cut post, and no rubric, category text,
   question text or instruction (30.10.3). A prompted request would repeat
   them for every item: about 105 tokens per question **[unmeasured]** and
   750 to 1,400 tokens for six categories **[estimate]**. Baking moves that
   cost from every request to training, once (30.10.4).
3. **Prefill time follows total tokens.** The measured rows give about 730
   tokens per second for 256 tokens, 800 for 512 and 840 for 8 x 128
   **[computed from M-2026-11-11; one run per shape]**. Per-item latency is
   therefore roughly request tokens divided by throughput, and parallel
   sequences added little throughput in these shapes. The request token limit
   is the main latency control; the sequence count is secondary.
4. **A request longer than assumed breaks the plan.** The batch splits into
   more passes (slower), a single request above `n_ubatch` or `n_ctx` fails to
   decode, or latency passes its budget. The budget makes these states
   unconstructable instead of tested after the fact.

### 30.10.2 The budget record

Each Mac model release carries one budget per model. It depends on the
model's tokenizer and wrapper, which a user's model may change, so it is part
of the model, not a global constant. It does not depend on the number of
categories.

| Field | Meaning | Set by |
|---|---|---|
| `post_token_limit` | Most item-text tokens, counted with this model's tokenizer; longer text is cut to its first tokens | `package` |
| `wrapper_tokens` | Fixed tokens around the post (begin and end markers), the same for every model of one wrapper version | The wrapper definition |
| `request_token_limit` | `wrapper_tokens + post_token_limit` | Derived |
| `parallel_sequences` | Sequences in one pass: one of the measured counts (1 and 8 today) | Derived |
| `pass_latency_p95_ms` | Measured p95 of one pass of worst-case requests on the floor Mac | PERF-01 record |

A budget that breaks an invariant cannot be constructed, packaged or
activated **[design choice]**:

1. `request_token_limit` is at most `n_ubatch`.
2. `parallel_sequences` times `request_token_limit` is at most `n_ctx`.
3. `post_token_limit` is between `min_post_tokens` and `max_post_tokens`
   (framework constants, unset).
4. `pass_latency_p95_ms` is at most `request_budget.pass_latency_p95_max_ms`
   in `perf/budgets.yaml` (29.3). A null budget blocks release (29.8).
5. **Under half is not post [user requirement, 2026-11-14].** Non-post
   tokens are fewer than half of every request: `2 * wrapper_tokens` is less
   than `request_token_limit`, so the post always gets the larger part. With
   the baked contract the wrapper is a few tokens; the invariant stops a later
   wrapper or a user's model from turning the request back into a prompt.

**No limit on categories [user requirement, 2026-11-14].** A model may have
any number of categories. With the baked contract a category costs, per
category:

1. **Request tokens: 0 per category.** A category is a head row, not text.
   Under the prompted contract one category cost about 105 tokens per request
   **[unmeasured]**; with 8 sequences a request has 256 tokens and at most 127
   of them may be non-post (invariant 5), so a prompted model could have
   carried at most one category per pass. Baking removes that limit.
2. **Compute per item: one head row.** On Mac, 1,024 multiply-adds per item
   per category; pico's pass over a 128-token request is about 760 million
   parameters x 128 tokens, roughly 97 billion multiply-adds **[computed;
   hidden size 1,024 is an assumption, 30.4]**, so even 100 categories add
   about 0.0001%. On iOS, 384 multiply-adds per item per category against an
   encoder pass measured at 18 to 20.7 ms per 8 items.
3. **Memory.** 4 KiB per category on Mac (1,024 x 4 bytes) and 1.5 KiB on iOS
   (384 x 4 bytes); 100 categories fit in the ledgers' margins (29.4).
4. **What grows with categories: the Mac screen.** Each category's screen
   head passes its own share of items to pico, and each passed item costs
   about 152 ms on the floor Mac **[measured: 8 x 128 tokens in 1,217 ms,
   synthetic text]**. `derive` records the share of the scored corpus that
   the screen passes (any head at or above its level), and a release whose
   share is above `screen_pass_share_max` fails BUDGET-02. That bound is
   `(B - t_screen) / (8 x 152 ms)`, with `B` the per-batch latency budget and
   `t_screen` the screen's batch time on Mac, both set by the spike.

So the number of categories does not limit the request, compute or memory
(items 1 to 3), and no count is capped. The screen check (item 4) is the
performance guard: it limits how much content reaches pico, not how many
categories a model has.

`package` picks the largest measured `parallel_sequences` whose
`post_token_limit` (the room left in `min(n_ctx / sequences, n_ubatch)` after
the wrapper, capped at `max_post_tokens`) is at least `min_post_tokens` and
meets invariant 4. If none does, the wrapper is too long for the profile and
the model is rejected. The number of categories does not enter the budget: a
category is one head row, not request tokens (30.10.4).

```text
Legend: [ ] stored value; ( ) computed step; --> feeds.

[tokenizer, wrapper] --> [wrapper_tokens] -+
[n_ctx, n_ubatch, latency budget,          +--> (choose sequences and
 min and max post tokens] -----------------+     post limit)
                                                      |
                                                      v
                                         [request budget in release.json]
                                           |      |       |        |
                                           v      v       v        v
                                    training  inference  batch   stored
                                    rows      cut        planner rows
```

### 30.10.3 The request, the cut and the stored text

1. **Bound the extraction.** The site plugin and capture read at most
   `item_text_byte_cap` UTF-8 bytes of an item (a model-independent upper
   bound, unset) before any tokenization.
2. **Cut by tokens.** Tokenize the post with the model's tokenizer and
   special-token parsing off, so page text can never produce a wrapper or
   other control token. Keep the longest whole-character prefix whose own tokenization
   has at most `post_token_limit` tokens.
3. **Build the request.** The builder writes the wrapper token IDs and the
   post tokens directly, with no
   instruction text. It counts the result; one above `request_token_limit` is
   `Unavailable` and the item stays visible, and nothing over the limit reaches
   the runtime.
4. **Plan the batch.** The planner admits requests, visible items first, while
   the count is at most `parallel_sequences` and the token total is at most
   `n_ctx`.
5. **Cache identity.** The post and request token limits are part of the
   inference-cache key (section 9).
6. **Store only what the model reads, in one form [user requirement,
   2026-11-14].** Every row, a marked item or its OK sample, is stored as its
   redacted text (31.2) cut with the same function to one storage window on
   every device: the stock Mac model's post token limit, counted with the pico
   tokenizer. That is the most any model trained from the rows reads, because
   only the Mac model is trained (8.10), and it gives equal items equal stored
   text, which the export relies on (section 10). On Mac the handler cuts at
   capture with the tokenizer it already runs. The iPhone and iPad handler
   does not load the pico tokenizer (its ledger, 30.3): it stores the
   redacted text cut to `item_text_byte_cap`, and the containing app cuts
   the row to the storage window the next time it runs, and in any case
   before an export reads it **[design choice]**. The row records the window
   and the tokenizer digest. A model with a smaller post limit cuts the text
   again when it trains.

Training, derivation scoring and every benchmark build requests with the same
function and the model's own budget (8.8, 8.10). One implementation exists per
language, and both pass the same golden fixtures (BUDGET-01).

### 30.10.4 The model carries its questions

**[user requirement, 2026-11-14; design choice where marked]** The rubric and
the questions are baked into the weights, so the app ships and sends no prompt.
This is context distillation, a standard fine-tuning technique, and it moves
the cost of the instructions from every request to one training run.

- **Personal and dataset-tuned models.** A LoRA adapter is trained on
  request-shaped inputs, the cut post in its wrapper, together with the
  category head, against the yes and no examples of its categories (8.8,
  8.10 step 1). No prompt is involved.
- **Stock model.** The project runs stock pico once with the FORMAT2 prompt as
  a training-time teacher, which never ships, and trains an adapter and a
  six-output head that reproduce its probabilities from the cut post alone.
  No labels are used. The stock weights are unchanged; the adapter and head
  are project-made files. The Mac "stock" model is therefore stock pico plus
  that adapter and head (docs/18 records the owner decision).
- **Readout [design choice; assumption].** llama.cpp returns the hidden
  state at the request's last token (pooling `last`), and the app multiplies
  it by the category head: one probability per category in one pass. The
  head is a matrix of categories times hidden size, shipped in the release
  and computed with Accelerate, so the readout does not depend on llama.cpp's
  classifier-head support. That `b12110` serves last-token pooling for pico
  with a LoRA adapter is measured in the spike (30.10.5 item 1).
- **One tuple.** The weights, adapter, category head, category list, wrapper version,
  tokenizer and request budget are one tuple with one hash (8.10 rule 6).
  Activation and rollback swap it atomically (REQ-MODEL-ATOMIC), so the post
  limit and the parallelism always match the model that runs. A different
  category list is a different model (REQ-PERSONAL-OPTIN). `ArtifactValidation`
  recomputes the budget, and rejects a manifest that carries prompt text
  (MODEL-03, BUDGET-02).
- **iPhone and iPad.** The encoder keeps its fixed 128-token window (30.3).
  Derivation scores the shorter prefix of the two cuts, so the student
  reproduces the teacher on the text it sees **[design choice]**.

### 30.10.5 The spike: measure first, then set numbers

**[design choice]** No budget number is written to `perf/budgets.yaml`, a
manifest or any document before this spike produces it. Until then, values are
`null`, release builds fail on `null` (29.8), tests use labeled fixture budgets
that prove logic and not performance (BUDGET-03), and no document claims what
8 real requests cost. The spike runs on the floor Mac (MacBook Air M4,
`llama.cpp` `b12110`) under the 29.8 protocol, with the real request builder,
and records device, OS build, runtime and tokenizer digest.

1. **Readout and wrapper.** That `b12110` returns the last-token hidden
   state for pico with a LoRA adapter, what embeddings mode costs against the
   measured logits pass, and the tokens of the wrapper. Sets
   `wrapper_tokens`.
2. **Latency and parallelism.** Pass latency (p50, p95) for 1, 2, 4 and 8
   sequences at several request lengths and equal total tokens. Decides
   whether more than 1 and 8 sequences are allowed and whether parallelism
   helps at all (30.10.1 item 3).
3. **Memory.** Peak footprint against the 730 MB cap for those shapes, and for
   `n_ctx` 2,048 and 4,096; the recurrent state per sequence.
4. **Bytes per token.** Worst case over Polish diacritics, emoji sequences,
   placeholders such as `[URL]`, and text that contains special-token strings.
   Sets `item_text_byte_cap` from `max_post_tokens`.
5. **Length distribution.** Share of fixture items (Civil Comments, unpolar
   synthetic text) that each post limit cuts. It describes input length only,
   not model quality (ADR-0029); real pages may differ **[assumption]**.
6. **Tokenizer on the host.** Whether the pinned tokenizer loads without model
   weights, which BUDGET-01 needs on Buildkite hosts (HYG-01 keeps weights out
   of git), and that special-token parsing off keeps page text from producing
   wrapper tokens.
7. **Decision.** The per-item latency budget, `min_post_tokens`,
   `max_post_tokens`, the allowed sequence counts and
   `item_text_byte_cap`, each cited to its measurement record.

**Not measured by this spike:** how closely the baked stock adapter reproduces
the prompted stock model. ADR-0029 forbids comparing models, so measuring it
needs an owner decision (docs/18).

**Acceptance:** a measurement record under `docs/measurements/` with every
row repeatable on 3 consecutive fresh-process runs (29.8), every value in
`perf/budgets.yaml` `request_budget` citing that record (BUDGET-03), and a
maintainer unblock for the protected path (POL-01).

## 30.11 WebAssembly: evaluated, not adopted in R1

**[design choice; evidence tagged]** WebAssembly (WASM) is the only way to run
an ML runtime or a compiled tokenizer in Safari's JavaScript context. On
2026-11-16 the owner asked where WASM should carry tokenization or inference.
This section records what was evaluated, why R1 keeps both native
([ADR-0032](adr/0032-wasm-candidate-backend.md)), the backend contract that
applies if a measurement changes the answer, and the spike that decides it.
WASM-01 keeps WebAssembly out of the shipped extension until
`perf/budgets.yaml` says it is adopted. Web sources were read on 2026-11-16.

### 30.11.1 Findings

| # | Finding | Consequence |
|---|---|---|
| W1 | Domain decisions are written once in Swift (section 4), and Swift runs on the live path only in the handler (30.2). A JavaScript backend still sends its observations to the handler for policy **[design choice, derived from section 4 and 30.2]** | WASM does not remove the native message or a handler launch. It adds a second process that holds a model |
| W2 | Mapped read-only weights charge under 0.5 MB and copied weights charge their full size **[measured]**. WebAssembly linear memory has no file mapping, and the ONNX Runtime Web documentation does not say whether `InferenceSession.create` copies the model bytes **[assumption; S2 measures it]** | A WASM encoder is expected to charge about its 29.5 MB plus runtime heap, where Core ML charged 3.5 to 4.7 MB. PERF-08 forbids copied weights, so adoption needs a measured exception |
| W3 | The extension's JavaScript runs in its own sandbox, separate from the handler ([section 3](03-system-context.md)) **[verified]**. No limit for that process is documented or measured **[assumption]**. [WebKit bug 256703](https://bugs.webkit.org/show_bug.cgi?id=256703) records a WebAssembly web app killed on iOS with reason `per_process_limit`; the bug states no limit **[verified]** | The caps in 29.3 rest on a measured handler limit. No cap exists for the JavaScript process, so no WASM entry can be written to the ledger |
| W4 | iOS backgrounds are nonpersistent ([section 6](06-plugin-architecture.md)) **[verified]**, so an unloaded background keeps no instance, compiled code or model | Every restart pays instantiation and model load again. Core ML's measured cost is 154 to 228 ms for the first load in a process and 4.7 to 31 ms later (30.6) **[measured]**; the WASM cost is unmeasured, and so is whether a Worker outlives the background page |
| W5 | A Manifest V3 extension compiles WebAssembly only with `'wasm-unsafe-eval'` in `script-src`, for example `script-src 'self' 'wasm-unsafe-eval'` ([MDN, modified 2026-08-06](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json/content_security_policy)); the page's Safari compatibility table did not load **[verified]**. Safari 18 rejected that keyword in extension pages; WebKit fixed it in commit 293854@main on 2025-04-18 and names no Safari version. The same report shows `Unexpected response MIME type. Expected 'application/wasm'` for a `.wasm` file in an extension ([bug 290153](https://bugs.webkit.org/show_bug.cgi?id=290153)) **[verified]** | Whether the 26.0 deployment target accepts the keyword, and how a `.wasm` file must be served, are unknown until S1 |
| W6 | The host page's CSP may apply to content-script WebAssembly, each tab would hold its own instance, and navigation drops it. The CSPs of x.com and youtube.com were not read **[assumption]** | A backend would live in the background script or an extension page, never in a site plugin |
| W7 | ONNX Runtime Web uses several threads only when `crossOriginIsolated` is enabled; `numThreads` defaults to half of `navigator.hardwareConcurrency` or 4, whichever is smaller, and 1 disables threads. The proxy worker cannot work in a CSP-restricted environment or with WebGPU ([ORT env flags](https://onnxruntime.ai/docs/tutorials/web/env-flags-and-session-options.html)) **[verified]**. Whether a Safari extension page can be cross-origin isolated is unverified | Plan for one thread and no proxy worker. Latency on the floor devices is unmeasured |
| W8 | ONNX Runtime Web lists WebGPU and WebNN as experimental ([ORT web build](https://onnxruntime.ai/docs/build/web.html)) **[verified]**. Core ML on the GPU was slower and charged 124 to 187 MB on iPad **[measured]** | Only the CPU `wasm` provider is eligible, matching the iOS GPU ban of PERF-08 |
| W9 | ONNX Runtime Web states a 4 GB WebAssembly memory limit and runs ONNX models, not GGUF ([ORT large models](https://onnxruntime.ai/docs/tutorials/web/large-models.html)) **[verified]**. Pico is 811.8 MB, more than the 730 MB Mac peak cap if copied (29.3) | WASM does not apply to `macos-decision`. The Mac encoder screen uses the iOS artifact and follows the iOS result |
| W10 | The iOS encoder's tokenizer (XLM-RoBERTa SentencePiece Unigram, trimmed to about 40,000 entries, 8.10) has no chosen Swift library, and the ledger's 5 MB is an estimate (29.4). Candidates: swift-transformers `Tokenizers` (Apache-2.0, release 1.4.0 listed as 02 Nov with no year, BPE, WordPiece and Unigram, iOS 16 and macOS 13 or later; its target depends on `Hub` and `swift-jinja`, and `Hub` pulls `swift-huggingface`, `swift-collections`, `swift-crypto` and `yyjson`) and `@huggingface/tokenizers` (Apache-2.0, pure JavaScript with no WASM, no dependencies, about 8.3 kB gzip; its README lists regex constructs it cannot translate) ([swift-transformers](https://github.com/huggingface/swift-transformers), [tokenizers.js](https://github.com/huggingface/tokenizers.js)) **[verified]** | A compiled WASM tokenizer is not needed: the JavaScript candidate is already pure JavaScript. Using it adds a third tokenizer implementation beside Swift and Python and moves token counting out of the handler that holds the tuple's tokenizer. Rejected. The Swift candidate is measured in 30.11.5 |

### 30.11.2 Decision

1. **[design choice]** In R1 both tokenization and inference stay in the native
   handler (30.3, 30.4). No WASM runtime, `.wasm` file, Worker or
   `wasm-unsafe-eval` ships in the extension (WASM-01).
2. WASM is not used for `macos-decision` (W9).
3. For `ios-encoder`, WASM stays a candidate backend behind the same interface.
   30.11.3 fixes its contract so adoption does not change the native
   interface, and 30.11.4 is the only route to adoption.
4. Browsers other than Safari on Apple devices are outside V1
   ([section 3](03-system-context.md)); a WASM backend is the natural runtime
   for them and is not scheduled.

### 30.11.3 Backend contract if the spike passes

```text
Legend: --> typed bounded message; [ ] component; ( ) candidate WASM backend.

R1:        [background] --text batch--> [handler: tokenize, classify, policy]

Candidate: [background + (WASM backend: tokenize, classify)]
                 |  observations: probabilities and tuple digest
                 v
           [handler: validate, apply policy]
```

- **One interface, two implementations.** The native `InferencePort` (30.2)
  stays the authority for the active tuple. A TypeScript `ClassificationBackend`
  mirrors it: a batch in, one observation per item out, with the fields of
  `ClassificationObservation` (section 9). Its message schema lives in
  `shared/contracts` with golden fixtures that Swift and TypeScript both
  round-trip (CON-01). The handler rejects observations whose tuple digest is
  not the active tuple's, whose count differs from the batch, or whose
  probabilities are not finite (REQ-MODEL-ATOMIC).
- **No decisions in TypeScript.** The backend returns probabilities. Policy,
  presentation commands and the cache key stay in Swift (section 4).
- **UI and DOM stay apart.** The backend is its own TypeScript project built
  without the DOM library, in `features/content-filtering/ts`. It may not import
  a site plugin or any DOM type, and `platform/web-extension` only composes it
  (DEP-01).
- **Hosting.** An extension page or the background script, with a dedicated
  Worker only if S8 shows the Worker outlives the background page. Never a
  content script (W6).
- **Runtime.** ONNX Runtime Web, `wasm` provider only, pinned to an exact
  version, with a minimal build and an ORT-format model (its documentation
  says a minimal build needs ORT format and that the format lowers binary
  size, start-up time and peak memory **[verified]**). One thread, no proxy
  worker unless S1 shows `crossOriginIsolated` (W7). All `.wasm` and glue files
  are bundled in the signed extension, loaded through `wasmPaths` from the same
  build as the JavaScript, and never downloaded (section 6).
- **Fallback.** A backend load or batch failure falls back to the native path
  for the same tuple, then pauses, and fails open (30.6).

| Setting | `ios-encoder` | `macos-decision` |
|---|---|---|
| WASM backend | Candidate; adoption by 30.11.4 only | Not applicable (W9) |
| Artifact | An ORT-format file exported from the same trained student as the Core ML file, one tuple, a new `format` value in the release schema (CON-02, protected path) | None |
| Tokenizer | The same `tokenizer.json` bytes as the Core ML tuple; identical token IDs (BUDGET-01) | llama.cpp's own tokenizer, unchanged |
| Envelope | Sequence 128 and batch 1 or 8, the Core ML shapes; others need a PERF-01 run | None |
| Memory cap | A separate cap for the extension's JavaScript process, set by S2 and `null` until then, so a release build fails (29.8) | None |

Adoption needs these protected changes, each with a maintainer unblock
(POL-01), because the design as written forbids them: an exception to PERF-08
for the WASM runtime's copy of the weights, a ledger section and cap for the
JavaScript process, and a new artifact cap decision. The last is needed because
the Core ML file (29.5 MB) stays as the Mac fallback and the 32 MB cap covers
every format the profile ships (29.3), so a second 29.5 MB file does not fit.

**Migration steps if adopted**, in `et/unpolar/unpolar` only (the shared
`bajor/skills` and `bajor/buildkite-pipelines` repositories need no change):

1. Accept ADR-0032 for adoption and set `wasm_backend.adopted` with its record.
2. Add the `format` value to the release schema and its CON-02 fixtures.
3. `local-training derive` exports the ORT file and `check` runs S5 on it.
4. Add the `ClassificationBackend` contract and fixtures to `shared/contracts`.
5. Add the TypeScript backend module and its `modules.yaml` entry.
6. Add the manifest CSP key and the bundled files; unblock WASM-01.
7. Teach the handler to validate and accept observations.
8. Add the ledger section, the caps and the budgets; run S1 to S8 on devices.

### 30.11.4 The adoption spike (mandatory before any WASM code)

**[design choice]** No WASM dependency is installed and no WASM benchmark is
run until the owner schedules this spike. It uses the 29.8 protocol on the three
floor devices in real Safari: a fresh process per case, 3 consecutive
completions per device, the same artifact lineage, the same fixture corpus, and
a native Core ML CPU baseline measured in the same run. It records device, OS
build, runtime and tokenizer digests in `docs/measurements/`.

| Row | Measured | Fails when |
|---|---|---|
| S1 Load path | Instantiation from an extension page and from a Worker on the pinned OS builds; the exact CSP string and how the `.wasm` file is served | It fails on any device or needs a CSP source other than `'self' 'wasm-unsafe-eval'`. A failure ends the spike |
| S2 Memory | Footprint of the extension's JavaScript process after load, at peak in a batch of 8, after 5 minutes idle and after a background unload, with the handler's footprint in the same case. **[assumption]** Instruments can read that process on an attached device; if not, S2 is blocked and the spike cannot pass | Any termination; the process footprint is above the cap proposed by the spike and confirmed by the owner; the sum of both processes is above the native baseline by more than `max_regression_pct` |
| S3 Latency | p50 and p95 for batch 1 and 8 at 128 tokens, tokenizer included, warm; and end to end from the background to the presentation command, including the observation message to the handler | Above the device's latency budget in `perf/budgets.yaml`, or above the baseline by more than `max_regression_pct` |
| S4 Startup | First batch after a background unload, first batch after Safari starts, and background restarts per minute in a PERF-02 scroll session | Above the baseline by more than `max_regression_pct`, or a lost batch |
| S5 Output parity | Token IDs and category outputs against the Core ML CPU baseline on the same inputs, using the BUDGET-01 fixtures (Polish diacritics, emoji, `[URL]` placeholders, special-token strings; 20.3) and the MODEL-05 comparison | Any token ID differs, any output is not finite, or the maximum absolute difference exceeds MODEL-05's 0.01. A larger difference means a different quantization, which needs its own derivation record (8.10 rule 3), not a looser tolerance |
| S6 Energy and responsiveness | Power Profiler A/B and frame gaps in the scroll session with each backend (29.7) | Above the baseline by more than `max_regression_pct` |
| S7 Size | Bytes of runtime, `.wasm`, glue and ORT-format model | Over the extension script cap (PERF-04) or over the artifact cap together with the Core ML file (29.3) |
| S8 Lifetime | Instance and model state after hidden, locked and background states; whether a Worker outlives the background page | Reported without a pass rule; it informs S4 and the hosting choice |

S5 compares one set of weights across two runtimes. It is not a model
evaluation or a comparison of models (ADR-0029), and the spike adds no quality
benchmark.

**Decision rule.** WASM is adopted for `ios-encoder` only when every row passes
and at least one row shows WASM better than the native baseline by more than
the run-to-run spread, and the owner names that row as the reason. The owner
sets `max_regression_pct` and the JavaScript-process cap from the record
(BUDGET-03 applies the same rule: no number without a record). Otherwise the
record states the rejection, ADR-0032 becomes Rejected, and `wasm_backend.adopted`
stays false.

### 30.11.5 iOS tokenizer measurement (R1, independent of WASM)

Before the iOS model ships, measure the chosen Swift tokenizer in the handler
on the floor devices: footprint after load and at peak, load time and
throughput on the fixture corpus. Then:

1. Compare token IDs with the training framework's tokenizer on the
   BUDGET-01 fixtures.
2. Show with a network-observation test that the `Hub` module makes no
   request ([section 3](03-system-context.md) acceptance, REQ-LOCAL-INFERENCE).
3. Review the dependency tree and licenses of the candidate (swift-transformers
   first) against the commercial-use register and the dependency rule of
   [section 12](12-technology-decisions.md).
4. Replace the 5 MB estimate in the ledger by the measurement (PERF-03).

If the candidate fails, the fallback is a Swift Unigram tokenizer for the
trimmed vocabulary that passes the same fixtures, after the written comparison
that section 12 requires.
