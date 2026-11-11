---
type: Architecture View
status: Proposed
---
# 30. Inference profiles: which model runs where

**[design choice, pending measurement]** Inference runs inside the Safari native
extension handler on every platform, through one shared interface, with two
platform profiles: a compact encoder on iPhone and iPad, and a small basal
decision model on Mac. Neither model has been loaded in the handler yet; every
memory and latency figure below for them is an estimate until PERF-01 measures
it. Caps and budgets: [section 29.3](29-device-performance.md#293-budgets-and-hard-caps).
Research record with all candidates and sources:
[2026-11-11 research](research/2026-11-11-local-inference-profiles.md).
Decision records: [ADR-0022](adr/0022-inference-placement.md),
[ADR-0023](adr/0023-device-coverage-and-model-caps.md).

## 30.1 Facts that decide it

| Fact | Evidence | Consequence |
|---|---|---|
| The handler held 187.1 MB on iPhone Air and iPad Air M3 before replacement; at least 2,152 MB on a 16 GiB Mac | **[measured]** [M-2026-11-10](measurements/2026-11-10-extension-memory-probe/index.md) | iOS needs a model in the tens of MB; Mac can hold a sub-1 GB model |
| iOS 27 restricts background Neural Engine access "similar to GPU usage restrictions" and attributes Neural Engine memory to the app process | **[verified]** [iOS 27 release notes](https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27-release-notes) | The iOS model must meet its budget on CPU alone; Neural Engine use is a bonus if measured available |
| "Safari extensions run in the background" (Apple engineer, about Foundation Models rate limits) | **[verified]** [Apple Developer Forums](https://developer.apple.com/forums/thread/789788) | Background restrictions likely apply to the handler; measure |
| On iOS the containing app is usually not running while its extension runs, and the extension cannot call it | **[verified]** [App Extension Programming Guide](https://developer.apple.com/library/archive/documentation/General/Conceptual/ExtensibilityPG/ExtensionOverview.html) | No app-hosted inference on iOS |
| Clean file-backed pages are not in `phys_footprint`; IOKit (GPU, Neural Engine) mappings are | **[verified]** [xnu task.c](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/task.c) | Memory-mapped weights on CPU are cheaper than weights copied to accelerators |
| Smallest basal file: `basal-omni-pico` Q8_0 GGUF, 811,843,104 bytes, Apache-2.0, base Qwen3.5-0.8B, Polish and English. `basal-2.0-mini` Q5_K_M is 1,168.1 MB | **[verified]** [pico GGUF files](https://huggingface.co/Remek/basal-omni-pico-GGUF/tree/main), [pico card](https://huggingface.co/Remek/basal-omni-pico) | No basal model fits iOS; pico fits the Mac artifact cap |
| Basal decision API takes free-text criteria per call, one forward pass per prompt, typed answers (`choice`, `noul`, `score`, `multi`) | **[verified]** [basal README at 6c1bba6](https://github.com/rkinas/basal/blob/6c1bba625bd7df46ef193cb779bc5ba959a8bb10/README.md) | Zero-shot user criteria are possible on Mac |
| No Polish-capable generative model fits the iOS cap; SmolLM2-135M is English only | **[verified]** model cards in the research record | iOS uses an encoder, not an LLM |
| Fine-tuned small encoders beat zero-shot LLMs on these classification tasks | **[verified]** [Zhu 2024](https://arxiv.org/abs/2406.08660), [Ziems 2023](https://arxiv.org/abs/2305.03514) | The encoder is a quality choice, not only a size choice |

## 30.2 Shared design

```text
Legend: --> call or message; [ ] component; { } platform-specific part.

[content script] --> [background: visible-first batching, max 8 items]
                          |  sendNativeMessage (bounded batch)
                          v
               [native handler: InferencePort]
                          |
            +-------------+--------------+
            v                            v
 {iOS: encoder runtime}        {macOS: decision runtime,
  Core ML, CPU-first}           encoder as fallback}
            |                            |
            +-------------+--------------+
                          v
       [ClassificationObservation per item] --> [pure Swift policy]
                          |
                          v
       [generation-bound presentation commands] --> [content script]
```

- **One interface.** `InferencePort.classify(batch, criteria) -> [ClassificationObservation]`
  ([section 7](07-module-catalog-contracts.md)). Policy, presentation,
  caching, capture and the JavaScript side are identical on both platforms.
- **Profile manifest.** Each model artifact carries a manifest: `profile`
  (`ios-encoder` or `macos-decision`), capabilities (`fixed_dimensions`,
  `zero_shot_criteria`, `category_heads`, `prototypes`), artifact bytes and
  digest, declared resident bytes, tokenizer, runtime, calibration, maximum
  tokens and batch. `ArtifactValidation` rejects a manifest whose bytes exceed
  the profile cap (MODEL-03) or whose profile does not match the platform.
- **Profile selection** happens at runtime from capability and measurement,
  not from a device list: iOS always uses `ios-encoder`; macOS uses
  `macos-decision` when it loads within the memory guard and passes the
  first-run latency self-check, and otherwise the same `ios-encoder` artifact.
- **Preparation** happens in the containing app when it runs: verify digests,
  compile or specialize, write to the App Group container, run the self-check.
  The handler only loads prepared artifacts.

## 30.3 iOS and iPadOS profile: `ios-encoder`

| Item | Recommendation |
|---|---|
| Backbone | `intfloat/multilingual-e5-small` (MIT, 117,654,272 parameters, Polish listed) **[verified]** [card](https://huggingface.co/intfloat/multilingual-e5-small); compare the `sdadas/mmlw-e5-small` initialization (Apache-2.0) for Polish |
| Size reduction | Vocabulary trimmed to about 40k Polish and English tokens (about 37M parameters); int8 transformer, 4-bit embedding table; about 29 MB **[estimate]** |
| Outputs | Six-dimension multi-label head, pooled embedding for custom categories (30.5) |
| Runtime | Core ML `mlprogram`, fixed shapes for 64, 128 and 256 tokens. Core AI only after the deployment target reaches 27 (it requires 27; its App Group specialization cache is documented **[verified]** [Core AI caching](https://developer.apple.com/documentation/coreai/managing-model-specialization-and-caching)) |
| Compute | Configure `.cpuAndNeuralEngine`, but the latency budget must pass on CPU only because of the iOS 27 background restriction |
| Inputs | 128 tokens per item by default, 256 maximum; batch of at most 8 |
| Memory estimate | About 90 MB peak if weights count once, about 119 MB if a Neural Engine copy also counts **[estimate]**; cap 130 MB |
| Latency estimate | CPU only, A13: roughly 80 to 240 ms per 256-token item; 128 tokens about a quarter of that **[estimate]** |
| Fallback inside the profile | Same artifact on CPU, batch 1, 64 or 128 tokens; then a 6-layer truncated variant (about 21 MB) if Phase 0 shows CPU latency is over budget |

Rejected for iOS: generative LMs (no Polish-capable model fits; label-token
logits from tiny LMs score poorly), HerBERT and Polish-only RoBERTa (no
English, about 124 MB int8), xlm-roberta-base (about 117 MB even trimmed),
Gemma 3 270M (needs trimming; Gemma Terms restrict derivatives), Foundation
Models (no Polish, Apple Intelligence devices only, rate-limited in Safari
extensions), JavaScript inference (non-persistent background).

## 30.4 macOS profile: `macos-decision`

| Item | Recommendation |
|---|---|
| Model | `Remek/basal-omni-pico-GGUF`, file `basal-omni-pico-Q8_0.gguf`, 811,843,104 bytes, pinned by revision and SHA-256 **[verified]** |
| Why pico, not `basal-2.0-mini` | Only basal file under the 900 MB artifact cap; Werdykt 65.96% versus 61.84%; the only variant basal's fine-tuning guide tested on a Mac ([FINETUNE.md](https://github.com/rkinas/basal/blob/6c1bba625bd7df46ef193cb779bc5ba959a8bb10/docs/FINETUNE.md)). Trade-off: worse calibration (ECE 0.138 versus 0.035), so refit calibration on unpolar data |
| Runtime | llama.cpp XCFramework at a pinned build: Metal on Apple silicon, CPU on Intel. A Swift implementation of basal's prompt contract (FORMAT2), checked against its published test vectors, including the escaping that stops page text forging chat turns |
| Settings | `n_ctx` 2,048 (never the model maximum), outputs reserved for at most 8 sequences, short Metal residency keep-alive (about 30 s) |
| Prompting | Six built-in dimensions as `noul` or `score` questions; the rubric goes in a cached state prefix shared across items; custom criteria add one question each (about 105 tokens) |
| Cascade | The `ios-encoder` artifact screens every item first (both resident, both in the ledger); pico evaluates only items the encoder flags or cannot decide, and custom criteria. Keeps Mac energy close to iOS for ordinary browsing |
| Memory estimate | 1,020 to 1,380 MB peak at `n_ctx` 2,048 **[estimate]**; the upper end exceeds the 1,200 MB cap, so PERF-01 decides; mitigation is a smaller `n_ctx` and fewer sequences |
| Latency estimate | 0.5 to 1.5 s per comment on a MacBook Air M4; 3 to 9 s on Intel CPUs **[estimate]** |
| Process | The handler, model loaded lazily and kept while the process lives. An `SMAppService` login item reached over XPC is the fallback only if handler measurements fail; it needs user consent under App Review 2.4.5 |
| Fallback | `ios-encoder` on Mac through Core ML: on Intel when pico misses the latency budget, on 8 GB Macs under memory pressure, on load failure |

Rejected for Mac: `basal-2.0-mini` Q5_K_M (1,168.1 MB, over the artifact cap),
basal 4.5B (5 GB; its Bielik base was initialized from Qwen2.5-3B, whose
license is non-commercial: legal question), MLX (Apple silicon only, wires
weights that cannot be swapped on 8 GB Macs), general LLMs not trained on the
decision format (accuracy and calibration unknown), Llama 3.2 (Polish not
supported; naming and notice obligations).

## 30.5 Custom categories

| Kind of category | iOS and iPadOS | macOS |
|---|---|---|
| Topical (a person, sports, a brand) | Supported: embedding prototypes from the user's description and 8 to 16 examples (about 1.5 KB each), threshold calibrated with negatives | Supported, higher quality through pico |
| Combinations of built-in dimensions | Supported | Supported |
| New subjective rhetoric ("condescending") | Not zero-shot. Only as a tiny head (about 3 KB) trained on a Mac or self-hosted teacher and synced, bound to the encoder version hash | Supported zero-shot through pico with abstention and a short calibration step |

A category aimed at one political side is a topic filter, and the UI labels it
that way so rhetoric labels stay neutral. Synced heads are user data: they
follow the consent rules of section 9.

## 30.6 Fallback behavior

| Condition | Behavior |
|---|---|
| Model missing, invalid, over the cap or wrong profile | Never loaded; nothing dimmed; status explains why |
| Not enough memory before load (29.9) | Skip ML for the request; fail open |
| Memory warning or footprint near the cap | Drop caches, then unload the model |
| Latency over budget | Step down tokens, batch and compute unit, then pause |
| Neural Engine or GPU unavailable | Same artifact on CPU |
| Mac decision model fails or is too slow | `ios-encoder` on Mac; custom categories only through synced heads |
| Handler terminated | Next message reloads the prepared model; repeated terminations within a minute pause ML until the next page load |

## 30.7 Fitness for the task

- unpolar detects rhetoric, not truth: propaganda techniques "can be judged
  intrinsically, without the need to retrieve supporting information"
  ([Da San Martino 2020](https://arxiv.org/abs/2009.02696)). Techniques that
  need outside knowledge (cherry picking, quote mining) are out of scope.
- Of the six supplied dimensions, us-vs-them, dehumanization and fearmongering
  map to established constructs and datasets. Rage bait, spam and promotion do
  not, and no Polish data was found for them. **[decision needed]** Ship the
  three grounded dimensions on by default in R1 and the other three as
  experimental and off by default until evaluated.
- The main documented false positives are quotation and counter-speech (for
  example 15.6% and 18.4% correct for a commercial classifier on counter-speech
  tests ([HateCheck](https://aclanthology.org/2021.acl-long.4/))), satire, news
  reports about violence, and identity-term bias. Mitigations: abstention,
  calibration, genre and quote features, and the functional suites in
  [section 8.9](08-ml-architecture.md#89-evaluation-plan).
- Personal preference stays separate from rhetoric labels: minus clicks never
  train the shared model (section 8.8).

## 30.8 Fine-tuning and licenses

- iOS: train only heads on frozen or lightly tuned encoder features; small,
  fast and syncable.
- Mac: pico LoRA is possible with basal's tooling (Python, Apple silicon,
  16 GB or more, at least 500 training and 300 held-out decisions per question
  type, calibration refit afterwards); not a shipped in-app feature in R1.
- Licenses: e5-small MIT, mmlw-e5-small Apache-2.0, pico and basal 2.0 mini
  Apache-2.0 (add Qwen attribution for pico; basal's NOTICE does not list it).
  Dataset licenses limit training: see the research record; SemEval data is
  research-only and MIPD is CC BY-NC-ND.

## 30.9 Measurements and decisions still needed

1. Probe v2 on iPhone, iPad and Mac: log `limit_bytes_remaining`,
   `ledger_phys_footprint_peak` and the neural ledger fields, 64 KiB steps near
   the boundary, console capture of the kill reason; add a lowest-RAM iPhone,
   a 9th-generation iPad, an 8 GB Mac and an Intel Mac.
2. Load each recommended model in the handler: load increment, peak, latency at
   64, 128 and 256 tokens, compute unit used, relaunches per minute.
3. Quality on the evaluation plan (section 8.9), including after quantization
   and vocabulary trimming, and pico's Swift readouts against `basal-serve`.
4. Decide: R1 dimensions on by default (30.7); meaning of "stock basal" per
   platform (section 2); whether synced category heads are in R2.

**Acceptance:** each profile's model passes MODEL-01 to MODEL-03 and PERF-01 on
the lowest-RAM device of its platform, meets the evaluation thresholds in
section 8.9, and falls back as in 30.6 in a forced-failure test.
