---
type: Architecture View
status: Proposed
---
# 4. Feature ownership and component architecture

**[user requirement, 2026-12-06 UTC; amended 2026-12-21 and 2027-01-01 by ADR-0101]**
**R1** ships inference only with bundled defaults plus user-pasted imported site
documents ([ADR-0055](adr/0055-inference-only.md),
[ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)).
**R2** is performance research (reports only, zero product or engine changes).
**R3** opens with the owner's Rust-vs-`llama.cpp` decision (`R3-DEC-01`),
executes R2-ranked Apple optimizations, and after `O15` adds compliant custom
dense model import (`BYOM`) and optional Core ML ANE (`ANE-01`) without
blocking the June 2027 DSS presentation
([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
Every first-party repository — `github.com/bajor/unpolar`, `unpolar-inference`,
`unpolar-sites`, and R1-quantization-only `unpolar-post-training` — stays
public and open source (Apache-2.0) with zero closed repositories and zero
private build dependencies (`OSS-01`). `feedback-collection`, `device-sync`,
`training-export`, `local-collection`, and `paid-training` remain permanently
forbidden in every release (`REL-01`).

**[design choice]** All feature-specific implementation lives under exactly
one `features/<id>/`, with the technical layers inside that feature. This
section owns which feature is responsible for what. Repository layout, the
`modules.yaml` registry and allowed imports are in
[section 5](05-monorepo.md); purity rules for the domain are in
[section 27](27-functional-core-verification.md).

## Ownership and volatility

| Functionality | Release | Responsibility and state authority | Private adapters and UI |
|---|---|---|---|
| `content-filtering` | R1 extraction, site controls, inference and presentation | Extraction identity, inference requests built from the active filters, the filter gate rule (`FilterGate.covers`) and pure presentation policy, ephemeral bounded probability cache, per-page generations, site activation per page, and single-writer `.appex` in-memory `InferenceRuntimeStats` accumulation with zero-timer coalesced flush to `Sensitive/` ([ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)) | The shared host for bundled R1 site plugins (`x` and `instagram`, pinned from `github.com/bajor/unpolar-sites`, [section 6](06-plugin-architecture.md), [ADR-0062](adr/0062-r1-bundles-x-and-instagram.md), [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md)): activation, observation and dim/reveal UI with the covering filter's name; Safari message adapters; the `InferencePort` it defines and composition fills from `model-management` |
| Site plugins, in `github.com/bajor/unpolar-sites` ([ADR-0038](adr/0038-site-plugins-repository.md), [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md), [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)) | R1 (`x`, `instagram`, imported site documents, and `site-document-engine`) | The `SitePlugin` contract; each bundled plugin's identity in its `plugin.json`; the `format: 1` site-document schema, validator, conformance fixtures, and `documents/` format guide | The X and Instagram plugins in R1 ([ADR-0062](adr/0062-r1-bundles-x-and-instagram.md)) (DOM knowledge only: items, bounded text, identity and presentation anchors), synthetic DOM fixtures, and the bundled `site-document-engine` |
| `consent` | R1 | The mandatory agreement: document set with versions and SHA-256 digests, the device-local consent record, and the pure `AgreementState` (`missing`, `current` or `outdated`) that the app, the extension and `filter-settings` read; withdrawal ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)) | Agreement screen, document reader, App Group persistence of the record (never synced, so each device accepts for itself) |
| `filter-settings` | R1 activation, uniform removable site controls, imported site documents, reveal policy, user filters, Advanced `DecisionSettings` and local tuning advice | Enable/reveal rules, filtering on/off, per-site on/off and site status ([section 6](06-plugin-architecture.md#choosing-sites)), `DecisionSettings` v2 bounds/transitions (`ResetToDefaults`, `v1 -> v2` migration) and pure `TuningAdviceEngine` ([ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)), the user's filters (`DomainFilter` with `QuestionDefinition`s, at most one per `RegistrableDomain`, active flags and the starter library; [ADR-0033](adr/0033-user-filters-with-gates.md), [ADR-0042](adr/0042-site-filters-with-answer-choices.md), [ADR-0045](adr/0045-one-filter-per-domain.md)), immutable revision transitions, and R1 imported site documents, bundled-default tombstones, **Restore defaults**, and one-adapter-per-domain validation ([ADR-0035](adr/0035-imported-site-plugins.md), [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)) | Settings UI (with dedicated **Advanced >** screen hosting `DecisionSettings`, confirmation-gated **Reset to defaults**, and local **Tuning Stats**), unified Sites list with removal, **Restore defaults**, Import Site paste box/preview, and `(i)` AI authoring sheet (`URL-01`), and filter editor with "Try it" in the app (defining `FilterPreviewPort`, wired from `content-filtering` in `platform-apple`); site switches and Allow button in the extension popup; preference, imported-sites, and stats persistence ports |
| `model-management` | R1 bundled defaults; R3 post-optimization BYOM custom dense model import (`ADR-0071`, `ADR-0101`) | Selected model per Apple platform among bundled and R3 user-imported dense models, signer trust and key enrollment, R3 custom model qualification/import (`BYOM`, gated by `BYOM-01` after `O15`, [section 36](36-custom-model-verification-and-import.md)), staged activation and device-local rollback generation, through the pinned `DecisionKit` for validation, preparation and inference ([ADR-0037](adr/0037-inference-repository.md)); the containing app validates and writes only the 5-field `PreparationStamp` in the App Group once while iOS/iPadOS `.appex` and the persistent macOS XPC service (`app.unpolar.macos.inference-xpc`, [ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)) map GGUF weights read-only directly from `UnpolarBundledModel.framework` with zero weight copy ([section 30](30-inference-placement.md)) | Model selector, archive reader, qualification/import UI (R3 BYOM), preparation orchestration in the containing app, the adapter that provides `InferencePort` over DecisionKit's `DecisionEngine` (in-process on iOS/iPadOS `.appex`; over `NSXPCConnection` to `app.unpolar.macos.inference-xpc` on macOS without changing `InferencePort`/`DecisionEngine` or leaking runtime types), artifact source |
| Decision engine, in `github.com/bajor/unpolar-inference` ([ADR-0037](adr/0037-inference-repository.md)) | R1 (`basal` / `llama.cpp`); R3 (optimized `llama.cpp` or Rust engine per `R3-DEC-01`, then BYOM & optional Core ML ANE) | The decision contract and the `DecisionEngine` interface; `BasalRuntime` with format-2 rules as pure functions and generalized R3 BYOM decision-contract / qualification probe ([section 36](36-custom-model-verification-and-import.md)); `ArtifactValidation`, the release schema and the register of qualified bases; the preparation stamp; the model import contract with the profile caps, envelopes and engine ledger | The `llama.cpp` adapter and its pinned builds in R1 (Metal on the Mac, Metal-free on iPhone and iPad, and the Mac CPU reference); in R3, either upstreamable `llama.cpp` optimizations (`R3-DEC-01 = NO`) or the modular Rust/ggml engine (`R3-DEC-01 = YES`); `ModelPreparation`, the `decisions` command (`serve`, `check`, `qualify` in R3 BYOM), the device harness `bench/` |
| R1 quantization helper, in `github.com/bajor/unpolar-post-training` ([ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)) | Late R1 only (`071c`–`071f`, weight-preserving BF16 vocab trim + Q4/Q5 quantization; model training permanently withdrawn) | Single-step BF16 vocabulary trimming and quantization of stock `basal-omni-pico` -> `pico-t` with zero weight training | Offline quantization scripts and Hugging Face publication helper |

The authority column identifies the single owner of each persistent entity or
runtime state machine. It does not permit mutable domain objects. State is data;
transitions are pure. The narrow effect shell serializes accepted transitions,
persists them and executes declared effects. The app and extension must coordinate
one transactional store, not keep unsynchronized mutable singleton copies.

Genuinely reusable mechanisms such as bounded decoding, content digests and wire
protocol primitives may live in `shared/<module>`. The model runtime is not one
of them: `shared/*` may be imported by any `Domain`, so effectful code such as
llama.cpp stays inside the inference repository's engine, which only
`model-management`'s adapters call, and it reaches other features only through
ports that composition fills
([section 30.2](30-inference-placement.md#302-shared-design),
[section 5.6](05-monorepo.md#56-allowed-dependencies)). Each needs an explicit owner,
consumer list and permitted dependency edges. A file is not shared merely because
an agent wants to place feature logic outside its root.

## Dependency direction

Dependencies point inward: platform composition to a feature's `Composition`,
adapters and UI to application orchestration, application to pure domain
transitions, and the domain to immutable shared primitives. The allowed
imports, their diagram and the one cross-feature exception (the `Domain` of a
feature named in `depends_on`) are defined once in
[section 5.6](05-monorepo.md#56-allowed-dependencies).

A consuming feature defines the port it needs, and composition supplies a
conforming provider. Message schemas used by more than one language live in
`shared/contracts` with golden fixtures that every consumer must round-trip
(CON-01). A public barrel that re-exports private implementation is not a
contract boundary.

## Mechanical colocation enforcement

1. `modules.yaml` maps each module ID to exactly one canonical path (OWN-01).
   It covers source, tests, resources, fixtures, migrations and build inputs.
   Symlink escapes, case-folding aliases and duplicate roots fail.
2. Swift target source membership and access control isolate feature modules.
   `@testable` access is limited to that feature's tests. Tests cannot reach sibling
   internals. Domain modules do not link effectful platform frameworks.
3. TypeScript project references and package export maps expose only contracts.
   Compiler-resolved AST analysis includes aliases, re-exports, type-only edges,
   static and dynamic imports. Computed module loading is forbidden in the core.
4. Python package analysis resolves imports and re-exports; frozen types alone
   do not prove purity. Restrict reflection, `exec`, `eval`, monkeypatching and
   computed imports in verified core modules. Unknown resolution blocks the gate.
5. Analyze resolved build graphs, generated bindings and packaged outputs as well
   as source imports. Reject cycles and source falsely labeled vendor/generated.
6. Generate platform registration from the registry. Compare expected features,
   registered targets and actual packaged capabilities, including deleted files.

A parser that cannot resolve an edge reports an unsupported boundary, not success.
Compiler and AST checks are defense in depth; they are not a general proof of
referential transparency for unrestricted Swift, TypeScript or Python.

**Acceptance:** moving a helper into an unowned shared directory, importing through
an alias, adding a hidden target, registering a nonexistent feature, or leaking
training dependencies into the signed app must fail OWN-01 or DEP-01.
Concrete commands and evidence are in [section 20](20-enforcement.md).
