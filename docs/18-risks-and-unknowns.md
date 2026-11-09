# 18. Risks, Unknowns, and Non-Functional Requirements

This section merges the brief's non-functional analysis (§19) with the ranked risk
register. It distinguishes **proven constraints** from **assumptions requiring
experiments**. No benchmark numbers are invented; targets are stated as metrics to
**measure**.

## 18.1 Non-functional implications

| NFR | Implication | Where handled |
|---|---|---|
| Filtering latency | per-comment basal calls must not block scrolling; visible-first + async | docs/08 §8.5 |
| Throughput | hundreds of comments/page; batching + cache + Stage-0 gate | docs/08 §8.5 |
| Battery | a 1.5B model is energy-heavy; gate + cache + cancel to minimize runs | docs/08, docs/12 |
| RAM | 1.5B weights + KV cache bound the device tier | docs/12 §12.2 |
| Model artifact size | ship a LoRA adapter (small), not full weights | docs/09, docs/14 |
| iOS/Safari limits | native messaging metered; no remote code | docs/06 |
| Offline | full runtime loop works with a local model + policy | docs/03 |
| Security/privacy | trust boundaries; validated artifact activation | docs/03, docs/13 |
| Cross-device consistency | CloudKit idempotent merge + append-only events | docs/10, docs/11 |
| Model compatibility | taxonomy + base-model version negotiation | docs/07, docs/08 |
| Model rollback | re-activate earlier validated adapter | docs/10, docs/11 |
| Plugin compatibility | `SitePlugin` SemVer + capability negotiation | docs/06, docs/07 |
| Wrong filtering decisions | dim-not-remove + reveal + fail-open + confidence gate | docs/08, ADR-0011 |
| Site-update reliability | isolated modules + fixtures + resilience suite | docs/06 |

## 18.2 Measurable quality metrics (to be measured, not assumed)

- **Precision / recall per category**, and especially **false-positive rate** on a
  benign/controversial/satire holdout (the product's low-FP priority).
- **Calibration** (ECE) of basal scores on our taxonomy.
- **Latency distribution** (p50/p95) per comment and per visible batch.
- **Throughput** (comments classified/second) under scroll.
- **Battery impact** (energy/hour of active browsing) and **peak memory**.
- **Model loading time** (cold/warm) for the student + adapter.
- **Plugin extraction reliability** (fraction of visible comments correctly
  extracted) per site, tracked over time.
- **Contract-compatibility test coverage** (fraction of contracts with
  backward-compatibility tests).

Each ships with a measurement harness in its owning repo; none has an invented
target in this document.

## 18.3 Ranked risks

**R1 — On-device throughput/battery (highest).** A 1.5B decision model over
hundreds of comments may be too slow or power-hungry even on capable devices.
*Status:* **assumption**. *Mitigation:* Stage-0 gate, batching, caching,
visible-first, cancellation, capable-device tier, fail-open. *Experiment:* measure
p95 latency and energy on the target device tier with the real student + adapter.

**R2 — Evidence sufficiency on short comments (high).** Short or context-dependent
comments (irony, negation, quotes) may not carry enough signal. *Status:*
**assumption**. *Mitigation:* `evidenceSufficient` flag, adaptive text window,
confidence gating (don't dim when unsure). *Experiment:* measure precision/recall by
comment length and by irony/negation subsets.

**R3 — Filter-bubble / politics-as-manipulation (high, product-critical).**
Personalization could drift into dimming disagreeable-but-legitimate content.
*Status:* **design-mitigated**. *Mitigation:* fixed detection taxonomy; preference
lives in policy; teacher-labeled supervision; exclude "misinformation"; FP holdout.
*Experiment:* audit dimmed-content samples for political-viewpoint skew.

**R4 — Safari/App Store packaging and native-messaging cost (medium-high).**
*Status:* **partly verified** (bundling + no remote code verified; native-messaging
cost is an assumption). *Mitigation:* bundle modules; batch the native hop; app
updates for new sites. *Experiment:* measure native round-trip cost.

**R5 — Dataset licensing and coverage (medium).** Redistribution rights, English
bias, news-vs-comments domain gap, no clean ads dataset, Twitter ID-only rows.
*Status:* **partly verified** (licenses checked via HF API). *Mitigation:*
clean-licensing rule, datasheet, teacher-labeling loop, bootstrap ads.
*Experiment:* measure domain transfer to real comments.

**R6 — CloudKit constraints (medium).** Private-DB semantics, quotas, conflict
edge cases; non-Apple server cannot access it. *Status:* **verified** that it is not
an object store and the server must stay out of it. *Mitigation:* server uses the
export bundle, not CloudKit; design idempotent sync. *Experiment:* validate
conflict resolution across 3+ devices offline.

**R7 — Third-party markup drift (medium, ongoing).** Sites change and break
extraction. *Status:* **certain over time**. *Mitigation:* isolated modules,
fixtures, resilience suite, fail-open, reliability metric, disable-able modules.

**R8 — basal on-device packaging (medium).** MLX/GGUF integration inside an app
extension's memory limits; Core ML conversion unproven. *Status:* **assumption**.
*Mitigation:* run inference in the app (not the extension's constrained process);
measure; consider Core ML only if needed. *Experiment:* prototype MLX inference in
the app host.

**R9 — Taxonomy validity (medium, product-critical).** Can the 6 categories be
labeled reliably from short comments, and do they actually reduce polarization
exposure? *Status:* **assumption**. *Mitigation:* teacher labeling, calibration,
human spot-checks. *Experiment:* inter-annotator agreement + the FP holdout.

**R10 — Solo-maintainer sustainability (low-medium).** Five repos + model + data.
*Status:* **managed by design**. *Mitigation:* minimal repos, strong contracts,
agent-friendly boundaries, small governance.

## 18.4 Proven vs. assumed (summary)

| Proven (verified) | Assumed (needs an experiment) |
|---|---|
| Safari extensions ship in a containing app; no remote code (App Store 2.5.2) | on-device latency/battery for a 1.5B model at scale |
| basal is Apache-2.0, typed-decision, ships MLX/GGUF, has `basal-finetune` LoRA | native-messaging round-trip cost on iOS |
| CloudKit private DB is not an object store; external server cannot mount it | precision/recall and FP rate of our taxonomy |
| Seed-dataset licenses (HF API) | adaptive text-length value; the "right N" |
| Entire capabilities: projects, repos, cross-repo Trails, private checkpoints, `entire review` | MLX inside app-extension memory limits; Core ML conversion |
