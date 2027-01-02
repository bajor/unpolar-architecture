---
type: Plan
status: Proposed
---
# 34. Inference optimization program

**[user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
After R1, the project's primary mission toward the June 2027 Data Science
Summit (DSS) talk (*"A decision model inside a Safari extension on iPad, within
the 124 MiB limit, with every optimization measured"*) is to understand local
decision inference on **iOS/iPadOS and macOS** and make it faster and leaner
inside the device limits, with every optimization decided by physical Apple
device measurement.

This section owns the program: the limits, the metrics, the baselines, the
rules for every experiment, the `homelab` vs Apple testing split, the initial
leads, and the open Rust-vs-`llama.cpp` decision gate (`R3-DEC-01`).
- **R2 (Performance research — reports only, zero product or engine code
  changes):** runs `O01`–`O04`, `O13` (measurement/diagnostic only), `R2-01`
  (`open-source-inference-engines` review), and `R2-02` (final ranked report
  and Rust recommendation, `owner_gate: true`).
- **R3 (Decision and optimizations):** opens with `R3-DEC-01` (`owner_gate:
  true`, deciding from `R2-02` whether to write a Rust engine or optimize
  `llama.cpp` with upstreamable patches, recorded in an ADR; rescinding
  `ADR-0075`'s pre-committed Rust decision) and `R3-DEC-02` (reconciling the
  backlog for the chosen branch). Existing `ENG-*` and engine `FV-01`..`FV-03`
  cards stay `Deferred` without content edits behind `R3-DEC-02`. Next run the
  R2-ranked optimization experiments (`O05`–`O08`, `O10`, `O11`, `O12a`–`O12d`,
  `O12`, `O14`, `O15`).

The experiment cards live in the
[optimization backlog](optimization-delivery/README.md) and
[post-R1 backlog](r2-delivery/README.md). The weekly plan is published at
<https://bajor.github.io/unpolar-performance/plan.html>, and the measured
trajectory at <https://bajor.github.io/unpolar-performance/postep.html>.

## 34.1 The workload and the limits

One call decides one item: the runtime decodes the template, the system
message and the item's text (the state) once, continues one question from a
copy of that sequence, and reads the option codes' logits at the last
position; nothing is generated
([section 30.5](30-inference-placement.md#305-filters-at-inference)). iPhone
and iPad ask up to three questions per item, the Mac up to nine
([ADR-0045](adr/0045-one-filter-per-domain.md),
[ADR-0066](adr/0066-three-ios-nine-macos-questions.md)). So the primary work to
speed up is a batch-1 prefill of a few hundred tokens through `pico-t`'s 24
layers (18 Gated DeltaNet, 6 attention) on the `floor-mobile` CPU, alongside
`basal-omni-pico` on `floor-mac` Metal.

Every experiment works inside these limits. Breaking one makes the change
unadoptable, whatever it gains; changing a limit is the owner's decision.

| Limit | Value | Owner | What it rules out |
|---|---|---|---|
| Peak handler footprint, iOS | 124 MiB (`< 115 MiB` real-load gate `078p`), under the kernel's 180.00 MiB ([ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)) | [29.3](29-device-performance.md#293-budgets-and-hard-caps), PERF-01 | Any saving of time paid for with memory the margin does not hold |
| Model artifact, iOS | 572 MiB | 29.3, MODEL-01 to 03 | A larger vocabulary or model |
| Numerical drift | Every fixture probability within 0.01 of the stock engine (or PyTorch/CPU reference for non-BLAS Q8_0 kernels per M-2026-12-09) on the same device, gate decisions unchanged except within 0.01 of a threshold | MODEL-05 | Arithmetic that moves readouts further |
| Weights | `Q8_0` baseline, or late-R1 single-step BF16-derived `Q4_K_M` (fallback `Q5_K_M`) once qualified by `071b`/`071e` ([ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)); always mapped read-only, never repacked or copied at runtime | PERF-08, MODEL-04 | Unqualified lower-bit quantization, runtime repacked layouts |
| Compute on iPhone and iPad | CPU only: Metal is not linked | [30.2](30-inference-placement.md#302-shared-design), PERF-08 | GPU kernels on iOS; the Neural Engine only through R3 post-optimization Core ML adapter [ANE-01](r2-delivery/tasks/ANE-01-coreml-ane-mlstate-backend.md), if it qualifies |
| Sequences | One per decode, `n_seq_max` 2 | PERF-08 | Batching items or questions into one decode |
| Context, iOS | `n_ctx` 1,024 | [30.3](30-inference-placement.md#303-ios-and-ipados-profile-ios-decision) | Longer states without memory to pay for them |
| Prompts | Never shortened for speed | REQ-RUNTIME-PROMPTS | Cutting the state or the question |
| Devices | Every admitted Apple device: iPhone 15 Pro class and later, M1 and later iPads and Macs | REQ-DEVICE-FLOOR | A CPU instruction that some admitted device lacks, unless chosen at run time |
| Process | The Safari extension handler: static linking, no environment variables, killed at the limit | [30.6](30-inference-placement.md#306-lifecycle-fallback-and-recovery) | Tuning through environment variables, helper processes |

## 34.2 Metrics

**[design choice]** Every experiment records the same metrics, so steps can be
compared and charted.

| ID | Metric | Unit | How |
|---|---|---|---|
| M1 | Item latency, p50 and p95, 1 and 3 questions on `floor-mobile` (1, 3 and 9 on `floor-mac`, [ADR-0066](adr/0066-three-ios-nine-macos-questions.md)), state at 256 tokens and at the state window | ms | Engine benchmark of [section 29.7](29-device-performance.md#297-metrics-and-benchmarks): three fresh processes, then a warm loop |
| M2 | Peak footprint and headroom (`cap_headroom_mib = cap_mib - peak_mib`, `jetsam_headroom_mib = kernel_limit_mib - peak_mib`) plus major page faults (`ru_majflt`) | MiB, count | Kernel `ledger_phys_footprint_peak` (highest of three fresh processes, 29.8) and `getrusage`/`task_events_info.pageins` |
| M3 | Largest probability difference from the stock engine on the same device (or PyTorch/CPU reference for non-BLAS Q8_0 kernels per M-2026-12-09), and changed gate decisions | absolute | `MODEL-05` fixtures through `decisions check` |
| M4 | State prefill rate and per-question cost `c` | tokens/s, ms | From M1 at several state lengths, with the cost model of [30.5](30-inference-placement.md#305-filters-at-inference) item 10 |
| M5 | Energy and thermal state of a sustained run | battery points per hour / Power Profiler + `powerlog` | `floor-mac`: 2,100 s (35-min) `caffeinate -dimsu` + unprivileged `IOPSCopyPowerSourcesInfo` 1% steps + Power Profiler (no `sudo` / `powermetrics`); `floor-mobile`: 300 s saturated-duty capture + human Power Profiler / `powerlog` review (29.7) |
| M6 | Share of item time per operation group (matrix products, dequantization, Gated DeltaNet, attention, norms, threads, other) | % | A profile of one item; explains, never gates |

Each metric has the noise threshold its history records (`HIST-01`, task `069a`).
A difference inside the threshold is "no effect", whichever way it points.

**[user requirement, 2027-01-02 UTC; card [`R2-03`](r2-delivery/tasks/R2-03-plimsoll-library-docs-and-verification-skills.md)]**
In `github.com/bajor/unpolar-inference` (`plimsoll`), R2 card `R2-03`
operationalizes `M1`–`M6` into a machine-validated metrics catalog
(`optimizations/metrics-schema.json`) and a per-optimization subfolder layout
(`optimizations/00-baseline-llamacpp-b12110/`, `optimizations/01-<id>-<slug>/`,
with an auto-generated Table of Contents in `optimizations/README.md` and 5
global multi-metric SVG charts embedded in the root `README.md`):
- **Tracked sub-metrics (6 measured families mapped 1:1 to `M1`–`M6`; exact
  schema field names are authored once in
  [`R2-03`](r2-delivery/tasks/R2-03-plimsoll-library-docs-and-verification-skills.md)
  and `optimizations/metrics-schema.json`):** `M1` item latency/tail + cold
  start, `M2` `phys_footprint` peak/steady + Jetsam headroom + `wired_mib` +
  page faults + hot-path heap allocations + Jetsam kills, `M3` per-trial
  `parity_reference` + `MODEL-05` max/p95 drift + centered option-logit error +
  gate flips + non-finites, `M4` prefill rate + per-question cost + state-copy
  and tokenizer/prompt overhead, `M5` per-item CPU user/sys time + CPU
  utilization ratio + macOS GPU time + battery/Power Profiler energy + thermal
  state/drift, and `M6` phase shares + effective memory bandwidth + artifact
  and binary sizes.
- **Explicitly excluded anti-metrics:** zero `decode tok/s` (`plimsoll`
  generates `0` tokens), zero raw `RSS` as a substitute for `phys_footprint`,
  and zero `homelab` (`x86_64`) latency/memory values plotted inside Apple
  trajectory series.
- **Automated enforcement (`Stage: I`, `.githooks/pre-push` + portable PR CI
  via `make check-docs-all`):** `verify-optimization-metrics` (`OPT-METRICS-01`)
  validates every subfolder's `metrics.json`, arithmetic invariants, and
  anti-metric bans; `verify-optimization-docs` (`DOCS-OPT-01`) scaffolds
  subfolders, renders the 5 global monochrome SVG charts + `README.md` /
  `optimizations/README.md` tables, and enforces 1:1 sync with changed
  measurements and optimization paths; `verify-docs-code-sync` (`DOCS-SYNC-01`)
  enforces bidirectional API/contract parity; and
  `verify-docs-visual-and-clarity` (`DOCS-VISUAL-01`) enforces the deep-dive
  readability standard (constraint/trade-off/headroom depth without walls of
  text) and monochrome *ink-on-paper* SVG visual grammar across all `plimsoll`
  library and optimization docs.

## 34.3 The baseline B0 and today's numbers

**B0 (`B0-078` vs `B0-R1-065a`) [design choice].** The optimization trajectory
has two named baselines:
- **`B0-078`** (engine baseline): card `078`'s qualifying run of production
  `BasalRuntime` on stock `llama.cpp` `b12110` (30.2) in a real Safari
  extension handler on `floor-mobile` and persistent XPC service on
  `floor-mac`, three fresh processes per shape.
- **`B0-R1-065a`** (frozen R1 baseline): the complete physical-device baseline
  of the shipped R1 release (`065`) captured in card
  [065a](r1-delivery/tasks/065a-r1-full-device-performance-baseline-before-r2.md)
  and published in `unpolar-performance` before R2 starts. Every R3 optimization
  milestone (`O05`–`O15`) compares against `B0-R1-065a` (or the last adopted
  state).

Until card `078` and `065a` run, the reference numbers come from
[M-2026-12-09](measurements/2026-12-09-review-measurements/index.md) alongside
the earlier optional `floor-iphone` app-process rows
([M-2026-11-27](measurements/2026-11-27-floor-iphone/index.md)):
- **`floor-ipad` (`iPad Air M3`, `iPad15,3`, `33.4` real Safari handler,
  `pico-t` `Q8_0`, `n_ubatch = 64`, `s256`):**
  - peak footprint: **`107.89 MiB`** (`cap_headroom_mib = 16.11 MiB`,
    `jetsam_headroom_mib = 72.11 MiB`, **[measured]**);
  - post prefill: **`967.08 ms`** (~`967 ms`, **[measured]**);
  - per question: **`192.51 ms`** (`192.5 ms` median, **[measured]**);
  - 3 questions: **`1,544.61 ms`** (~`1,545 ms`, **[computed from measured
    `M-2026-12-09`]**);
  - prefill share for 3 questions: **`~62.6%`** (~`63%`, **[computed]**);
  - initial R2 hypothesis: a `2x` faster prefill (`483.5 ms`) would yield
    **`~1,061 ms`** (~`1,060 ms`, `-31.3%`, **[computed, not measured]**).
- **`floor-mac` (`Mac16,12` M4 Metal `n_gpu_layers = -1`, `u128`, `s256`):**
  **`224.9 MiB`** peak (`cap_headroom_mib = 505.1 MiB` under `730 MiB` XPC
  service cap), **`337.1 ms`** for 3 questions (**[measured]**; `~47 ms`
  marginal per question, `~620–720 ms` for 9 questions **[computed]**).
- Optional `floor-iphone` app-process rows (qualify nothing; binary `MiB` with
  `[historical decimal MB pre-ADR-0072]` in parentheses, **[measured]**):

| Shape on the floor iPhone (`pico-t`, `n_ctx` 1,024) | Item time | Peak (`MiB` / historical `MB`) |
|---|---:|---:|
| State of 256 tokens, 1 question, `n_ubatch` 64 | 1,339 ms | `113.19 MiB` (`118.69 MB`) |
| Same, `n_ubatch` 128 | 1,267 ms | `121.41 MiB` (`127.31 MB`) |
| State of 256 tokens, 10 questions, `n_ubatch` 64 | 3,656 ms | `113.47 MiB` (`118.98 MB`) |
| Same, `n_ubatch` 128 | 3,173 ms | `121.76 MiB` (`127.67 MB`) |
| 10 questions, three fresh processes, `n_ubatch` 64 | 4,170 to 4,400 ms | `113.37–113.42 MiB` (`118.88–118.93 MB`) |

Read with the cost model `item_ms = state_prefill(S) + N × c`
**[computed from those rows]**:

- One more question costs 225 to 270 ms on the iPhone app process; in the real
  Safari handler on `floor-ipad`, [M-2026-12-09](measurements/2026-12-09-review-measurements/index.md)
  measured `192.51 ms`/question and `~47 ms`/question on `floor-mac` Metal.
- `n_ubatch` 128 saves `5.4%` of one item with one question (`1,339` to
  `1,267 ms`, **[computed]**) for `8.2 MiB` of peak.
- A fresh process is about `14%` slower than a warm one, and a sustained
  session settles at `1.30` to `1.37` times the fresh-process time
  ([M-2026-11-27 energy](measurements/2026-11-27-33-8-energy/index.md), **[measured]**).

## 34.4 Rules for every experiment and testing split (`homelab` vs Apple)

### Where we test (`homelab` vs Apple hardware)

**[user requirement, 2027-01-01 UTC; hardware verified via Rex 2027-01-01 UTC]**
- **`homelab` (`linux-opt-host`) hardware:** Ubuntu 22.04.1 LTS (`Linux 6.8.0`
  `x86_64`), **AMD Ryzen 5 2600X** (`6` cores / `12` threads, Zen+,
  `AVX2`/`FMA`/`F16C`/`BMI2` — **no AVX-512, no AVX-VNNI, no ARM `dotprod`/
  `i8mm`/`sme`, no Apple Accelerate/AMX, no Apple Metal**), `31 GiB` RAM,
  NVIDIA GeForce RTX 2060 (`6,144 MiB` VRAM, non-product GPU).
- **Default test host (`homelab`):** correctness, output parity (`MODEL-05`),
  allocation audits, CPU microbenchmarks, and variant comparisons within what
  `x86_64` Linux can observe.
- **Hypothesis, never result:** latency and memory numbers from `homelab` are a
  **hypothesis about iPad/Mac, never an authoritative result**.
- **Apple hardware authority (`floor-mobile` and `floor-mac`):** measure
  baselines (`O01`, `O02`, `O04`, `O13`), winning variants, and every path
  `homelab` cannot check (ARM `dotprod`/`i8mm`/`sme`, Accelerate/AMX, Metal,
  iOS Jetsam `124 MiB` / `< 115 MiB` `078p`) on physical Apple devices
  (`iPhone Air` first, `iPad Air M3` fallback per
  [ADR-0099](adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md),
  plus `MacBook Air M4`). **An optimization is adopted only after physical
  Apple device measurement.**
- **Per-card contract:** every active experiment card (`O*`) explicitly states
  what `homelab` checks and what the Apple device checks.

### Experiment rules

1. **One change.** An experiment changes one thing against B0 or the named
   adopted state, and compares like with like (29.8 rule 5).
2. **Prediction first [guidance].** Before the run, the card's record states
   the predicted M1, M2 and M3 and the observation that would refute the
   hypothesis. A result is read against that prediction, and the gap between
   them is part of the result.
3. **Tightest mobile floor first.** Experiments target `floor-mobile`
   (`iPhone Air` first, `iPad Air M3` fallback per `ADR-0099`; `iPad Air M3`
   `124 MiB` cap is the DSS baseline). Mac Metal rows follow when the change
   reaches its build.
4. **Adoption [design choice].** The owner adopts a change only after physical
   Apple measurement shows M1 or M2 improves beyond its noise threshold, no
   metric regresses beyond its threshold, and M3 stays within `0.01` of the
   stock engine (or PyTorch/CPU FP32 reference for non-BLAS `Q8_0` kernels).
   The adoption is recorded in the experiment's measurement record with the
   owner's name.
5. **One record per experiment.** A dated measurement record in the inference
   repository (33.1 rule 5). Performance reports are published to
   `unpolar-performance` (`PERF-12`), and the progress page lists the step with
   its M1, M2, and M3.
6. **A rejected change keeps its record [guidance].** Why a technique did not
   help is a result worth reporting.

Gates that guard every step: `PERF-11` (physical floor device measurement),
`PERF-08` (envelope), `PERF-03` (ledger), `MODEL-05` (drift `<= 0.01`),
`BUDGET-03` (values cite records), `PERF-12` (reports), and `OPT-01` (R2/R3
catalog traceability and pre-run prediction). If `R3-DEC-01` chooses the Rust
engine, `CLASS-01`, `TCB-01`, `MOD-01`, `BUILD-01`, `FORM-02`, `PERF-13`, and
`OPT-GUARD-01` apply additionally. Rules 2 and 6 are guidance only.

## 34.5 Leads

Facts that seed the R2 research and R3 experiments. Each is a hypothesis until
measured on physical Apple hardware.

1. **Dequantization per micro-batch [verified in pinned `llama.cpp b12110`].**
   The BLAS backend converts the whole `Q8_0` weight matrix to F32 in its work
   buffer before each `cblas_sgemm`, on `std::async` threads
   ([`ggml-blas.cpp` at `b12110`](https://github.com/ggml-org/llama.cpp/blob/b12110/ggml/src/ggml-blas/ggml-blas.cpp)),
   retaining `25.6 MiB` steady between items ([M-2026-12-09](measurements/2026-12-09-review-measurements/index.md), **[measured]**).
   **[assumption]** A direct int8 ARM matrix product or panel dequantization
   could be faster and remove that retained `25.6 MiB` BLAS work buffer.
2. **No ARM target in the iOS build [verified].** The XCFramework script builds
   with `GGML_NATIVE=OFF` and sets no `GGML_CPU_ARM_ARCH`
   ([`build-xcframework.sh` at `b12110`](https://github.com/ggml-org/llama.cpp/blob/b12110/build-xcframework.sh)),
   and `ggml-cpu` compiles its `dotprod`, `i8mm`, and `sme` paths only for a
   target that enables them
   ([`ggml-cpu/CMakeLists.txt` at `b12110`](https://github.com/ggml-org/llama.cpp/blob/b12110/ggml/src/ggml-cpu/CMakeLists.txt)).
   **[assumption]** Some admitted devices lack `i8mm` (an M1 iPad), so any path
   requiring it must be chosen at run time (34.1, devices).
3. **Threads per graph split [from an engine analysis].** Without OpenMP and
   without `llama_attach_threadpool`
   ([`llama.h` at `b12110`](https://github.com/ggml-org/llama.cpp/blob/b12110/include/llama.h)),
   the CPU backend starts its threads for each split of the graph, and the
   BLAS backend starts tasks for each product
   ([CTranslate2, T8](https://github.com/bajor/open-source-inference-engines/blob/main/analyses/opennmt--ctranslate2.md#t8-trwała-pula-wątków-i-równoległe-pętle-z-progiem-ziarna)).
4. **The Gated DeltaNet prefill path [verified default].** `b12110` turns
   `fused_gdn_ch` on by default
   ([`llama-context.cpp` at `b12110`](https://github.com/ggml-org/llama.cpp/blob/b12110/src/llama-context.cpp)),
   and two analyses report that the chunked and sequential paths win on
   different hardware
   ([ChatLLM.cpp, T2](https://github.com/bajor/open-source-inference-engines/blob/main/analyses/foldl--chatllm.cpp.md#t2-chunked-prefill-gated-deltanet-w-qwen35),
   [Crane, T2](https://github.com/bajor/open-source-inference-engines/blob/main/analyses/lucasjinreal--crane.md#t2-chunked-prefill-gated-deltanet-w-formie-ut-i-port-kernela-fla)).
5. **State precision.** The recurrent state is `38.54 MiB` of the iOS ledger in
   F32 and the KV cache `12.00 MiB` (29.4, [ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md), **[measured]**).
   F16 state or 8-bit KV would free memory and move readouts against the tight
   `0.01` `MODEL-05` budget; `O07` (removing the retained `25.6 MiB` BLAS
   buffer) takes priority over `O11` ([ADR-0064](adr/0064-architecture-review-hardening.md)).
6. **Fresh against warm.** A fresh process is about `14%` slower (34.3, **[measured]**);
   R2 `O13` decomposes page faults (`ru_majflt`) and handler lifetime before R3
   tests any warmup/prefetch change.
7. **Up to 9 Mac / 3 iOS questions.** The template, system message, and `State:`
   header are 37 tokens on every item
   ([M-2026-11-24](measurements/2026-11-24-decision-runtime-spike/index.md), **[measured]**);
   prefix reuse fits only on `macos-decision` (`505 MiB` headroom), never on
   `ios-decision` where an extra GDN slot (`+19.27 MiB`) would breach the
   `115 MiB` real-load gate ([ADR-0066](adr/0066-three-ios-nine-macos-questions.md)).

The full open-source technique catalog rated for unpolar lives at
<https://bajor.github.io/open-source-inference-engines/unpolar/> and is
audited systematically in R2 card
[`R2-01`](r2-delivery/tasks/R2-01-open-source-inference-engines-review.md).

**Offline-packed weights [design choice, experiment candidate].** Compare
the existing `Q8_0` file with a file whose tensor blocks are arranged for one
candidate CPU kernel ahead of time. Keep quantized values and scales identical
and map the bytes read-only. Do not select a candidate for a device whose CPU
lacks the required instructions or whose file, footprint, or readouts miss the
profile limits. Prefer `O07` if offline packing buys no qualifying gain.

<a id="346-gate-g1-patch-llamacpp-or-write-an-engine"></a>

## 34.6 Gate G1: open decision in R3 (`R3-DEC-01`) — Rust engine vs patching `llama.cpp`

**[user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
`ADR-0101` rescinds `ADR-0075`'s pre-committed decision to write a Rust engine
before the June 2027 DSS talk. **The decision returns as open to R3 card
[`R3-DEC-01`](r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md)
(`owner_gate: true`)**, informed by the measured R2 research report
([`R2-02`](r2-delivery/tasks/R2-02-performance-research-report.md)):

- **Branch YES (build the Rust engine):** keep and refresh existing `ENG-*` and
  engine `FV-01`..`FV-03` cards (currently `Deferred` without content edits
  behind `R3-DEC-02`) to build the modular Rust core on existing `ggml` kernels
  and replace `llama.cpp` behind `DecisionEngine` / `DecisionKit`.
- **Branch NO (optimize `llama.cpp`):** withdraw `ENG-*`, engine
  `FV-01`..`FV-03`, and all Rust-only cards/gates/specs in `R3-DEC-02`, and
  optimize `llama.cpp` directly — preferring small, clean patches that can be
  submitted upstream.

Former card `O09` (which treated Gate G1 as already decided under `ADR-0075`)
is marked `Withdrawn` and superseded by `R2-02` + `R3-DEC-01`.

The three quantitative inputs that `R2-02` supplies to `R3-DEC-01`:

1. **Overhead share (`O02`/`O03`):** share of item time outside matrix
   products and Gated DeltaNet recurrence (graph build, scheduling, thread
   start/barriers, copies) vs kernel compute/bandwidth time.
2. **Memory leverage (`O04`):** how much of the `107.89 MiB` handler peak is
   owned by `llama.cpp` overhead (`14.02 MiB` `llama_vocab`, `25.6 MiB` BLAS
   scratch) vs irreducible model state (`38.54 MiB` GDN + `12.00 MiB` KV).
3. **Predicted Amdahl gain (`R2-02`):** `Σ share × (1 − 1 / speedup)` across
   ranked bottlenecks, weighed against implementation cost, `MODEL-05` drift
   risk, and `homelab` vs Apple testability.

## 34.7 Engine evaluation

**[user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
Evaluate whatever engine path `R3-DEC-01` selects (Rust engine or patched
`llama.cpp`), structured around the June 2027 DSS story:

1. **One decision on iPad (`floor-mobile`):** from a post to calibrated option
   probabilities — prompt, tokens, 24 layers (18 GDN + 6 attention), copied
   state, and option-code readout inside `SafariWebExtensionHandler` under the
   `124 MiB` cap (`180.00 MiB` Jetsam).
2. **The limits of 34.1 and how each limit shaped engineering choices:**
   `180.00 MiB` Jetsam / `124 MiB` cap, `70.6–72.5 MiB` Metal linkage cost,
   `14.02 MiB` vocabulary, `25.6 MiB` BLAS scratch, and `0.01` `MODEL-05` drift.
3. **Measured optimization trajectory:** from `B0` (`M-2026-12-09` / `065a`) to
   the final R3 state (`O15`) in `M1`–`M5`, with every adopted **and** rejected
   experiment linked to its dated physical Apple measurement record and charted
   in `unpolar-performance`.
4. **Why the project took (or declined) a Rust engine:** grounded in `R2-02`'s
   measured profile and the `R3-DEC-01` ADR rather than speculation.

Link every published number to its on-device measurement record and tag every
number as **[measured]**, **[computed]**, or **[assumption]**.
