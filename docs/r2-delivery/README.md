# R2 (Free & Open Source) and R3 (Premium): custom model import (BYOM), free opt-in collection/export, deterministic inference and R3 managed training

**Deferred, 2026-12-06; updated 2026-12-11 ([ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md)) and 2026-12-17 ([ADR-0075](../adr/0075-r2-before-the-talk-and-one-rust-engine.md)).**
R2 starts after R1's authorized release and ships before the owner's talk
in June 2027 **[user requirement, 2026-12-17]**; until R1 ships no card
here runs ([ADR-0055](../adr/0055-inference-only-until-dss-2027.md)).
**HARD R2 PRE-IMPLEMENTATION BLOCKER:**
[BYOM-01](tasks/BYOM-01-custom-model-verification-architecture.md) (finishing
and getting owner approval on the generalized non-basal model verification and
import architecture of
[section 36](../36-custom-model-verification-and-import.md)) **must close
before any R2 implementation card begins**.

Under [ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md),
**R2 is 100% Free & Open Source (Apache-2.0)** and includes:
- **Track BYOM (`BYOM-01`..`BYOM-05`):** plugging any user-supplied model (not
  only `basal`) into iOS/iPadOS and macOS if it passes all hard constraints of
  [section 36](../36-custom-model-verification-and-import.md) (`REQ-USER-MODELS`).
- **Track COL (`COL-01`..`COL-03`):** explicit opt-in data collection
  (minus/undo, OK samples, on-device PII redaction, viewing, removal, retention),
  optional private-iCloud CloudKit capture sync (collected records only,
  [ADR-0063](../adr/0063-icloud-syncs-only-collected-data.md)) and previewed,
  confirmed **local self-export** for every user.
- **Track DTI (`DTI-01`..`DTI-03`) & Core ML / ANE (`MLState`) fallback (`ANE-01`):** deterministic free inference on each device ([ADR-0061](../adr/0061-deterministic-inference-in-r2.md)) and an optional Core ML / ANE (`MLState`) fallback backend behind unchanged `DecisionEngine` / `InferencePort` ([ADR-0072](../adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)), both explicitly deferred to R2 (post-June 2027).
- **Track D (`D-01`..`D-02`):** publishing bundled artifacts on Hugging Face
  and linking them from the website.
- **Track PE (`PE-01`..`PE-17`, guardrails `PEG-01`..`PEG-10`):** the
  portable Rust decision engine in
  `github.com/bajor/unpolar-inference`, configured by target profiles and
  shipped for Safari on macOS and iOS/iPadOS only
  ([section 37](../37-portable-inference-engine.md),
  [ADR-0073](../adr/0073-r2-portable-rust-decision-engine.md)).
- **Imported site documents** (`080`–`082a`) and the open-source training
  framework (`github.com/bajor/unpolar-training`, loops `L0`–`L5` for
  project/standalone use).

**All Premium features move to R3 (or later):** managed cloud personal training
(consented HTTPS upload to the Premium service, managed fine-tuning/derivation
orchestration, delivered-model history and StoreKit 2 billing) is deferred to
**R3 or later**, reconciled by
[P2-01](tasks/P2-01-premium-collection-boundary.md)
([ADR-0058](../adr/0058-premium-collection-and-training.md) as amended by
[ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md)).

**[design choice, 2026-12-01 UTC]** This is an executable planning backlog
for R2 ([ADR-0049](../adr/0049-training-ships-in-r2.md)). It is not evidence
of completed work, and it does not authorize creating a repository, changing
an account, spending money, merging or publishing. It plans the framework the
project uses to prepare data, train, evaluate, record and publish models.
The work is a sequence of loops: the first loop is the smallest one that runs
end to end, and each later loop adds capability to a loop that already runs.
The project's GPU work runs on RunPod, and the models it releases are tested
on the two required floor devices (`floor-mobile` — iPad or iPhone — plus
`floor-mac`, [ADR-0050](../adr/0050-runpod-training-and-device-tests.md),
[ADR-0065](../adr/0065-single-mobile-floor-device.md)).

The [release matrix](../25-roadmap.md#254-releases-after-bootstrap) owns R2's
scope, the [requirements](../02-product-business-architecture.md#stable-requirement-references)
own REQ definitions, the [gate catalog](../20-enforcement.md#203-gate-catalog)
owns enforcement and [section 8](../08-ml-architecture.md) owns the pipeline's
steps. Task IDs are work identifiers, not requirements. Loops L0 and L1 have
cards. Later loops are outlined below and get cards when the loop before them
closes. Beside the loops, track D publishes every model the app bundles on
Hugging Face and links it from the project website; it has cards.

## One pass of the loop

| Step | Where | What runs | Output | Fails when |
|---|---|---|---|---|
| 1. Prepare | Mac | `scrub` and the study's pairs, then the run manifest | Scrubbed corpus, labelled decisions, test pool, manifest with digests and a GPU-hour budget | An input is unapproved, unscrubbed or not named, or a processor is missing from the processing record (LIC-01, RUN-01) |
| 2. Train | Pod | `train`, then `derive` for the iOS model | Fused Mac GGUF, calibration file, iOS model, training and derivation records | basal fails or the budget is spent; the pod is terminated either way |
| 3. Evaluate | Pod | `ops/study evaluate`: both tuples answer the test pool through the framework, then the statistics of 8.9 | Run report with numbers and digests only | An item is left unanswered |
| 4. Record | Mac | The ledger row, and the HIST-01 entry for the repository's own fixtures | One ledger row per run: commit, image, inputs, GPU-hours, price, outputs | A digest does not match |
| 5. Publish | Mac | Run outputs to the private Hugging Face repositories. From L2: `measure`, `check` and `package` on the Mac, then the model-artifact pipeline on the required floor devices | Run folder; from L2 a release and its device results | `check`, a device budget or the owner's approval fails |

```text
Legend: --> output goes to. [Mac] the project's Mac, [pod] a rented
        RunPod GPU, [lab] floor-mobile + floor-mac (section 24.1).

[Mac] prepare --> [pod] train --> [pod] evaluate --> [Mac] record
  scrub, pairs,     train,          answers and        ledger row
  run manifest      derive          statistics             |
      ^                                                    v
      |                                             [Mac] publish
      |                                               run folder; from L2
      |                                               measure, check and
      |                                               package, then [lab]
      |                                                    |
      +------ the next pass changes one input or step -----+
```

## Why the first loops publish runs, not releases

`measure` refuses to run while a measurement constant is unset, and `package`
refuses a trained model without a `noWorse` record computed with the
protected constants
([section 8.9](../08-ml-architecture.md#89-measurement-against-the-original),
[section 8.11](../08-ml-architecture.md#811-open-source-training-framework)).
The constants come from the constants study
([research note, section 7](../research/2026-11-30-measuring-trained-models.md#7-the-constants-study)),
which is itself many training runs. L0 and L1 therefore publish runs, each
with a run report that is not a measurement record. L2 publishes the first
release and sends it through `floor-mobile` and `floor-mac`. Filling in a
constant early to get a release through is forbidden (MEAS-01).

## Loops

| Loop | Goal | Adds | Closes when |
|---|---|---|---|
| L0 | One run, end to end | `scrub`, study pairs, the RunPod runner, `train`, its CUDA qualification, answers and point statistics, the ledger and run publication | One run trained on a pod, derived for iOS, checked on the Mac, with its run report and a ledger row of measured GPU-hours and price |
| L1 | Many runs, compared | Sweeps within a budget, the full measurement function, comparisons between runs, the constants study, the selection split | The owner approves the margins and the minimum number of test pairs, and they are in the protected constants file |
| L2 | The first release, tested on the devices | The dataset-tuned recipe, `measure` with the constants, publication on the Mac, the model-artifact pipeline on the floor devices | A dataset-tuned starting model passes `measure`, `check` and the floor devices and the owner approves it, or its withholding is recorded |
| L3 | The user's own loop | `cluster`, a confirmation of the constants on runs through `cluster`, `training-export` with its preview, the guide's example end to end (TOOL-01), import | A synthetic export trains, measures, packages and imports on a Mac, an iPhone and an iPad |
| L4 | Comparing a user's releases | The comparison with earlier releases in `measure` (MEAS-03), the record and comparison in the app (MEAS-02), suggested filters in the app | The app shows a release's record and comparison and decides nothing by them |
| L5 | Loops on a schedule | A run when the basal tag or a constant changes, the model-artifact pipeline started by a project release, budget alerts from the ledger | A changed basal tag produces a measured candidate with no manual step before the owner's approval |

```text
Legend: --> must close before.

[L0 one run]-->[L1 many runs, constants]-->[L2 first release on devices]
                                                       |
     +-------------------------------------------------+
     v
[L3 the user's loop]-->[L4 comparing releases]-->[L5 scheduled loops]
```

A distilled iOS student is not planned. It needs the owner's decision first
([ADR-0034](../adr/0034-inference-ships-in-r1.md), decision 4).

## When the work runs

**[design choice, amended 2026-12-06 and 2026-12-11 UTC]**
**[BYOM-01](tasks/BYOM-01-custom-model-verification-architecture.md) is the
hard pre-implementation gate for all of R2**
([ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md)).
After R1's authorized release, and before the June 2027 talk ([ADR-0075](../adr/0075-r2-before-the-talk-and-one-rust-engine.md)), `BYOM-01` completes and
locks [section 36](../36-custom-model-verification-and-import.md) with explicit
owner approval before any R2 implementation track runs. Once `BYOM-01` closes:
- **Free R2 tracks** run in `github.com/bajor/unpolar-inference` and
  `github.com/bajor/unpolar`: `BYOM-02`..`BYOM-05` (with `077`), `COL-01`..`COL-03`
  (reconciling the deferred collection cards and free opt-in CloudKit capture
  sync + local self-export), `DTI-01`..`DTI-03` (deterministic inference),
  imported site documents (`080`–`082a`), Track D (`D-01`..`D-02`, waiting
  on `L0-08`'s publication helper) and Track PE (`PE-02`..`PE-17` and
  `PEG-01`..`PEG-10`, which also wait for their design card `PE-01`).
- **R3 Premium managed training (`P2-01`) and open-source training loops (`L0`..`L5`):**
  all paid Premium product features move to **R3 or later** (`P2-01` runs in R3
  after `BYOM-01` and `COL-01` in closed `github.com/bajor/unpolar-premium`,
  reusing Apache-2.0 `github.com/bajor/unpolar-training`). Self-hosted users
  may run Apache-2.0 `unpolar-training` on their free R2 self-exported
  snapshots outside the app. `L0-02` waits for the qualified shared redaction
  mechanism (`027`), and `L0-01` for the training repository's bootstrap
  (`066b`/`066e`/`066f`/`066h`/`066j`/`078d`). No loop runs beside R1.

## How to execute

Apply the R1 [agent protocol](../r1-delivery/agent-protocol.md), with these
differences:

1. No R2 implementation card starts before `BYOM-01` is owner-approved
   ([ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md)).
   R2 is 100% Free & Open Source in `github.com/bajor/unpolar` (Apache-2.0):
   opt-in collection, private iCloud capture sync, local self-export and custom
   non-basal model import; all paid Premium features (managed cloud training
   and delivered-model history) are deferred to **R3 or later** in closed
   `github.com/bajor/unpolar-premium`.
   The app still gains no training code or dependency
   (REL-01), and the framework's commands live in `github.com/bajor/unpolar-training`.
2. A card that starts pods names the GPU-hour budget the owner approved in
   its handoff. The agent never raises a budget, and never creates or changes
   a RunPod or Hugging Face account, key, billing setting or repository
   visibility; the owner does that.
3. A decision card (L0-01, L1-04, and later the dataset-tuned recipe) stops
   at the decision. The agent prepares the evidence and records the owner's
   choice; it does not choose.
4. Inline behavioral specs `<ID>-bdd` are implemented directly inside each
   implementation PR using native behavioral tests (Swift Testing `@Test`,
   Vitest, pytest, XCUITest) under the
   [inline test protocol](../r1-delivery/bdd-follow-ups.md) ([ADR-0064](../adr/0064-architecture-review-hardening.md)
   decision 16) rather than a separate blocking `-bdd` follow-up PR.
5. No PE implementation card starts before `PE-01` is owner-approved
   ([ADR-0073](../adr/0073-r2-portable-rust-decision-engine.md)); until
   then no Rust enters `github.com/bajor/unpolar-inference`. No engine
   code lands before the guardrail cards `PEG-01`..`PEG-10`, `PE-12` and
   `PE-17` are merged, and every engine PR waits for the owner's approval
   ([ADR-0074](../adr/0074-owner-approval-of-decisions-engine-changes-and-releases.md)).

## Trail grouping

Each loop, and track D, is one intent trail, and each card is its own branch
change in its repository. Reuse an existing trail with the same intent. Note
that `github.com/bajor/unpolar` `docs/architecture/` is a read-only snapshot synced
from `github.com/bajor/unpolar-architecture` via `architecture.lock.json`
([ADR-0067](../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md));
product-side measurement records live under `performance/measurements/` (not
`docs/architecture/`), and architecture/section-18 updates land in
`unpolar-architecture` first.

| Loop | Tasks | Target repository |
|---|---|---|
| BYOM (Free R2, blocker) | BYOM-01 (hard R2 blocker), BYOM-02 to BYOM-05 (+ 077) | `github.com/bajor/unpolar-architecture` (BYOM-01), `github.com/bajor/unpolar-inference` (BYOM-02/03), `github.com/bajor/unpolar` (BYOM-04/05, 077); free R2 work |
| Collection (Free R2) | COL-01 to COL-03 and reconciled deferred collection cards | `github.com/bajor/unpolar` (Apache-2.0); free opt-in collection, private iCloud capture sync and local self-export |
| Determinism (Free R2) | DTI-01 to DTI-03 | `github.com/bajor/unpolar-inference` for characterization and the engine; `github.com/bajor/unpolar` for product integration; free R2 work |
| Portable engine (Free R2) | PE-01 (owner design card), PEG-01 to PEG-10 (guardrails; PEG-01 owner-gated), PE-02 to PE-17 | `github.com/bajor/unpolar-architecture` (PE-01), `github.com/bajor/unpolar-inference` (PEG-01 to PEG-10, PE-02 to PE-17); PE-12 publishes to `github.com/bajor/unpolar-performance` |
| Premium (R3+) | P2-01 and managed cloud training integration | `github.com/bajor/unpolar-premium`; deferred to R3 or later; builds on free R2 public collection/export contracts for provider upload, managed training and model history |
| L0 | L0-01 to L0-09 | `github.com/bajor/unpolar-training`. In `github.com/bajor/unpolar`: L0-02 reconciles product/redaction tests; in `unpolar-architecture`: L0-06 writes a measurement record and updates section 18 (`unpolar` refreshes `architecture.lock.json`) |
| L1 | L1-01 to L1-05 | `github.com/bajor/unpolar-training`. In `unpolar-architecture`: L1-04 writes a measurement record and updates section 18 (`unpolar` refreshes `architecture.lock.json`) |
| D | D-01 and D-02 | `github.com/bajor/unpolar-training` for D-01, `github.com/bajor/unpolar` for D-02; the owner creates the public Hugging Face repositories |

## Ordered tasks

```text
Legend: --> must merge before. Inline X-bdd specs run directly inside X PR.

[065] (R1 released) --> [BYOM-01] (HARD R2 DESIGN BLOCKER, owner approval)
                           |
     +---------------------+--------------------+---------------------+
     |                     |                    |                     |
     v                     v                    v                     v
[BYOM-02]-->[BYOM-03]  [COL-01]-->[COL-02]  [DTI-01]-->[DTI-02]  [L0-01]
     |                     |                    |                     |
     v                     v                    v                     v
[BYOM-04]<--[077]      [COL-03]             [DTI-03]          [L0-02]..[L0-09]
     |                     |                    |                     |
     +--------+------------+---+----------------+                     v
              |                v                              [L1-01]..[L1-05]
              |            [BYOM-05]
              v                                     [L0-08] + [065] + [BYOM-01]
      [P2-01] (R3+ Premium managed training)                   |
                                                               v
                                                       [D-01] --> [D-02]

Not drawn: L0-02 waits for reconciled 027; R2 imported sites (080..082a) wait
for BYOM-01. Card 071 stays in R1 inference; it creates no training repo.
Track PE (PE-01..PE-17, PEG-01..PEG-10) is drawn in its own section below.
```

### BYOM. Custom non-basal model verification and import (R2 Free — Blocker first)

**[user requirement, 2026-12-11 UTC]** Turns `unpolar` into a tool where any
user can plug in any custom model (not only `basal`) on iOS/iPadOS and macOS,
strictly provided it passes the device, memory, file-size, context, latency,
safety and decision-contract criteria of
[section 36](../36-custom-model-verification-and-import.md)
([ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md)).
`BYOM-01` is a **hard pre-implementation blocker for R2**.

- [BYOM-01 Complete and approve the custom-model verification and import architecture](tasks/BYOM-01-custom-model-verification-architecture.md) **(HARD R2 BLOCKER)**
- [BYOM-02 Generalized non-basal decision contract, static validator and `decisions qualify` CLI](tasks/BYOM-02-generalized-decision-contract-and-cli.md)
- [BYOM-03 Isolated crash-safe on-device qualification probe](tasks/BYOM-03-on-device-qualification-probe.md)
- [BYOM-04 Custom model import UX, provenance disclosure, filter fit check and atomic rollback](tasks/BYOM-04-custom-model-import-ui-and-rollback.md) (builds on [077](../r1-delivery/tasks/077-model-import-and-rollback.md))
- [BYOM-05 Floor-device qualification of reference non-basal custom models and negative suites](tasks/BYOM-05-qualify-reference-non-basal-models.md)

### COL. Free R2 opt-in collection, private iCloud capture sync and self-export

**[user requirement, 2026-12-11 UTC]** Makes explicit opt-in data collection
(minus/undo, OK samples, on-device PII redaction, viewing/removal/retention),
optional private-iCloud CloudKit capture sync (collected records only,
[ADR-0063](../adr/0063-icloud-syncs-only-collected-data.md)) and previewed,
confirmed local self-export available to every user in R2 Free, Apache-2.0
([ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md)).

- [COL-01 Reconcile R2 free opt-in collection, capture sync and self-export boundary](tasks/COL-01-reconcile-free-collection-and-export-boundary.md)
- [COL-02 Free R2 opt-in collection, PII redaction, retention and private iCloud capture sync](tasks/COL-02-free-local-collection-opt-in-and-controls.md)
- [COL-03 Free R2 local self-export with preview and explicit user confirmation](tasks/COL-03-free-local-self-export-and-preview.md)

### DTI. Deterministic free inference

**[user requirement, 2026-12-08 UTC]** R2, after `BYOM-01` and before the talk ([ADR-0075](../adr/0075-r2-before-the-talk-and-one-rust-engine.md)). The same post,
model, filter and configuration on one device must repeat exactly;
different devices/models may differ. The
[pipeline contract](../35-deterministic-inference.md) owns the scope and
matrix; DEC-03 owns enforcement. This track adds no R1 gate.

- [DTI-01 Locate the first difference in repeated inference](tasks/DTI-01-characterize-inference-repeatability.md)
- [DTI-02 Make the engine repeat exactly and gate it](tasks/DTI-02-deterministic-engine.md)
- [DTI-03 Qualify repeatability through the product handler](tasks/DTI-03-qualify-deterministic-pipeline.md)

### ANE. Core ML / ANE (`MLState`) fallback backend (R2 Free)

**[design choice, Deferred to R2, before the June 2027 talk ([ADR-0075](../adr/0075-r2-before-the-talk-and-one-rust-engine.md))]** Pluggable Core ML / ANE
(`MLState`) fallback engine behind `DecisionEngine` / `InferencePort`
([ADR-0072](../adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)).
Adds no R1 gate and keeps `InferencePort` unchanged. It would be a second
engine core beside the Rust engine; it waits for the owner's engine
question Q17.

- [ANE-01 Core ML / ANE (`MLState`) fallback backend behind `DecisionEngine`](tasks/ANE-01-coreml-ane-mlstate-backend.md)

### PE. Portable Rust decision engine (R2 Free)

**[user requirement, 2026-12-16 UTC; amended 2026-12-17]** R2, after
`PE-01` and `BYOM-01` and before the talk, whose subject this engine is.
The decision engine becomes a Rust library in
`github.com/bajor/unpolar-inference`, configured by target profiles that
only narrow, and shipped behind `DecisionEngine` for Safari on macOS and
iOS/iPadOS only ([section 37](../37-portable-inference-engine.md),
[ADR-0073](../adr/0073-r2-portable-rust-decision-engine.md)). R1 keeps
llama.cpp `b12110`; PE-11 removes it in one step, and the Rust engine is
the one engine core and computes decision readouts only
([ADR-0075](../adr/0075-r2-before-the-talk-and-one-rust-engine.md)). Every card is a high-level placeholder that `PE-01`
refines. **[user requirement, 2026-12-16 UTC]** Each guardrail of
[section 37.9](../37-portable-inference-engine.md#379-guardrails-for-ai-agents)
is its own card, and all of them merge before the first engine code.

```text
Legend: A --> B  A must merge before B.
        A..B     every card from A to B.

[065-bdd] --> [PE-01] --> [PE-02]
[BYOM-01] --> [PE-02]
[PE-02] --> [PEG-01]..[PEG-08], [PE-12]        guardrails
[PEG-02] --> [PE-17]                       architecture map, drift check
[PEG-02]..[PEG-08], [PE-17] --> [PEG-09]
[PE-12] --> [PEG-10]
[PEG-01], [PEG-09], [PEG-10] --> [PE-03], [PE-04]  engine code starts
[PE-03], [BYOM-02] --> [PE-15]
[PE-04] --> [PE-05], [PE-13]
[PE-04], [PE-05] --> [PE-06]
[PE-06] --> [PE-16]                       backend and host contracts
[PE-03], [PE-06], [PE-15], [PE-16], [BYOM-02] --> [PE-07]
[PE-07] --> [PE-14]
[PE-16] --> [PE-08] --> [PE-10]
[PE-07], [PE-08], [PE-15] --> [PE-09]
[PE-09], [PE-10] --> [PE-11]               llama.cpp removed
```

- [PE-01 Approve the portable engine architecture and its agent guardrails](tasks/PE-01-portable-engine-architecture-and-guardrails.md) **(owner design card)**
- [PE-02 Rust workspace skeleton and the agents' rulebook](tasks/PE-02-rust-workspace-and-agent-guardrails.md)
- Guardrails, one card per rule, before any engine code:
  - [PEG-01 Owner approval of every engine PR and every release](tasks/PEG-01-owner-approval-of-engine-prs-and-releases.md) **(owner configures the environments)**
  - [PEG-02 Crate tiers and purity](tasks/PEG-02-crate-tiers-and-purity.md)
  - [PEG-03 Denied workspace lints and no suppressions](tasks/PEG-03-denied-workspace-lints.md)
  - [PEG-04 Closed vocabularies raise the contract version](tasks/PEG-04-closed-vocabularies-and-contract-version.md)
  - [PEG-05 No number without a record; layers only narrow](tasks/PEG-05-no-number-without-a-record.md)
  - [PEG-06 Required evidence by change type](tasks/PEG-06-required-evidence-by-change-type.md)
  - [PEG-07 Banned constructs and the dependency gate](tasks/PEG-07-banned-constructs-and-dependencies.md)
  - [PEG-08 Determinism harness](tasks/PEG-08-determinism-harness.md)
  - [PEG-09 Guardrail diff check skill, run before every push](tasks/PEG-09-guardrail-diff-check-skill.md)
  - [PEG-10 No performance regression before merge](tasks/PEG-10-no-performance-regression-before-merge.md)
  - [PE-17 The architecture map, type-level rules and the architecture drift check](tasks/PE-17-architecture-map-and-drift-check.md)
- [PE-03 Target layers and profile resolution](tasks/PE-03-target-layers-and-profile-resolution.md)
- [PE-04 Core types and a zero-copy GGUF reader](tasks/PE-04-core-types-and-gguf-reader.md)
- [PE-05 Tokenizer, prompt rendering and option-code readout](tasks/PE-05-tokenizer-prompt-and-readout.md)
- [PE-06 The reference interpreter for the pico family](tasks/PE-06-reference-interpreter-for-pico.md)
- [PE-07 Static planner, capability manifest and admission](tasks/PE-07-planner-capabilities-and-admission.md)
- [PE-08 CPU backend for aarch64 with run-time feature choice](tasks/PE-08-aarch64-cpu-backend.md)
- [PE-09 C ABI, Swift binding and packaging](tasks/PE-09-c-abi-swift-binding-and-packaging.md)
- [PE-10 Metal backend for macOS](tasks/PE-10-metal-backend-for-macos.md)
- [PE-11 Qualify the Rust engine and replace llama.cpp in one step](tasks/PE-11-qualify-and-switch-defaults.md) **(owner decision)**
- [PE-12 A performance entry for every merge](tasks/PE-12-before-and-after-performance-per-commit.md) (a guardrail card: before any engine code)
- [PE-13 Portability check of the pure crates](tasks/PE-13-portability-check-of-pure-crates.md)
- [PE-14 Model compatibility check skill for agents](tasks/PE-14-model-compatibility-check-skill.md)
- [PE-15 Decision contract and model admission as one versioned module](tasks/PE-15-decision-contract-module.md)
- [PE-16 The backend contract and the host contract, with their conformance kits](tasks/PE-16-backend-and-host-contracts.md)

**Later targets (outlines, not cards).** Each becomes cards only when the
owner adds the target
([section 37.10](../37-portable-inference-engine.md#3710-adding-an-os-or-a-browser)):
desktop Chrome, Edge and Firefox through a Rust native messaging host on
macOS, Windows and Linux; Android through an app that hosts the engine, or
WebAssembly; and WebAssembly inside an extension. Retiring llama.cpp is no
longer an outline: PE-11 does it.

### Premium prerequisites (R3 or later — managed cloud training)

- [P2-01 Enforce the R3 Premium managed-training boundary](tasks/P2-01-premium-collection-boundary.md)
- Deferred to **R3 or later** ([ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md)).
  Builds on free R2 collection and self-export (`COL-01`..`COL-03`): R3 Premium
  adds consented HTTPS upload to the Premium training service, managed
  fine-tuning/derivation orchestration, delivered-model history and StoreKit 2
  billing.

### L0. One run, end to end

- [L0-01 Name RunPod and Hugging Face in the corpus processing record](tasks/L0-01-corpus-processing-record.md)
- [L0-02 Scrub the Civil Comments corpus on the Mac](tasks/L0-02-scrub-civil-comments.md)
- [L0-03 Study pairs from the scrubbed corpus](tasks/L0-03-study-pairs.md)
- [L0-04 Run the framework on a RunPod pod](tasks/L0-04-runpod-runner.md)
- [L0-05 Train, export and calibrate the Mac model](tasks/L0-05-train-command.md)
- [L0-06 Qualify training on a pod against the Mac](tasks/L0-06-cuda-qualification.md)
- [L0-07 Answers and point statistics](tasks/L0-07-answers-and-point-statistics.md)
- [L0-08 Run ledger and run publication](tasks/L0-08-ledger-and-run-publication.md)
- [L0-09 Run the first loop end to end](tasks/L0-09-first-loop.md)

### L1. Many runs, compared

- [L1-01 Sweep many runs within one budget](tasks/L1-01-sweeps-within-a-budget.md)
- [L1-02 The full measurement function](tasks/L1-02-full-measurement-function.md)
- [L1-03 Compare runs with each other](tasks/L1-03-compare-runs.md)
- [L1-04 Run the constants study](tasks/L1-04-constants-study.md)
- [L1-05 Choose on a selection split, confirm on the test pool once](tasks/L1-05-selection-split.md)

### D. Bundled models on Hugging Face

- [D-01 Publish every bundled model on Hugging Face](tasks/D-01-publish-bundled-models.md)
- [D-02 Link the public models from the release and the website](tasks/D-02-link-public-models.md)

## Later loops

These are outlines, not cards. Each becomes cards when the loop before it
closes, using what that loop's runs measured.

- **L2.** The dataset-tuned recipe, an owner decision: how a dataset's
  published labels become examples, which identifier the split hashes, and
  which retention suite is independent of the tuning data
  ([section 18](../18-risks-and-unknowns.md)). Then `measure` writing records
  with the protected constants; a publication command on the Mac that runs
  `measure`, `check` and `package` itself (RUN-01); and the model-artifact
  pipeline taking that release from the private repository to the two required
  floor devices (`floor-mobile` and `floor-mac`,
  [ADR-0065](../adr/0065-single-mobile-floor-device.md))
  ([section 24.1](../24-github-actions-automation.md#241-workflows)),
  ending with the owner's approval or rejection of the default. A model the
  app then bundles is published by track D's command before the app release
  that bundles it (MODEL-09).
- **L3.** `cluster` (CAT-01); a sweep that confirms the constants of L1-04
  on runs through `cluster`, whose study runs skipped it, before the first
  personal release; the app's `training-export` with its preview; the
  guide's example in the training repository's CI (TOOL-01); and the import
  of its release on the two required floor devices (`floor-mobile` and `floor-mac`, [ADR-0065](../adr/0065-single-mobile-floor-device.md)).
- **L4.** The comparison with earlier releases inside `measure` (MEAS-03),
  the record and the comparison in the app's model screen (MEAS-02) and
  suggested filters in the app.
- **L5.** Runs started by a new basal tag or a changed constant, the
  model-artifact pipeline started by a project release, and budget alerts
  read from the ledger.

## R2 completion

Use the authoritative [R2 scope](../25-roadmap.md#254-releases-after-bootstrap)
and its [applicable gates](../20-enforcement.md#203-gate-catalog), not a
second definition here. A closed loop is not a released R2. Missing hardware,
an unapproved budget, an open owner decision or an unavailable mandatory
check leaves the affected card blocked.
