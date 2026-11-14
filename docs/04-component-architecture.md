---
type: Architecture View
status: Proposed
---
# 4. Feature ownership and component architecture

All feature-specific implementation lives under exactly one
`features/<id>/`. Technical layers exist within that feature. Repository layout,
the `modules.yaml` registry and impact analysis are in [section 5](05-monorepo.md).
Pure domain functions receive immutable values and return immutable results.
[Functional-core rules](27-functional-core-verification.md) apply to all
first-party product languages.

## Ownership and volatility

| Functionality | Release | Responsibility and state authority | Private adapters and UI |
|---|---|---|---|
| `content-filtering` | R1 | Extraction identity, inference requests, pure presentation policy, ephemeral bounded classification cache, per-page generations and site activation per page | Site plugins, one per website ([section 6](06-plugin-architecture.md)), Safari message adapters, dim/reveal UI, inference runtime port |
| `feedback-collection` | R1 | Bounded captures, mark/undo causal events, transactional local capture/outbox | Minus/undo UI, process-safe App Group persistence, capture validation |
| `consent` | R1 | The mandatory agreement: document set with versions and SHA-256 digests, the device-local consent record, and the pure `AgreementState` (`missing`, `current` or `outdated`) that the app, the extension and `filter-settings` read; withdrawal ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)) | Agreement screen, document reader, App Group persistence of the record (never synced, so each device accepts for itself) |
| `filter-settings` | R1 | Enable/reveal rules, filtering on/off, per-site on/off and site status ([section 6](06-plugin-architecture.md#choosing-sites)), and immutable revision transitions | Settings UI in the app, site switches in the extension popup, preference persistence port |
| `model-management` | R1 bundled profile models; R2 import and rollback | Artifact validation, selected starting model, staged activation and device-local rollback generation; the containing app compiles the model into the App Group once, the extension only loads it ([section 30](30-inference-placement.md)) | Model selector, archive reader, compiler/specializer, runtime loader, artifact source |
| `device-sync` | R2 | Account-partitioned synchronization, cloud receipts, export snapshots and consent-bound delivery | CloudKit, file/HTTPS sink, sync/export UI, credential access |
| `local-training` | R1 derivation (project-run, stock model); R3 personal training | Deduplication, clustering, cluster naming with the local naming LLM, training of the Mac model only, derivation of the iOS model ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model)), device checks and release packaging | Local CLI, basal runtime, naming LLM runtime, Core ML conversion, file ingest and artifact production |

The authority column identifies the single owner of each persistent entity or
runtime state machine. It does not permit mutable domain objects. State is data;
transitions are pure. The narrow effect shell serializes accepted transitions,
persists them and executes declared effects. The app and extension must coordinate
one transactional store, not keep unsynchronized mutable singleton copies.

Genuinely reusable mechanisms such as bounded decoding, content digests and wire
protocol primitives may live in `shared/<module>`. Each needs an explicit owner,
consumer list and permitted dependency edges. A file is not shared merely because
an agent wants to place feature logic outside its root.

## Dependency direction

```text
Legend: --> dependency; [ ] compiler-enforced module

[platform composition] --> [feature public construction/contracts]
                                 |
[feature adapters/UI] --> [application orchestration]
                                 |
                                 v
                         [pure domain transitions]
                                 |
                                 v
                      [immutable shared primitives]

No feature --> another feature implementation
No domain --> storage/network/UI/clock/RNG/runtime loader
```

The one exception to "no feature imports another feature" is the `Domain` types
and pure functions of a feature named in `depends_on`
([section 5.6](05-monorepo.md#56-allowed-dependencies)). Everything else
crosses through `Composition`.

A consuming feature defines the port it needs. Composition supplies a conforming
provider. Message schemas used by more than one language live in
`shared/contracts` with golden fixtures that every consumer must round-trip (CON-01). A public barrel that re-exports
private implementation is not a contract boundary.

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
