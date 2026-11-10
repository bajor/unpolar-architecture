---
type: Reference
---
# 13. Architectural Decision Records

This section preserves the historical accepted draft decisions and the existing
ADR-0012 product clarification. The verification-first target decisions are
[ADR-0013 through ADR-0018](adr/index.md), all **Proposed** pending review.
Their proposed supersession does not imply accepted history was silently rewritten.
Current target sections follow those proposed choices and label unverified work.

| New decision | Historical effect |
|---|---|
| ADR-0013 | Replaces ADR-0002 repository split; qualifies source/release assumptions in ADR-0001/0004 |
| ADR-0014 | Extends ADR-0001/0005 pure policy to the complete immutable feature core |
| ADR-0015 | Adds protected modular CI, independently verified evidence and admission |
| ADR-0016 | Adds canonical pinned skills, automatic propagation and official Apple tools |
| ADR-0017 | Qualifies ADR-0005/0007/0008/0009 with typed state, authority, causal sync and erasure |
| ADR-0018 | Qualifies ADR-0006/0010/0011 model, calibration, rights and device claims |

ADR-0012 remains the product-intent requirement. Historical text below explains
prior choices; it is not a second active instruction to create five product repos.

## ADR-0001: Modular monolith with plugin boundaries, not services
- **Context:** inference must be local; the project is built by one developer plus
  AI agents; the brief warns against unnecessary distributed services.
- **Decision:** one app (modular monolith) with strong module contracts and a
  plugin boundary; no runtime service split.
- **Consequences:** low operational cost; substitution points preserved via
  contracts; no independent deployment. Rejected: microservices (unaffordable to
  operate, pointless for local inference).
- **Status:** accepted.

## ADR-0002: One plugins repo with site modules, contracts in their own repo

> Historical decision; supersession proposed by [ADR-0013](adr/0013-repository-boundaries.md).
- **Context:** the brief mandated a repo per plugin; the user directed a single
  extensible plugins repo; fragmentation hurts a solo maintainer.
- **Decision:** `unpolar-plugins` holds the SDK + `youtube`/`reddit`/`x`
  modules; `unpolar-contracts` is a separate repo and owns the taxonomy.
- **Consequences:** module independence kept; repo count minimized; conscious
  departure from the brief's per-plugin-repo rule, justified by fragmentation
  cost. Rejected: per-plugin repos; taxonomy-only repo.
- **Status:** accepted (supersedes the brief's §6 repo-per-plugin requirement).

## ADR-0003: Classify rhetoric, not truth
- **Context:** the product targets manipulation; misinformation detection needs
  evidence verification the system cannot do reliably.
- **Decision:** the taxonomy excludes a "false/misinformation" category; the system
  classifies **how** content communicates, never **whether** it is true.
- **Consequences:** honest scope; avoids a class of false positives and liability;
  factual verification is explicitly out of scope.
- **Status:** accepted.

## ADR-0004: Plugins bundle into one signed extension (no remote code)
- **Context:** App Store Review Guideline 2.5.2 forbids arbitrary downloaded code;
  Safari Web Extensions ship inside a containing app.
- **Decision:** all site modules are bundled into the one signed extension; new
  sites arrive via app updates; repo/module separation is architectural, not a
  runtime install mechanism.
- **Consequences:** Apple-compliant; new sites need a release; no side-loading.
  [verified] https://developer.apple.com/app-store/review/guidelines/
- **Status:** accepted.

## ADR-0005: Policy engine is a pure function, decoupled from model and DOM

> Partially superseded by [ADR-0012](#adr-0012-user-defined-filtering-and-optional-personal-training)
> for model choice and personal-training semantics; historical text follows.

- **Context:** the model, plugins, and training provider must each change
  independently.
- **Decision:** the Policy Engine maps `ClassificationResult` + `UserPreferences`
  → `PresentationInstruction` with no model calls and no DOM access; the model
  outputs a fixed taxonomy; plugins only apply instructions.
- **Consequences:** three independent axes of change; policy is unit-testable;
  personalization lives here, protecting against filter-bubble retraining.
- **Status:** accepted.

## ADR-0006: basal teacher/student, one family two roles

> Partially superseded by [ADR-0012](#adr-0012-user-defined-filtering-and-optional-personal-training)
> for model choice and personal-training semantics; historical text follows.

- **Context:** need calibrated per-category scores on-device and good labels for
  training; weak user feedback is poor sole supervision for propaganda.
- **Decision:** `basal-2.0-mini` (1.5B) student on-device; `basal-2.0-max` (11B)
  teacher labels data on the server; same artifact format + taxonomy; basal-2.0
  family (Bielik/Apache) for clean weights.
- **Consequences:** reuse a maintained Apache-2.0 model; clean redistribution;
  distillation loop; the engineering is orchestration, not model-building. Rejected:
  custom embeddings+head; basal-omni (Gemma license) for shipped weights.
- **Status:** accepted.

## ADR-0007: Two provider contracts for the training round-trip
- **Context:** V1 is self-hosted; Premium is future; both must share one app and
  artifact format without a premature provider framework.
- **Decision:** two small contracts : `TrainingExportSink` and
  `ModelArtifactSource`; V1 provides self-hosted implementations; Premium is a
  future provider pair; inference is identical for both.
- **Consequences:** Premium integrates without restructuring; no generic framework
  built in V1 (the smallest stable interface set).
- **Status:** accepted.

## ADR-0008: iCloud aggregation and Premium upload are different flows
- **Context:** syncing to the user's iCloud must not imply sending data to us.
- **Decision:** CloudKit private DB aggregates the user's state across their
  devices; Premium upload is a separate, explicit opt-in action; opening an account
  never auto-uploads.
- **Consequences:** clear trust boundaries (docs/03); privacy preserved by default;
  Premium consent is explicit and revocable.
- **Status:** accepted.

## ADR-0009: Append-only events + snapshots for app revisions (not Git)
- **Context:** need reliable history and rollback, offline and synced; must not
  reimplement Git or over-engineer event sourcing.
- **Decision:** append-only events + periodic snapshots + content-addressed
  artifacts; revert by appending a restore.
- **Consequences:** simple, offline-friendly, idempotent sync, full traceability;
  no Git, no heavy projections. (docs/11)
- **Status:** accepted.

## ADR-0010: Apache-2.0 across the project; datasets keep upstream licenses
- **Context:** need self-host + commercial Premium + App Store compatibility + a
  clear weights/data licensing story.
- **Decision:** Apache-2.0 for all code, model adapters, and taxonomy prompts
  (matching basal); datasets are never relicensed : a manifest is published, not
  the data; the shipped model trains only on redistributable-licensed data.
- **Consequences:** permissive community + commercial compatibility; clean weight
  redistribution; honest dataset provenance. (docs/14)
- **Status:** accepted.

## ADR-0011: Dim, never remove, in V1; capable devices only
- **Context:** false positives are harmful; accessibility and layout must be
  preserved; a 1.5B model is heavy on weak hardware.
- **Decision:** filtered content is dimmed in place and always revealable; V1
  targets a declared capable-device tier and shows an explicit unsupported state
  otherwise; the runtime fails open.
- **Consequences:** low-harm failure mode; honest device scope; fail-open on model
  unavailability. (docs/08, docs/12, docs/18)
- **Status:** accepted.

## ADR-0012: User-defined filtering and optional personal training
- **Context:** the user clarified the product intent on 2026-11-09 UTC: people
  create their own censor; authors do not impose one. Earlier wording restricted
  personalization to policy and treated stock basal as a fallback.
- **Decision [design choice]:** adopt [docs/02 §2.0](02-product-business-architecture.md#20-product-intent-and-user-control).
  Users choose stock or dataset-tuned basal, then independently choose whether to
  personalize it. They define criteria and mark unwanted content with minus only.
  The system labels data; missing/unreliable labels never enter training. No manual
  user annotation is required. The pipeline is specified in docs/08 §8.8.
- **Consequences:** preference predictions and rhetoric annotations are distinct;
  policy stays pure and inference local. Criteria/model lineage, quality gates and
  rollback are required. Insufficient reliable data means no new personal model.
  Reject a mandatory author-selected filter, mandatory personal training, a plus
  button, and treating minus as a trusted category label. Premium provides optional
  managed computation; the same pipeline can run self-hosted.
- **Status:** accepted; partially supersedes ADR-0005/0006 on personalization and
  model selection. Their pure-policy and teacher/student boundaries remain.
- **Acceptance:** both starting models work without personal training; the user
  controls criteria and can disable adaptation; only system-labeled eligible data
  trains a personal model; no plus button or user annotation step is specified.
