# 1. Executive Summary

## Problem

Social feeds reward outrage. Comment sections on YouTube, Reddit, and X mix
normal disagreement with engineered polarization, rage bait, dehumanization, and
fearmongering. The goal of this system is to **reduce a user's exposure to the
manipulative end of that spectrum without suppressing opinions, controversy,
satire, or legitimate criticism**, and to do so **on-device, privately, and
reversibly**.

The product's top priority is **fighting polarization**. The design optimizes for
isolating the radical/manipulative extreme and **leaving the broad middle of
normal discussion untouched**.

## What V1 is

- A **Safari Web Extension** plus a **native app** for iPhone, iPad, and Mac.
- Site **plugins** for YouTube, Reddit, and X that extract comments and apply a
  presentation instruction.
- An **on-device classifier**: `basal-2.0-mini` (1.5B), a typed-decision model
  that returns calibrated probabilities for a **fixed 6-category taxonomy**.
- A **policy engine** that combines scores with user preferences and tells the
  plugin to **dim** (grey out, never remove) content at the extreme end.
- **Feedback** (+/-) and settings, **synced across the user's own devices** via
  iCloud/CloudKit.
- A **self-hosted training loop**: the user exports their iCloud-aggregated
  dataset to a machine they control, where an open-source repo deduplicates it,
  uses a larger **basal teacher** (`basal-2.0-max`, 11B) to label it, and runs
  `basal-finetune` to produce a small **LoRA adapter** the user imports back.

Everything works **offline** once a model and policy are present. V1 requires **no
account with us, no commercial backend, and no subscription**.

## What V1 is not

- Not a fact-checker. The system classifies **rhetoric**, not **truth**. It does
  not claim to detect misinformation. (See ADR-0003.)
- Not a content remover. Filtered content is **dimmed and always revealable**.
- Not an MLOps platform. No training scheduler, model registry, or managed
  hosting is built in V1. Model publication and installation are manual.
- Not dependent on our infrastructure. The managed **Premium** training service is
  a **future placeholder**; it changes *where training runs*, never *where
  inference runs*, and only after explicit opt-in.

## The decisions that shape everything else

| Decision | Choice | Rationale | Where |
|---|---|---|---|
| Classifier | basal typed-decision model (one family, two roles) | calibrated per-category probabilities in one forward pass; dynamic classes; Apache-2.0 | docs/08 |
| On-device size | `basal-2.0-mini` 1.5B (MLX-8bit) | best balance on capable Apple Silicon; Bielik/Apache base = clean weights | docs/08, docs/12 |
| Teacher size | `basal-2.0-max` 11B on the training server | accurate auto-labeling off-device, no Apple limits | docs/08 |
| Taxonomy | 6 fixed categories, intensity-scored | isolates the radical end; leaves the middle alone | docs/08, docs/09 |
| Presentation | dim, never remove | reversible, accessible, low-harm on false positives | docs/09 (policy) |
| Data home | iCloud/CloudKit private DB (state) + explicit file/endpoint export (training) | local-first, user-owned, two uncoupled flows | docs/10, docs/13 |
| Repos | 5 public V1 repos under one Entire project + 1 future | module independence without over-fragmentation | docs/05 |
| Contracts | their own repo, including the taxonomy | one authoritative source, no drift | docs/05, docs/07 |
| License | Apache-2.0 everywhere; datasets keep upstream licenses | self-host + Premium + App Store compatible | docs/14 |
| Device support | **capable devices only**, explicit minimum tier | avoids contorting the design for weak hardware | docs/18, docs/12 |
| Workflow | Entire, one project, cross-repo Trails, **private** checkpoints | reviewable agent work, public code but private transcripts | docs/17 |

## Highest risks (full list in docs/18)

1. **On-device throughput.** A 1.5B decision model over hundreds of comments per
   page is the central feasibility question, even on capable devices. Mitigation:
   a cheap pre-filter, batching, content-hash caching, visible-first priority,
   cancellation, and **fail-open** (dim nothing when the model is unavailable).
2. **Evidence sufficiency.** Short comments may not carry enough signal to classify
   rhetoric reliably. Adaptive text-length and confidence-gated dimming mitigate,
   but precision/recall must be **measured**, not assumed.
3. **Filter-bubble risk.** Personalization must not quietly redefine political
   disagreement as manipulation. The detector classifies a fixed taxonomy; user
   preference lives in the **policy** layer, not in retraining the detector to a
   user's politics.
4. **Safari/App Store packaging.** Plugins live in separate modules but must ship
   inside one signed app extension; no arbitrary remote code. (See docs/06.)
5. **Dataset licensing.** Publishing training code does not grant redistribution
   rights to datasets or third-party weights. The shipped model is trained only on
   redistributable-licensed data. (See docs/14.)

## Feasibility statement

The system is designed to be **built and maintained by one developer supported by
AI coding agents**. It is a **modular monolith with plugin boundaries**, not a
fleet of microservices. Complexity is spent on **explicit contracts and ownership
boundaries**, not speculative frameworks. Premium is deferred behind two small,
provider-independent contracts (export sink, model source) so it can arrive later
without restructuring the core.
