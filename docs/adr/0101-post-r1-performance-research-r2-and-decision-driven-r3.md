---
type: ADR
status: Accepted
supersedes: "0087 (withdraws R7 local pair collection, AI attribution, and personal fine-tuning), 0088 (withdraws R8 optional one-time paid automated personalized training and all paid/Premium features), 0089 (withdraws R4 cross-platform Windows/Linux/Android Chrome & Firefox builds), 0091 (replaces catalog-after-Rust-R2 release R3 with R2 performance research and decision-driven R3), 0093 (withdraws Firefox desktop and Android companion), 0095 (replaces R3/R4 swap with R1/R2/R3 Apple-only roadmap)"
amends: "0055 (replaces post-R1 release sequence with R2 performance research and R3 decision + optimizations; keeps R1 unchanged), 0071 (moves BYOM to R3 after optimizations without blocking the June 2027 DSS talk), 0074 (makes modular Rust engine conditional on R3-DEC-01 owner decision), 0075 (rescinds the requirement that a Rust engine ships before the June 2027 talk and reopens the decision on writing a Rust engine in R3-DEC-01), 0076 (scopes product targets to iOS/iPadOS and macOS only; withdraws Windows/Linux/CUDA product targets), 0077 (retains R1 weight-preserving BF16 vocab trim + Q4 quantization unchanged; withdraws post-R1 training/fine-tuning), 0080 (makes Rust Static Arena / TCB-01 / FORM-01..02 conditional on R3-DEC-01), 0081 (removes remaining open model tuning / R6 training scope while keeping zero paid features, zero collection, zero iCloud sync), 0084 (replaces engine-first R2 with research R2 and decision-driven R3), 0085 (makes Rust engine hardening cards conditional on R3-DEC-01), 0086 (keeps R1 Sites AI instructions and R3 BYOM Models AI instructions; withdraws R6/R7 prompts), 0090 (withdraws R6 open training decoupling; retains basal defaults in R1 and dense BYOM in R3), 0094 (makes Rust OPT-GUARD-01 / Linux multi-track factory conditional on R3-DEC-01 and withdraws R4 Vulkan/Android factory), 0096 (makes Rust CLASS-01 gate conditional on R3-DEC-01)"
---
# ADR-0101: Post-R1 refocus on Apple local-inference performance (R2 Research, R3 Decision & Optimizations) and withdrawal of R4–R8

**[user requirement, 2027-01-01 UTC]**

## Context

Prior ADRs (`ADR-0075`, `ADR-0081`, `ADR-0084`, `ADR-0087`–`ADR-0096`)
expanded the post-R1 roadmap to seven releases (`R2`–`R8`) covering a
pre-committed Rust engine before the June 2027 Data Science Summit (DSS) talk,
cross-platform Chrome/Firefox builds on Windows/Linux/Android, open model
tuning, local pair collection, personal fine-tuning, and an optional paid
automated training service.

On 2027-01-01 UTC the project owner refocused the project's goal and post-R1
plan **[user requirement, 2027-01-01 UTC]**:

1. **Goal:** technical reputation earned through the best achievable
   on-device inference performance on **iOS/iPadOS and macOS**. Revenue is not
   a goal. The core story for the project and the June 2027 DSS talk is:
   *"A decision model inside a Safari extension on iPad, within the 124 MiB
   limit, with every optimization measured."*
2. **Verified starting point (`M-2026-12-09`):** on `iPad Air M3` (`iPad15,3`),
   inside the real `SafariWebExtensionHandler` running `pico-t` (`Q8_0`,
   `n_ubatch = 64`) at a 256-token state
   ([M-2026-12-09](../measurements/2026-12-09-review-measurements/index.md)):
   - post prefill: **`967.08 ms`** (~`967 ms`, **[measured]**);
   - per question: **`192.51 ms`** (`192.5 ms` median, **[measured]**);
   - 3 questions: **`1,544.61 ms`** (~`1,545 ms`, **[computed from measured `M-2026-12-09`]**);
   - peak footprint: **`107.89 MiB`** (**[measured]**, under the `124 MiB` cap
     and `180.00 MiB` Jetsam limit).
   Prefill is **`~62.6%`** (~`63%`, **[computed]**) of a 3-question item.
   A `2x` faster prefill (`483.5 ms`) would yield **`~1,061 ms`** (~`1,060 ms`,
   `-31.3%`, **[computed, not measured]**) — an initial R2 research hypothesis,
   not an adopted conclusion.
3. **Need for evidence before committing to a Rust rewrite:** committing to
   writing a Rust engine before profiling where time and memory actually go
   risks spending months on overhead that is not the real bottleneck.
4. **Verified `homelab` (`linux-opt-host`) hardware** (probed via Rex on
   `2027-01-01 UTC`, **[verified]**):
   - OS: Ubuntu 22.04.1 LTS (`Linux 6.8.0-163-generic`, `x86_64`);
   - CPU: **AMD Ryzen 5 2600X** (`6` cores / `12` threads, Zen+, `x86_64`);
   - CPU ISA flags: `SSE`..`SSE4.2`, `SSE4A`, `AVX`, `AVX2`, `FMA`, `F16C`,
     `BMI1`, `BMI2`, `AES`, `SHA_NI` (**no AVX-512, no AVX-VNNI, no ARM
     `dotprod`/`i8mm`/`sme`, no Apple Accelerate/AMX, no Apple Metal**);
   - RAM: `31 GiB` (`~29 GiB` available);
   - GPU: NVIDIA GeForce RTX 2060 (`6,144 MiB` VRAM, driver `580.196.11`;
     non-product GPU, as CUDA is withdrawn from product targets).

## Decision

### 1. Guiding principle: primitives and extensibility (guidance, no gate)

Recorded once in
[section 2.0](../02-product-business-architecture.md#20-product-intent-and-user-control)
and linked from [`AGENTS.md`](../../AGENTS.md) as **guidance** (no gate):

- Build on small primitives with clear contracts: **site**, **filter**,
  **model**, and **engine**. Anyone should be able to add a website, write a
  filter for it, and plug in any dense model that satisfies the device limits
  and decision contract.
- Keep the engine behind one boundary (`DecisionEngine` / `DecisionKit`) so it
  can be swapped or extended later. As a standalone, reusable project for
  memory-constrained Apple decision inference (`<= 124 MiB`, prefill + option
  logits without token generation), the inference engine is named
  **`plimsoll`** — after the Plimsoll load line marking the hard safe load
  limit before iOS `Jetsam` (**[user requirement, 2027-01-02 UTC]**; the Git
  repository stays at `github.com/bajor/unpolar-inference` through R1 so R1
  pins and completed cards stay untouched, with repository renaming planned
  after R1).
- Use this principle to choose between concrete designs — never to justify
  speculative abstractions, extra backends, or future-proofing cards. When in
  conflict, **performance wins**.

### 2. Three-release roadmap only: R1, R2, R3 (zero releases after R3)

1. **R1 (unchanged):** zero changes to R1 scope, active cards, dependencies,
   limits, or gates — including R1 weight-preserving quantization cards
   `071c`–`071g` ([ADR-0077](0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md))
   and R1 primitive imported site documents `080`–`082a`
   ([ADR-0098](0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)).
   R1 documentation fixes only stale references to later releases.
2. **R2 — Performance research and `plimsoll` library documentation (zero product or engine runtime code changes):**
   - Reuses existing measurement and diagnostic cards without creating
     duplicates: **`O01`** (baseline & cost model), **`O02`** (time profile),
     **`O03`** (bound analysis), **`O04`** (step-by-step memory map), and
     **`O13`** (cold vs warm diagnostic measurement only — zero code changes).
   - Adds **`R2-01`**
     ([`R2-01`](../r2-delivery/tasks/R2-01-open-source-inference-engines-review.md)):
     review of `github.com/bajor/open-source-inference-engines` (`analyses/`,
     `analyses/unpolar.toml`, and `unpolar/` page) identifying which techniques
     fit `pico-t`, iOS/iPadOS CPU, and macOS Metal, citing exact analysis links
     and commit SHAs.
   - Adds **`R2-03`**
     ([`R2-03`](../r2-delivery/tasks/R2-03-plimsoll-library-docs-and-verification-skills.md),
     **[user requirement, 2027-01-02 UTC]**): comprehensive deep-dive visual
     public-library documentation for **`plimsoll`** in
     `github.com/bajor/unpolar-inference` (`README.md` + 5 `docs/*.md` +
     monochrome *ink-on-paper* SVG figures modeled on `ipad-review-export`
     deep-dive clarity without oversimplifying engineering depth), a
     structured `optimizations/<NN>-<id>/` folder with a 6-family meaningful
     metrics catalog (`optimizations/metrics-schema.json`), an auto-generated
     Table of Contents (`optimizations/README.md`), and 5 monochrome global
     multi-metric SVG trajectory charts embedded in root `README.md` (zero
     runtime code changes), plus four non-overlapping repo-local verification
     skills wired into `pre-push` and portable PR CI (`Stage: I`) —
     `verify-optimization-metrics` (`OPT-METRICS-01`),
     `verify-optimization-docs` (`DOCS-OPT-01`), `verify-docs-code-sync`
     (`DOCS-SYNC-01`), and `verify-docs-visual-and-clarity` (`DOCS-VISUAL-01`)
     — that stay active in R3 regardless of the `R3-DEC-01` outcome.
   - Adds **`R2-02`**
     ([`R2-02`](../r2-delivery/tasks/R2-02-performance-research-report.md),
     `owner_gate: true`): final R2 research report ranking optimization areas by
     expected gain, cost, risk, and testability on `homelab`, with an
     evidence-backed recommendation on whether to build a Rust engine.
   - R2 closes when `R2-02` (after `O01`–`O04`, `O13`, `R2-01`, and `R2-03`) is
     complete and approved by the owner.
3. **R3 — Decision and optimizations (final planned release; no R4+):**
   - **Rescinds `ADR-0075`'s pre-committed Rust engine decision:** writing a
     Rust engine is no longer decided or required before the June 2027 talk;
     the decision returns as open to `R3-DEC-01`.
   - **First card (`R3-DEC-01`, `owner_gate: true`):**
     ([`R3-DEC-01`](../r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md))
     owner decides, based on `R2-02`, whether to build a Rust engine (**YES**)
     or optimize `llama.cpp` (**NO**, preferring upstreamable patches),
     recording the decision in a new ADR.
   - **Second card (`R3-DEC-02`, depends on `R3-DEC-01`):**
     ([`R3-DEC-02`](../r2-delivery/tasks/R3-DEC-02-post-decision-backlog-reconciliation.md))
     reconciles the R3 backlog, REQs, gates, and docs for the chosen branch,
     explicitly listing every affected card ID for both **YES** and **NO**.
   - **Deferred Rust cards until `R3-DEC-01`:** all existing `ENG-*` and
     engine `FV-01`..`FV-03` cards keep their body text unchanged with
     `status: Deferred`, `release: R3`, blocked behind `R3-DEC-02`.
   - **Experiments from the R2 ranking:** remaining `O*` cards (`O05`–`O08`,
     `O10`, `O11`, `O12a`–`O12d`, `O12`, `O14`, `O15`) execute under the
     strict discipline of [section 34.4](../34-inference-optimization.md#344-rules-for-every-experiment-and-testing-split-homelab-vs-apple):
     one change at a time, pre-run prediction, rejected results kept on record,
     and `MODEL-05` (`<= 0.01`) preserved.
   - **BYOM & ANE after optimizations:** custom dense model import
     (`BYOM-01`..`BYOM-07`, `077`, `077-bdd`, `FV-04`) and optional Core ML ANE
     (`ANE-01`, `BMB-R5-01`) remain in R3 **after** optimization closure
     (`O15`) so they realize the primitives guiding principle without blocking
     the June 2027 DSS talk. (Imported site documents `080`–`082a` already live
     in R1 per `ADR-0098`.)

### 3. Where we test: `homelab` vs Apple devices

- **Default test host (`homelab` / `linux-opt-host`):** correctness, output
  parity, allocations, CPU microbenchmarks, and variant comparisons within what
  `x86_64` Ryzen 5 2600X (`AVX2`/`FMA`) + Linux can observe.
- **Hypothesis, never result:** latency and memory numbers from `homelab` are
  strictly a hypothesis about iPad/Mac, never an authoritative result. Because
  `homelab` is `x86_64`, it cannot test ARM kernels (`dotprod`, `i8mm`, `sme`),
  Apple Accelerate/AMX, or Apple Metal.
- **Apple hardware authority (`floor-mobile` and `floor-mac`):** measure
  baselines, winning variants, and everything `homelab` cannot check on
  physical Apple hardware (`iPhone Air` first, `iPad Air M3` fallback per
  [ADR-0099](0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md),
  plus `MacBook Air M4`). An optimization is adopted **only** after physical
  Apple device measurement.
- **Per-card contract:** every active experiment card (`O*`) explicitly states
  what `homelab` verifies and what the Apple device verifies.

### 4. Complete withdrawals (status `Withdrawn`, removed from active docs)

1. **All paid and Premium features:** removes all remaining paid/Premium scope
   (`R8-01`..`R8-05`, `R8-SEC-01`..`R8-SEC-07`, `REQ-PAID-AUTO-TRAINING`,
   `REQ-PAID-PARITY-OPEN-PIPELINE`, `REQ-EPHEMERAL-TRAINING-TRANSFER`,
   `PAID-01`, `EPH-01`, `unpolar-premium`).
2. **All model training and fine-tuning:** withdraws open model tuning,
   local pair collection, AI pair attribution, and personal fine-tuning
   (former R6 and R7: `L0-01`..`L0-09`, `L1-01`..`L1-05`, `D-01`..`D-03`,
   `066b`..`066j`, `078d` + `-bdd`, `R7-01`..`R7-07`, `REQ-OPEN-TRAINING`,
   `REQ-MEASURED-RELEASE`, `REQ-MODEL-COMPARISON`, `REQ-PII-REDACTION`,
   `REQ-LOCAL-PAIR-COLLECTION`, `REQ-AI-PAIR-ATTRIBUTION`,
   `REQ-GENERALIZATION-GUARD`, `OPEN-01`, `RUN-01`, `DATA-01`, `PRIV-01`,
   `MEAS-01`, `MEAS-02`, `MEAS-03`, `MEAS-04`, `MODEL-09`, `CON-02`,
   `LCOL-01`, `ATTR-01`). R1's weight-preserving vocabulary trim and
   quantization (`071`, `071c`–`071g`, `ADR-0077`) is **not** training and
   remains unchanged in R1.
3. **All non-Apple product platforms:** withdraws Windows, Linux (as a product
   or engine delivery target), Android, Chrome, Firefox, and CUDA engine builds
   (former R4 and `ENG-R6-01`: `R4-01`..`R4-08`, `ENG-R6-01`,
   `REQ-CROSS-PLATFORM-LIMITS`, `REQ-PLATFORM-FLOOR`,
   `REQ-MULTI-BROWSER-EXTENSION`, `PLAT-01`). Linux (`homelab` /
   `linux-opt-host`) remains active strictly as a development, testing, CI, and
   tooling host ([ADR-0100](0100-mac-free-rust-and-rex-linux-offload.md)).
4. **Former catalog-after-Rust R3 and pre-decided G1:** withdraws `R3-00a`,
   `R3-00b`, `R3-01`..`R3-08` (superseded by `R2-01` + `R2-02` + R3 `O*`) and
   `O09` (superseded by `R2-02` + `R3-DEC-01`).

### 5. Historical release-label glossary (how to read older records)

Older ADRs, measurements, and `Done`/`Merged` cards keep their original text
and IDs (no card IDs are renamed):

- **Pre-2026-12-01 (ADR-0001..0048):** "R2" meant scope now in R1; "R3" meant
  legacy export/training.
- **2026-12-01..2026-12-23 (ADR-0049..0083):** "R2" combined engine + BYOM +
  ANE + imported sites; "R3" meant open model tuning (or earlier Premium).
- **2026-12-24..2026-12-31 (ADR-0084..0100):** "R2" meant the pre-committed
  own Rust engine; "R3" meant Apple-first catalog optimization (after ADR-0095)
  or cross-platform browsers (ADR-0089..0093) or BYOM (ADR-0084..0088); "R4"
  meant cross-platform browsers (after ADR-0095) or catalog optimization
  (ADR-0091..0094); "R5" meant BYOM + ANE; "R6" meant open model tuning + CUDA;
  "R7" meant local pair collection + personal fine-tuning; "R8" meant optional
  one-time paid automated training.
- **From 2027-01-01 onward (`ADR-0101`):** **R1** = Apple Safari inference +
  primitive imported sites (unchanged); **R2** = Performance research,
  `plimsoll` library docs, and verification skills (zero runtime code changes);
  **R3** = Decision on Rust engine + Apple optimizations + BYOM/ANE
  after optimizations. No releases exist after R3.

## Consequences

- `verify_architecture.py`, `r2_checks.py`, `next_ticket.py`, and
  `linear_plan.py` enforce the 3-release boundary (`{R1, R2, R3}`), enforce
  `no_runtime_code_changes: true` across R2 (`docs/specs/r2-delivery-contract.yaml`,
  limiting R2 to research reports, measurement records, standalone `plimsoll`
  library docs, and verification skills), and ensure zero active dependencies
  point to `Withdrawn` cards.
- `REL-01` rejects any `release` / `target_release` outside `{R1, R2, R3}` and
  forbids any paid, training, collection, iCloud sync, Windows, Android, or
  CUDA product code across all releases.
- `unpolar-performance`, `unpolar-website`, and Linear `UNP` synchronize to
  reflect R1, R2 (research), and R3 (decision + optimizations) after merge to
  `main`.
