---
type: Architecture View
status: Proposed
---
# Architecture foundation

**[design choice]** This review unit defines the stable foundation; detailed
contracts and operational infrastructure follow in separate units. All commands
below are proposed interfaces, not installed verification or executed product tests.

## Product invariants

Users control their own reversible filtering. The authors do not impose a universal
censor or claim factual verification. Starting-model choice and personal training
are independent. Users mark minus/undo; the system labels against confirmed
criteria and excludes unreliable/insufficient data. No mandatory manual annotation.
Inference stays local and fails open. iCloud sync is not external-training consent.
Premium services are excluded from V1. No benchmark or device tier is validated.

## Repository and state ownership

| Repository | One responsibility |
|---|---|
| unpolar-architecture, existing | Product requirements, decisions and verification specifications |
| unpolar, future | Product features, wire contracts, Apple/browser targets and self-hosted training |
| bajor/tools-configs, existing | Generic skill implementations with pinned provenance/licenses |
| bajor/buildkite-pipelines, existing | Reusable pipeline/check implementations and protected verification interfaces |

Application-specific verification skills, descriptors, tests and user journeys
stay local. Shared skill/pipeline updates use reviewed immutable pins, not floating
branches or independently edited copies. App/trainer releases, dependency locks,
worker pools and signing authority remain separate even within one product repo.

```text
Legend: --> allowed dependency; / denotes a directory

unpolar/features/<feature>/
  domain/ application/ ui/ adapters/ contracts/ tests/ fixtures/

[platform composition] --> [feature public contracts/construction]
[feature adapters/UI] --> [application] --> [pure domain]
[pure domain] --> [approved immutable shared primitives]

No feature --> sibling implementation
No pure domain --> storage/network/UI/ambient clock or randomness
```

```mermaid
flowchart TB
  P[Platform composition] --> F[Feature public surface]
  F --> A[Application]
  UI[Feature adapters and UI] --> A
  A --> D[Pure domain]
  D --> S[Immutable shared primitives]
```

A feature has exactly one canonical root containing all feature-specific logic,
UI, state transitions, adapters, contracts, tests and fixtures across languages.
Only explicitly owned shared primitives and platform/generated composition may
live elsewhere. The compiler/build graph, not a directory naming convention,
determines actual membership and dependency direction. Reject aliases, symlink
escapes, private re-exports, cycles and false generated/vendor classification.

Domain functions take validated immutable inputs and return immutable decisions
and typed effect descriptions. Persistent state is explicit data, not hidden
mutable globals/singletons. Scoped shell owners commit transitions and execute
currently authorized effects. Clocks, IDs, randomness and model outputs are
explicit values; passing an effectful callback into the core does not make it pure.

## Mechanical verification contract

Each applicable row needs a protected implementation, passing baseline and a
meaningful failing fixture before it authorizes product work. CI uses an approved
external verifier/policy, not candidate-controlled make/scripts as its authority.

| Rule | Mechanism | Proposed command | Gate | Evidence | Failure behavior |
|---|---|---|---|---|---|
| One feature owner and private directed dependencies | Complete registry/source/build inventory plus compiler-resolved AST edges | make verify-ownership; make verify-boundaries | ownership; boundaries | Owner map and resolved graph | Unknown/unowned/forbidden/cyclic edge blocks |
| Pure immutable domain | Restricted compiler targets, resolved call/type rules and mutation/effect checks | make verify-purity | purity | Core inventory and seeded violations | Hidden state, mutation, effect or unresolved call blocks |
| Contract and product invariants | Validated types, compatibility fixtures and independent behavioral scenarios | make verify-contracts; make verify-integration | contracts; integration | Input/version pairs and observed outcomes | Invalid state, unsupported compatibility or unauthorized effect blocks |
| Tests detect defects | Generated properties, shrinking/replay and valid targeted semantic mutants | make test-properties; make test-mutation | properties; mutations | Seeds, counterexamples, mutants and detecting assertions | Empty/missing suite or critical survivor blocks; compile errors are not kills |
| Zero first-party source comments | Qualified syntax-aware token/trivia/docstring checks with exact legal/tool records | make verify-comments | comments | Parser/version/source spans | Comment, suppression, unknown grammar or parse error blocks |
| Shared skills and pipelines stay canonical | Approved source/catalog/digests and effective harness/module discovery | make verify-skills; make verify-ci-policy | skills; ci-policy | Pins, provenance, loaded origin and module inventory | Drift, shadowing or candidate promotion blocks |
| Official Apple tools where applicable | Negotiated xcrun mcpbridge interactively; native CLI unattended | make verify-apple-tools; make verify-smoke | apple-tools; native-smoke | Tool/schema/destination and actual result bundle | Missing capability/device or unexecuted required journey blocks |
| Evidence precedes admission | Independent requirements/job inventory and authenticated exact-source/base/attempt collection | make verify-evidence; make verify-admission | evidence; admission | Raw outputs, artifact digests and host denial probes | Missing/stale/forged/empty/canceled or wrong-revision evidence blocks |

## Acceptance and known limits

Demonstrate rejection of an unowned helper, aliased sibling import, hidden clock
read, actual comment beside a URL string, omitted feature, empty test selection,
critical semantic mutant, rewritten skill+lock, no-op CI and old result bundle.
A diagram, agent assurance or green aggregate result is not executed evidence.

**[verified, source/help inspection]** Apple documents official external Xcode
access via xcrun mcpbridge. The actual installed capabilities must be negotiated;
no live Mac toolchain was available for this design.
[Apple source](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode).

**[assumption / unresolved]** iOS native-extension inference lifecycle/resources,
model quality, thresholds, physical performance, real verifier/worker isolation and
host non-bypass admission require actual experiments. The containing iOS app is
not assumed continuously available. Follow-up architecture units define typed
async/privacy/model contracts, full rule coverage, Apple profiles, skill/bootstrap
and evidence automation. This foundation implements no product feature or gate.
