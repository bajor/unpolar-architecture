---
type: Architecture View
status: Proposed
---
# 30. Where inference runs

**[design choice, pending Phase 0]** On iPhone, iPad and Mac, live
classification runs inside the Safari native app extension process with one
small "student" model distilled from `basal-2.0-max`. The containing app never
serves live inference. It prepares the model ahead of time and holds settings.
The basal models themselves run only on user-controlled hardware as teacher and
evaluator. Decision record: [ADR-0022](adr/0022-inference-placement.md).

## 30.1 Facts that decide it

| Fact | Evidence | Consequence |
|---|---|---|
| `basal-2.0-mini` is a 1.5B-parameter decoder model; smallest published file 1.1 GB (GGUF Q5_K_M), MLX 8-bit 1.7 GB, 93 ms per decision on an unnamed Mac | **[verified]** [model card](https://huggingface.co/Remek/basal-2.0-mini), [repository](https://github.com/rkinas/basal) | Cannot fit an extension process on iPhone; the previous on-device choice is not deployable there |
| The Safari extension native handler on iOS had a 6 MB limit in iOS 15.0, raised to 80 MB in iOS 15.1 | **[verified, 2021]** Apple Frameworks Engineer in [Apple Developer Forums](https://developer.apple.com/forums/thread/687642); no current official figure | The real ceiling on iOS 27 must be measured, not assumed |
| Each extension point defines its own memory limit, which overrides the increased-memory-limit entitlement | **[forum report]** [Apple Developer Forums](https://developer.apple.com/forums/thread/779756) | Do not plan on the entitlement; test it once in Phase 0 |
| On iOS the containing app is usually not running while its extension runs, and an extension has no direct channel to it | **[verified]** [App Extension Programming Guide](https://developer.apple.com/library/archive/documentation/General/Conceptual/ExtensibilityPG/ExtensionOverview.html) | The containing app cannot be an inference server on iPhone or iPad |
| iOS Safari extension backgrounds are non-persistent | **[verified]** [Apple](https://developer.apple.com/documentation/safariservices/optimizing-your-web-extension-for-safari) | JavaScript in the background cannot keep a model warm |
| Foundation Models works from a Safari extension, but "rate limiting applies when your device is on battery AND when your process is running in the background. Safari extensions run in the background." | **[verified]** Apple Frameworks Engineer, [Apple Developer Forums](https://developer.apple.com/forums/thread/789788); shipping example [Sumari](https://github.com/anthimewillmann/Sumari) | Per-item classification while scrolling on battery would be throttled |
| Custom model providers for Foundation Models (WWDC26) are Swift packages whose executor runs inside the calling session | **[verified]** [WWDC26 session 339](https://developer.apple.com/videos/play/wwdc2026/339/) | No cross-process model sharing through Foundation Models |
| Core AI (OS 27) succeeds Core ML for neural networks: Neural Engine, ahead-of-time compilation, hardware specialization cached and shareable across an app group | **[verified, secondary]** [InfoQ](https://www.infoq.com/news/2026/06/apple-core-ai-wwdc/), [WWDC26 session 241](https://developer.apple.com/videos/play/wwdc2026/241/) | The containing app can pay the first-run specialization cost once for the extension |
| Small transformers run efficiently on the Neural Engine when built for it (DistilBERT case study) | **[verified]** [Apple ML Research](https://machinelearning.apple.com/research/neural-engine-transformers) | A distilled encoder is the realistic device model |
| WASM and WebGPU backends of onnxruntime-web fail inside extension service workers; iOS Safari extension service workers are reported killed after 30 to 45 s | **[forum reports]** [onnxruntime #20876](https://github.com/microsoft/onnxruntime/issues/20876), [Apple Developer Forums](https://developer.apple.com/forums/thread/758346) | JavaScript inference in the extension is unreliable |
| On macOS, launchd agents can publish named XPC endpoints, and sandboxed clients can reach Mach services prefixed with their app group | **[forum, Apple DTS answers]** [thread](https://developer.apple.com/forums/thread/703702) | A Mac helper process is possible if ever needed |

## 30.2 Options

| Option | iPhone and iPad | Mac | Verdict |
|---|---|---|---|
| A. Containing app (or its helper) runs inference; extension calls it | Not possible: app suspended, no extension-to-app channel; keeping it alive with unrelated background modes would violate App Review guideline 2.5.4 | Possible: login-item agent with an XPC Mach service in the app group | Rejected for iOS. Mac fallback only if Phase 0 shows frequent handler cold loads |
| B. Apple system model (Foundation Models) from the extension | Throttled on battery in Safari extensions; Apple Intelligence devices only and user-enabled; LLM cost per item; custom adapters need an entitlement and break when the system model updates; conflicts with the basal model choice | Same, without the battery throttle on power | Rejected as primary. Revisit if Apple adds an extension budget |
| C. JavaScript, WASM or WebGPU in the extension | Background killed; WASM/WebGPU unreliable in workers; content-script inference copies the model into every tab and competes with page rendering; no Neural Engine | Same constraints in Safari | Rejected as primary. Phase 0 fallback only if D fails |
| D. Small student model in the native extension handler, prepared by the containing app | Fits if the student stays under the measured ceiling; Neural Engine through Core ML or Core AI | Same code path | **Selected, pending Phase 0** |
| E. Run `basal-2.0-mini` itself on the device | 1.1 GB minimum: does not fit | Only in a helper process (option A) | Rejected: two model behaviors across devices, two evaluations |

## 30.3 Selected design

```text
Legend: --> message or call; [ ] process; ( ) file in the App Group container.

[content script]  extracts bounded text of visible items
      |
      v
[background script, non-persistent]  batches items, one message per batch
      |  browser.runtime.sendNativeMessage
      v
[native extension handler]  loads model lazily, classifies batch, applies
      |                     pure policy, returns presentation commands
      v
(prepared student model + calibration + settings revision)
      ^
      |  verify, compile/specialize, self-check, write once
[containing app]  never on the live path
```

1. Content script extracts bounded text for visible items only. Background
   script batches them (item and byte caps in `perf/budgets.yaml`) and sends one
   native message per batch, which cuts process wake-ups and energy.
2. The handler loads the prepared model on first use, keeps it and a
   memory-only result cache while the process lives, and unloads on a memory
   warning. It applies the Swift domain policy and returns generation-bound
   presentation commands (section 7).
3. The containing app runs only when the user opens it or a model changes: it
   verifies the model tuple, compiles or specializes it into the App Group
   container, runs the first-run self-check (section 29.7), and owns settings,
   capture review and export.
4. One model and one runtime on all three platforms: one evaluation, one budget
   file, one code path. Mac-only helpers are not built unless measured need.

## 30.4 The student model

- Architecture: a small multilingual encoder with one head per supplied
  dimension, vocabulary pruned to the supported languages, quantized or
  palettized for the Neural Engine. Size target: peak handler footprint at most
  a protected fraction of the measured ceiling (set in `perf/budgets.yaml`).
- Training: `basal-2.0-max` labels a licensed corpus (section 8.4); the student
  learns those labels and is calibrated on held-out data. Quality is judged
  against the independent benchmark, not against the teacher alone (ML-01).
- Personal adaptation (R3): the teacher labels the user's collected examples
  against their confirmed criteria; only the student's heads or a small adapter
  are retrained. The artifact is the same validated tuple (section 7).
- Runtime: Core ML is the default because it is mature for small encoders;
  Core AI is measured in Phase 0 for its app-group specialization cache. One of
  them is chosen; not both.

**[decision needed]** REQ-MODEL-CHOICE promises "stock basal without additional
unpolar fine-tuning" as a starting model. Stock basal cannot run on iPhone.
Proposed meaning: "stock" is the student distilled only from stock
`basal-2.0-max` judgments; "dataset-tuned" is the student distilled from
`basal-2.0-max` fine-tuned on approved open datasets. The requirement text in
section 2 is unchanged until the product owner decides.

## 30.5 Phase 0 measurements for this decision

1. The real memory ceiling of the native handler on iOS 27, iPadOS 27 and
   macOS 27: allocate in steps until termination, record `phys_footprint` and
   the jetsam report. Check once whether the increased-memory-limit entitlement
   on the extension changes it.
2. Handler process lifetime between messages, and cold-load time of the
   prepared student, on floor and current devices.
3. For each student candidate: file size, peak memory, per-batch latency,
   CPU and energy on the Neural Engine; Core ML versus Core AI.
4. Student quality against the frozen benchmark and agreement with the teacher,
   per slice.
5. Foundation Models on one device, as the rejected baseline: time until
   rate limiting on battery inside the Safari extension, and latency per batch.

If no student meets both the quality thresholds and the memory ceiling, stop:
re-evaluate option C or a narrower supported task before feature work.

**Acceptance:** the measured ceiling, lifetime and student results are recorded
in `perf/budgets.yaml` and ADR-0022; the selected student passes ML-01 and
PERF-01 on the floor iPhone; the containing app is absent from the live
classification path in every smoke journey.
