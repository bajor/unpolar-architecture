---
type: Architecture View
status: Proposed
---
# 8. Models: filters, derivation and device checks

**[user requirement, 2026-12-06 UTC; amended 2026-12-11 by ADR-0071, 2026-12-21
by ADR-0081, and 2027-01-01 by ADR-0101]** R1 is inference-only (`basal`
defaults: `basal-omni-pico` on macOS and derived `pico-t` on iOS/iPadOS;
[ADR-0055](adr/0055-inference-only.md),
[ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)).
R2 is performance research (reports only, zero product or engine code changes).
R3 opens with the owner's Rust-vs-`llama.cpp` decision (`R3-DEC-01`), executes
the R2-ranked Apple optimizations, and after `O15` adds custom dense model
import (`BYOM-01`..`BYOM-07`, [section 36](36-custom-model-verification-and-import.md))
and optional Core ML ANE (`ANE-01`) without blocking the June 2027 DSS
presentation
([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

**Model training and fine-tuning withdrawn ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).**
No release trains or fine-tunes models, collects user data, offers paid
features, or syncs over iCloud. Weight-preserving vocabulary trimming and
quantization of `basal-omni-pico` -> `pico-t` in R1 (`071`, `071c`–`071g`,
[section 8.10](#810-one-training-derived-ios-model),
[ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md))
is not training and stays in R1 unchanged.

**[user requirement, 2026-11-14, amended 2026-11-20 and 2027-01-01]** Nobody
labels anything for unpolar. The user writes the filters the model is asked
([ADR-0033](adr/0033-user-filters-with-gates.md)). A device accepts a model
when it passes the device checks (8.5), whoever made it, and the user judges it
by using it (8.2). Its answers are predictions, not objective annotations or
factual verdicts.

## 8.1 Models and evidence limits

**[user requirement, 2026-11-20; amended for R3 BYOM by ADR-0071 and ADR-0101; design choice where marked]**
In R1, project-shipped defaults use `basal` models (`REQ-BASAL-MODELS`,
[ADR-0032](adr/0032-basal-runtime-prompts.md)): stock `basal-omni-pico` on macOS
(`macos-decision`) and its weight-preserving vocabulary-trimmed, quantized
derivation `pico-t` on iOS/iPadOS (`ios-decision`,
[section 8.10](#810-one-training-derived-ios-model),
[ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)).
In R3 (post-optimization, after `BYOM-01`), user-imported models open to any
dense architecture passing
[section 36](36-custom-model-verification-and-import.md) (`REQ-USER-MODELS`,
[ADR-0082](adr/0082-dense-models-only-no-moe.md)).
In R1, the `basal` engine is the oracle `BasalRuntime` is checked against
(`DEC-01`); if R3 selects a Rust engine in `R3-DEC-01`, `unpolar-core`'s
`BasalFormat2` adapter is verified against frozen Apache-2.0 golden fixtures
([ADR-0090](adr/0090-decouple-from-basal-from-r2-onward.md)). No step needs a
larger basal model ([section 14](14-licensing-strategy.md#models-and-tools)).
Every bundled model comes from the commercial-use register
([section 14](14-licensing-strategy.md#commercial-use-register)).
Profiles, evidence and rejected options:
[section 30](30-inference-placement.md).

Each profile model's on-device runtime (`llama.cpp` through `BasalRuntime` in
R1; optimized `llama.cpp` or a Rust engine in R3 per `R3-DEC-01`, from the
pinned inference repository, [ADR-0037](adr/0037-inference-repository.md)) must
be demonstrated on a physical Apple device (`floor-mobile` / `floor-mac`); a
Python, MLX, GGUF, or `homelab` Linux result alone does not prove iOS/macOS
performance.

## 8.2 What decides whether a model is used

**[user requirement, 2026-11-14, amended 2026-11-30 and 2027-01-01]** Nobody
labels anything for unpolar. Two things decide, each with its own owner:

- **Device checks** (8.5) decide whether a model can run: size, memory,
  runtime envelope, conformance with the declarative decision contract,
  numerical validity after conversion/quantization, lineage and signature. The
  app runs them on every model, whoever made it.
- **The user decides** whether a model and a filter are useful: a covered
  item can always be revealed (REQ-REVEAL-PRECEDENCE), the app says which
  filter covered it, "Try it" shows a filter's answers in memory on typed or
  pasted text, and in R3 (after `BYOM-01`) each device can import another dense
  model, roll back or return to its bundled default (section 10).

The app states clearly that model answers are predictions and can be wrong
(section 31.5). Risks and unknowns are recorded once in
[section 18](18-risks-and-unknowns.md).

## 8.3 Filters and the cover decision

1. **User filters [user requirement, 2026-11-20].** The user writes each
   filter: a question, its answers, the answers that hide an item and a
   threshold (REQ-USER-FILTERS). How filters become requests is defined once
   in [section 30.5](30-inference-placement.md#305-filters-at-inference);
   the types are in [section 7](07-module-catalog-contracts.md).
2. **Starter library [design choice].** Example filters the user can add
   and edit, none active by default: the three shipped starter templates
   *(1) Political outrage / polarization*, *(2) Promotional / sponsored push*,
   *(3) Hostile / abusive replies*, written as questions in Polish and English
   ([section 30.7](30-inference-placement.md#307-fitness-for-the-task),
   [ADR-0067](adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)).
   False or misleading information is not an example: the model sees only the post.
3. **Decision rule [user requirement, 2026-11-20].** For each asked filter
   the model gives a calibrated probability per answer; the filter covers the
   item when the probabilities of its hiding answers add up to more than its
   threshold. The temperatures come from the model's calibration file; a
   tuned model carries its own refit file (8.8). The rule is part of
   the decision contract (30.4) and the same on every platform.
4. **Presentation.** When any filter covers an item, unpolar covers it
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

Every model, whether the project or someone else made it, passes the same
checks before a device runs it (REQ-USER-MODELS):

| Check | Gate |
|---|---|
| Artifact within its profile cap | MODEL-01, MODEL-02 |
| Right profile, decision contract (`basal.json` format 2 for R1 bundled defaults; generalized declarative contract of [section 36](36-custom-model-verification-and-import.md) for R3 post-optimization BYOM imports per [ADR-0090](adr/0090-decouple-from-basal-from-r2-onward.md) and [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)), manifest, digests and provenance (Ed25519 signature for signed releases under MODEL-06) | MODEL-03, MODEL-06, DEC-02 |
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
`tools/repo check-models` and `check-artifact` run `decisions check` from the
tag they pin and never reimplement it (MODEL-08). The app runs the same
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
3. The model the user chose for this device runs; until the user chooses
   another (R3 BYOM), the bundled default runs.
4. When the chosen model is unavailable, inference is explicitly
   unavailable and nothing is dimmed.

Across all releases (R1–R3) the app downloads no model; in R3 (post-optimization
BYOM, after `BYOM-01`) a user-imported dense model reaches a device only as a
file the user imports (file picker, AirDrop or iCloud Drive in the file picker;
REQ-MODEL-CHOICE,
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
Model choices stay on the device where they were made and never sync
(REQ-CONFIG-SYNC). Device-specific runtime and quantization compatibility is
rechecked before local activation. Model import needs no account or payment
(REQ-FREE).

## 8.7 Model release record

Record the model GGUF, tokenizer, chat template, calibration file and runtime
digests, the base lineage (basal base register for R1 bundled defaults; dense
provenance for R3 BYOM user imports per `ADR-0090` and `ADR-0101`), license
approvals, device evidence, signing trust, rollback target and override
behavior.

Every model also has a **performance record**: its device cost against the
budgets (section 29): artifact bytes, load increment, peak footprint and
per-item latency for a fixture filter set. It holds no quality numbers.

## 8.8 Open model tuning on public datasets (Withdrawn)

<a id="88-open-model-tuning-on-public-datasets"></a>
<a id="88-personal-training-from-clustered-marks"></a>
**Withdrawn on 2027-01-01 UTC ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).**
All project model training and fine-tuning are permanently withdrawn across all
releases; earlier records that link here describe that withdrawn design.

## 8.9 Measurement against the original (Withdrawn)

<a id="89-measurement-against-the-original"></a>
**Withdrawn on 2027-01-01 UTC ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).**
Training-release measurement (`MEAS-01`, `MEAS-02`, `MEAS-03`) is withdrawn
together with model training; R1 vocab-trim and quantization numerical/quality
checks remain owned by `MODEL-05`, `071b`, and `071e` in
[section 8.10](#810-one-training-derived-ios-model).

## 8.10 One training, derived iOS model

**[design choice]** For each model choice (stock or dataset-tuned) the
system trains exactly one model: the Mac profile model, called the primary
model ([section 30.4](30-inference-placement.md#304-macos-profile-macos-decision)).
The iPhone and iPad model is the derived model. It keeps pico's architecture,
tokenizer family and format-2 contract, so it is asked the same filters
(REQ-ONE-TRAINING, [ADR-0025](adr/0025-one-training-derived-ios-model.md),
[ADR-0032](adr/0032-basal-runtime-prompts.md)). The derived model never reads
a gold answer. The spike (30.10) chooses one of two kinds once:

- **Trim (first choice, ADR-0064).** No external corpus is needed (complying
  with `LIC-01`, which excludes available Polish web corpora). `pico-t` keeps
  all 256 byte tokens, 33 control tokens, 255 format-2 codes, and a
  deterministic, corpus-free, BPE-merge-closed Polish+English balanced Latin
  subset up to 40,000 total tokens (`<= 572 MiB` cap, [ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)): select tokens containing Polish diacritics (`ąćęłńóśźżĄĆĘŁŃÓŚŹŻ`) whose letters belong strictly to the EN/PL alphabet ([ADR-0053](adr/0053-english-and-polish-filters.md), bounded by an explicit cap so foreign `ó` tokens from Spanish/Vietnamese do not crowd out Polish/English ASCII subwords) from `pico`'s BPE vocabulary plus its parent BPE merge closure, then fill the remaining budget up to 40,000 tokens in merge-rank order with ASCII/Latin English subwords and parent merges (**[user requirement, 2026-12-19 UTC]** the owner confirmed this quota rule's shape in card `026c`, chose Option A for card `071` — no automatic fallback to the `1.47x` global-rank `pico-t`; local sweep with `33.7` fast filter, writing the full sweep table and stopping for an owner decision if no point passes — and adopted Decisions 1A, 2A, 3B for `071b`). Card `071b` runs on a committed author-written Apache-2.0 200–300 post PL+EN dataset (`bench/fixtures/picot-golden-pl-en.jsonl`, Option B, `LIC-01`-clean) matching [picot-benchmark-golden.schema.json](specs/picot-benchmark-golden.schema.json), separates **vocab-trim drift** (`pico-t Q8_0` 40k vs macOS `basal-omni-pico Q8_0` 248k: single authoritative owner of hard tokenizer gates `PL Token Inflation <= 1.25x` and `PL UTF-8 Byte-Fallback <= 1.0%` (updated 2026-12-24 UTC from `1.15x` / `5%` after `unpolar-models-metrics` measured `1.21x` / `0.00%` within `n_ctx = 1,024` and `min_post_token_allowance = 600`), while reporting `FilterGate.covers` Flip Rate at `0.5`/`0.7`/`0.85`, p95 abs drift, 10-bin ECE/`Delta ECE`, and Brier for the owner's `071`/`071b` acceptance decision) from **quantization drift** (`pico-t Q5_K_M`/`Q4_K_M` vs `pico-t Q8_0` 40k: hard gates `Flip Rate <= 2.0%` at `0.7` and `Delta ECE <= 0.02`; `071b` defaults to `pico-t Q8_0` as fastest on ARM64 CPU and excludes double-quantized `Q8_0 -> Q4_K_M`), and publishes the single owner-confirmed winning `pico-t` GitHub Release asset before `078`/`071a` (Option A). In late R1 ([ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md), cards `071c`–`071g`), `github.com/bajor/unpolar-post-training` runs the single-step BF16 (`Remek/basal-omni-pico` `f5984597`) 40k vocab trim + `Q4_K_M`/`Q5_K_M`/`Q8_0` quantization on `runpod.com` (zero double quantization, zero weight training), qualifies 4-bit iOS inference (`071e` under the same `071b` and `078p` gates), publishes the qualified `pico-t` publicly on Hugging Face from the Mac (`071f`), and switches the iOS R1 bundle (`071g`). Q8_0 slices whole rows of `token_embd.weight` without requantizing (bit-identical on identical token pieces). Runs once per primary; no iOS training.
- **Distill (fallback).** When `pico-t` misses the required mobile floor (`floor-mobile`) budgets: a student
  with fewer layers of pico's architecture (keeping the 3:1 ratio of
  linear-attention to attention layers), initialized from pico's layers and
  the trimmed embedding, trained to reproduce the Mac model's raw code
  distributions (before its temperatures) on format-2 prompts. It ships the
  teacher's calibration file, so the temperatures are applied once.
- **A trim preserves answers only where the pieces survive, and tokenizer choice per language drives character capacity and prefill cost [measured, M-2026-11-24 and M-2026-12-09].** The arithmetic is exact, and the segmentation is not. At a 40,000-token cut-off no realistic prompt tokenizes identically: none of ten Polish and none of ten English fixtures, because Polish needs 1.39 to 1.45 times more tokens and English 1.027 times (`1.47x` on the 1,200-char Polish post, derived from `M-2026-12-09` table 2.2: `551` `pico-t` vs `374` `pico` tokens). On those prompts calibrated probabilities move by up to 0.320 (Polish) and 0.384 (English), so the derived model answers filters differently from its primary. Higher token inflation also consumes more of `n_ctx` per character (`901/1,024` tokens for a 1,200-char PL post + 5-answer filter vs `452/1,024` EN in `M-2026-12-09`) and lengthens state prefill (`142` tokens = `279 ms` vs `762` tokens = `1,318 ms` in `M-2026-11-24`; **[assumption]** roughly proportional at `551` tokens, unmeasured separately). A 100,000-token trim cuts Polish inflation to 1.16x but exceeds the caps ([section 29.3](29-device-performance.md#293-budgets-and-hard-caps)).
- **Calibration of a trim (ADR-0064).** In R1 (`No corpus`, [ADR-0055](adr/0055-inference-only.md)),
  stock `pico-t` ships with its primary's stock temperatures (no refit corpus
  in R1; `ADR-0060` help omits refit-calibration claims). MODEL-05 keeps
  exact-pieces correctness and reports corpus divergence
  ([section 20](20-enforcement.md#203-gate-catalog)); owner sets acceptable
  divergence for stock `pico-t`.

Rules for derived R1 defaults and R3 BYOM imports:

1. **Independent Mac and iOS models [user requirement, 2026-11-12]
   (REQ-USER-MODELS).** In R3 (post-optimization BYOM), the user chooses the
   Mac model and the iPhone and iPad model separately. Any dense model is
   allowed if it passes the app-owned device checks (8.5, MODEL-03), also
   exposed through `decisions check` / `decisions qualify`. A user's iPhone and
   iPad model need not be derived from their Mac model. Each device asks its
   own filters, which never sync
   ([ADR-0056](adr/0056-filters-stay-on-their-device.md)).
2. **Release file and model choices [design choice].**
   - *Manifest and signature.* A release is one manifest, `release.json`, and
     optional detached signature `release.sig` (Ed25519 for project-signed
     releases, [section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust)).
     Each derived R1 default (`pico-t`) records `derivation: trim`,
     `derived_from`, and its derivation record digest (`MODEL-04`).
   - *Model choices.* Each device records the active release digest, tuple
     hash and generation, validates and activates locally, and never syncs
     (`REQ-CONFIG-SYNC`, [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)).
   - *When.* R1 ships with prebuilt `basal-omni-pico` (macOS) and derived
     `pico-t` (iOS/iPadOS), R2 is performance research, and R3 runs
     optimizations followed by custom dense model import (`BYOM-01`..`BYOM-07`,
     [section 25.4](25-roadmap.md#254-releases-after-bootstrap)).

## 8.11 Open-source training framework (Withdrawn)

<a id="811-open-source-training-framework"></a>
**Withdrawn on 2027-01-01 UTC ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).**
All model training and fine-tuning are permanently withdrawn. `github.com/bajor/unpolar-post-training`
stays active strictly for R1 weight-preserving BF16 vocabulary trimming and
`Q4_K_M`/`Q5_K_M`/`Q8_0` quantization (`ADR-0077`, cards `071c`–`071g`), which
is not model training.
