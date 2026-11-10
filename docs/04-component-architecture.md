---
type: Architecture View
status: Proposed
---
# 4. Feature ownership and component architecture

**[design choice]** All feature-specific implementation lives under exactly one
`features/<id>/` root in the product repository. Technical layers exist within
that feature. Pure domain functions receive immutable values and return immutable
results. [Functional-core rules](27-functional-core-verification.md) apply to
all first-party product languages.

## Ownership and volatility

| Feature | Responsibility and state authority | Private adapters and UI |
|---|---|---|
| `content-filtering` | Extraction identity, inference requests, pure presentation policy, ephemeral bounded classification cache and per-page generations | Site DOM adapters, Safari message adapters, dim/reveal UI, inference runtime port |
| `feedback-collection` | Bounded captures, mark/undo causal events, transactional local capture/outbox | Minus/undo UI, process-safe App Group persistence, capture validation |
| `filter-settings` | User criteria, thresholds, enable/reveal rules and immutable revision transitions | Settings UI, preference persistence port |
| `model-management` | Artifact validation, selected starting model, staged activation and device-local rollback generation | Model selector, archive reader, runtime loader, artifact source |
| `device-sync` | Account-partitioned synchronization, cloud receipts, export snapshots and consent-bound delivery | CloudKit, file/HTTPS sink, sync/export UI, credential access |
| `local-training` | Deduplication, automatic labeling, split membership, training, calibration and evaluation records | Local CLI, basal runtime, file ingest and artifact production |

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

```mermaid
flowchart TB
  R[Platform composition] --> P[Feature public surfaces]
  UI[Feature UI and adapters] --> A[Application orchestration]
  P --> A
  A --> D[Pure domain transitions]
  D --> S[Immutable shared primitives]
```

A consuming feature defines the port it needs. Composition supplies a conforming
provider. Cross-feature value schemas used in multiple runtimes have one explicit
owner and generated contract-only packages. A public barrel that re-exports
private implementation is not a contract boundary.

## Mechanical colocation enforcement

1. The approved feature registry maps each ID to exactly one canonical realpath.
   It inventories source, tests, resources, fixtures, migrations and build inputs.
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
training dependencies into the signed app must fail the trusted structural gate.
Concrete commands and evidence are in [section 20](20-enforcement-matrix.md).
