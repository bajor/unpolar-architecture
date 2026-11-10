---
type: Architecture View
status: Proposed
---
# Architecture foundation

**[design choice]** This foundation defines product invariants, repository ownership
and the minimum enforcement contract. Detailed interfaces follow separately.
Commands below are proposed protected-verifier interfaces, not installed gates.

## Independent product requirements

These identifiers name requirements independently of candidate tests and maps.
Changing an expectation requires human approval and its old/new wording.

| ID | Required behavior |
|---|---|
| REQ-AGENCY | Users define and confirm their filtering criteria; authors impose no universal censor or factual-truth authority. |
| REQ-PERSONAL | Starting-model choice and optional personal adaptation are independent. Training is explicitly opt-in. No mandatory manual annotation. |
| REQ-FEEDBACK | Minus records collection preference only, never a rhetoric/classification label. Undo reverses it. The system labels against user-confirmed criteria, excludes unreliable labels and skips inadequate training data. |
| REQ-REVEAL | Filtered content remains revealable. Stale asynchronous results cannot override reveal, disable or changed settings. |
| REQ-LOCAL | Inference stays local, with fail-open filtering and an explicit unsupported-device state. Premium services are outside V1. |
| REQ-CONSENT | iCloud synchronization grants no external-training consent. Each external destination requires explicit scoped consent; revocation prevents later unauthorized transfers. |
| REQ-MODEL | Switch and rollback activate a compatible model, tokenizer, calibration, runtime and policy tuple atomically. |

No model benchmark, threshold or supported device tier is validated by this design.

## Repository and module ownership

| Repository | One responsibility |
|---|---|
| unpolar-architecture, existing | Product requirements, decisions and verification specifications |
| unpolar, future | Product features, wire contracts, Apple/browser targets and self-hosted training |
| bajor/tools-configs, existing | Generic skills with pinned provenance/licenses |
| bajor/buildkite-pipelines, existing | Reusable pipeline/check implementations and protected verifier interfaces |

Application-specific verification skills, descriptors, tests and journeys stay
local. Consumers reference reviewed immutable shared pins, with no independently
maintained copies. App/trainer releases, locks, worker pools and signing authority
remain separate inside the product repository. This proposal creates no product repo.

```text
Legend: --> allowed dependency; / denotes a directory

unpolar/features/<feature>/
  domain/ application/ ui/ adapters/ contracts/ tests/ fixtures/

[platform composition] --> [published feature construction]
[feature construction] --> [feature UI and adapters]
[feature UI/adapters] --> [pure application] --> [pure domain]
[application/domain] --> [own contracts] --> [shared primitives]
```

```mermaid
flowchart TB
  P[Platform composition] --> F[Published feature construction]
  F --> UI[Feature UI and adapters]
  UI --> A[Pure application]
  A --> D[Pure domain]
  A --> C[Own contracts]
  D --> C
  C --> S[Shared primitives]
```

The text diagram is authoritative on Entire. Mermaid is a source counterpart for
viewers that render it; Entire displays that counterpart as source.

Each feature has one canonical root across languages, including private logic,
contracts, UI, state transitions, adapters, tests and fixtures. Its construction
entry lives in adapters and exposes only approved public types. Tests/fixtures may
reference their own feature internals. Registry-approved sibling imports may use
published contracts only, with an acyclic feature graph. Contracts depend only on
approved immutable primitives; domain/application may also use those primitives.
No domain/application dependency on UI, adapters, effectful callbacks or globals
is permitted. Only owned shared primitives and platform/generated composition
have justified locations outside features. Unknown ownership blocks acceptance.

Domain and application functions take validated immutable values and return new
state, decisions and typed effect descriptions. Scoped state owners in the
feature's adapters commit transitions and execute currently authorized effects.
Clocks, IDs, randomness and model outputs enter the core as explicit values.

**[assumption requiring qualification]** Static analysis will combine source/build
inventories, compiler-resolved edges and restricted pure-language subsets. Dynamic
imports, unresolved calls, mutation, aliases, symlink escapes, private re-exports,
cycles and false generated/vendor classifications must fail in restricted scopes.
The initial Swift, TypeScript and Python subsets need compiler/parser experiments;
this design claims neither universal purity proof nor complete dynamic call graphs.

## Mechanical verification contract

A protected policy outside candidate control owns applicability, required tests,
mutation criticality and job identities. Apple rows apply when explicit metadata
or actual targets identify Apple work. Unknown applicability blocks selection.
All product PRs require ownership, contracts, purity, comments, skills/CI and
evidence gates; property/mutation scopes come from independently required changed
behavior. Critical contract/state/privacy mutants must all be detected. Unclassified
survivors block; compile-invalid mutants and timeouts are never behavioral kills.

Each applicable row needs a protected implementation, passing baseline and a
failing fixture before corresponding product work begins. Missing gates block
product work. Local make targets may forward requests; they cannot authorize CI.
The future `verifier check --gate ID --revision SHA --profile PROFILE` interface
runs under the protected worker/control plane. SHA and PROFILE are authenticated
against the requested revision and approved policy, not accepted as authority.

| Rule | Mechanism | Proposed command (with authenticated revision/profile) | Gate | Evidence | Failure behavior |
|---|---|---|---|---|---|
| One feature owner and private directed dependencies | Complete registry/source/build inventory plus qualified resolved edges | verifier check --gate ownership-boundaries | ownership-boundaries | Owner map and dependency graph | Unknown/unowned/forbidden/cyclic edge blocks |
| Pure immutable domain/application | Restricted targets, resolved call/type rules and mutation/effect checks | verifier check --gate purity | purity | Core inventory and seeded violations | Hidden state, mutation, effect or unresolved restricted call blocks |
| Contracts and product requirements | Validated types, compatibility fixtures and independent user scenarios | verifier check --gate contracts-integration | contracts-integration | Requirement IDs, version pairs and observed outcomes | Invalid state, incompatible tuple or unauthorized effect blocks |
| Tests detect defects | Generated properties, replay/shrinking and valid semantic mutants | verifier check --gate properties-mutations | properties-mutations | Seeds, counterexamples, mutants and detecting assertions | Empty suite, critical or unclassified survivor blocks |
| Zero first-party source comments | Qualified syntax-aware trivia/docstring checks with protected exact legal/tool records | verifier check --gate comments | comments | Parser/version/source spans | Comment, suppression, unknown grammar or parse error blocks |
| Canonical skills and pipelines | External approved catalogs/digests and effective harness/module discovery | verifier check --gate skills-ci-policy | skills-ci-policy | Pins, provenance and loaded origin | Drift, shadowing or candidate promotion blocks |
| Official Apple tools | Negotiated xcrun mcpbridge interactively; native CLI unattended | verifier check --gate apple-tools-smoke | apple-tools-smoke | Tool/schema/destination and actual results | Missing capability/device or unexecuted required journey blocks |
| Evidence before admission | Independent job inventory and authenticated source/base/attempt collection | verifier check --gate evidence-admission | evidence-admission | Raw artifacts and host denial probes | Missing/stale/forged/empty/canceled or wrong-source evidence blocks |

Admission means the host's permission to merge. A green aggregate, queue name or
candidate-authored receipt cannot grant it. The trusted collector authenticates
every required job and attempt against the exact revision/base that will merge.

## Acceptance and known limits

1. Ownership: reject an unowned helper, aliased sibling import, dependency cycle
   and symlink escape; accept an own-feature test importing its domain.
2. Purity: reject a hidden clock, in-place input mutation and effectful callback.
3. Contracts: reject an invalid tuple, unauthorized destination transfer and stale
   result after reveal; requirements cannot be rewritten by a candidate map.
4. Tests: reject omitted features, empty selection and a surviving critical valid
   mutant. A compile error or timeout must not count as a detected behavior defect.
5. Comments: reject actual comments/docstrings beside valid URL and string literals;
   preserve required legal/tool bytes while missing exception approval blocks.
6. Shared policy: reject a skill plus lock rewritten together and hidden local copies.
7. Apple: reject substitution of an incompatible MCP, unavailable required device
   and launch-only smoke evidence; verify the official negotiated/CLI route.
8. Evidence: reject no-op CI, old bundles, wrong source/base/attempt, missing jobs
   and forged receipts through a real host admission test.

**[verified, documentation inspection]** Apple documents official external Xcode
access via xcrun mcpbridge. Installed capabilities still require negotiation.
[Apple source](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode).

**[unresolved]** iOS extension lifecycle/resources, model quality, device budgets,
real worker isolation and host non-bypass admission need executed experiments.
The containing iOS app is not assumed continuously running. Documentation links,
frontmatter, fences and diagram widths were checked locally; diagram rendering
and a protected documentation gate remain unavailable. This foundation implements
no product feature or operational verifier. Detailed typed contracts, full rule
coverage and bootstrap/Apple/evidence automation follow in separate review units.
