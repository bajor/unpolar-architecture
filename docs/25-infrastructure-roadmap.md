---
type: Architecture View
status: Proposed
---
# 25. Infrastructure PR roadmap and automatic repository bootstrap

**[design choice]** This is a dependency-ordered infrastructure roadmap, not a
product implementation schedule. The user explicitly requested it. No product
features or premium services are implemented by this work. Do not merge PRs.

## 25.1 Review units and dependency order

Each row is a bounded review purpose. Split a row again if its description,
dependencies, implementation and tests exceed a 15-minute review. Target fewer
than 300 handwritten changed lines as a signal, never compress to meet it.
Upstream copied material is inventoried separately and its adaptation/legal
review still counts. A large draft is not made small by multiple commits.

| PR | Repository/purpose | Dependency | Reproducible acceptance before admission |
|---|---|---|---|
| A1 | Architecture: critique, repository/feature ownership and functional-core decision | Existing draft | No contradictory active ownership, user-intent preserved, indexed ADRs and link/diagram/source checks |
| A2 | Architecture: typed contracts, model/privacy state and compatibility | A1 accepted | Concrete cancel/retry/idempotency/state examples, mixed-version plan and adversarial review |
| A3 | Architecture: trusted CI/evidence, Apple/skill/bootstrap specifications | A2 accepted | Every mandatory rule maps to mechanism/command/gate/evidence/failure; unsupported capabilities explicit |
| B1 | buildkite-pipelines: inventory/ownership/dependency/purity/comment checkers, one language/scope per PR | A1/A2 decisions | Positive fixtures plus alias, hidden-state, actual-comment/URL and unsupported-parser denial; approved immutable verifier pin |
| B2 | buildkite-pipelines: contract/behavior/property/mutation adapters | B1 + actual verification fixture | Baseline tests, seeded semantic defects, empty-suite denial and invalid-mutant classification for each selected language |
| C0 | tools-configs: reusable package byte audit | Independent artifact schemas | Correct inventory/license, changed/missing/extra/tampered payload and symlink denial; no authentication claim |
| C1 | tools-configs: pstack workflow adoption and provenance | A3 design; independent of C2 | Exact upstream/digests/MIT, explicit invocation preserved, adaptation and validator-compatibility evidence |
| C2 | tools-configs: six adapted Apple verification skills | A3 design; independent of C1 | Attribution/integrity/reference checks; on-Mac capability canaries remain a prerequisite for operational promotion |
| D1 | buildkite-pipelines: shared-skill selection/sync and discovery audit module | C1/C2 approved releases | Atomic pinned copy/update, preserved local skills, wrong-pin/drift/license/discovery denial, reviewable update PR |
| D2 | buildkite-pipelines: bootstrap/fleet inventory and platform profiles | D1 + B1 | Metadata plus real target detection, newly added Apple target auto-selects profile, missing safeguard blocks enrollment |
| E | Future unpolar bootstrap: metadata, target boundaries, local verification draft/map, concise AGENTS and generated harness imports | D2 | No floating pins, no manual-copy dependency, feature registry and required CI enrolled; draft verification clearly blocked until runnable canary |
| F1 | buildkite-pipelines: reusable verification dispatcher | Can be reviewed independently now | Authenticated backend protocol design plus request/failure tests; adapter alone grants no authority; missing real backend is nonpassing |
| F2 | Protected coordinator, worker policy and evidence service | B/D + F1 | Removed job/no-op/forged result/wrong SHA/missing check denial with trusted raw evidence; signing and execution identities isolated |
| F3 | Native Entire/GitHub admission integration and retention | F2 + actual host settings | Real check selector, pre-install/missing/canceled/base-change denial; no implementation-identity bypass; exact candidate atomicity proven |
| G | Native infrastructure verification fixture and Mac pools | E + F2 | Official build/test, expected nonempty xcresult, live smoke, fail-before/fix-after debugging, wrong-destination denial |
| H1 | Physical performance baseline and comparator | G + approved device inventory | Repeated comparable samples, trace evidence, deliberate latency/allocation defect detection, noise/inconclusive policy |
| H2 | Relevant formal model and code conformance | B2 + real transition fixture | Explicit assumptions/bounds/source map, full property run and broken-real-code counterexample |
| I | First product feature | Applicable B through H safeguards operational | Requirements/contracts/local map before implementation, independent current evidence, no missing mandatory feature gates |

Only the applicable safeguards must exist for a real target. Do not provision an
unused cloud service or broad formal framework. Infrastructure can use a minimal
synthetic verification target to prove tooling before product features; an empty
repository's draft skill cannot claim a completed live journey. Device-dependent
release promises remain blocked until the required hardware evidence exists.

A comprehensive architecture draft exceeds one review unit. Keep the existing
architecture change as a draft while preparing the coherent A1/A2/A3 publication
sequence; do not publish it as a final 15-minute review without splitting. Under
the repository agreement, dependent branches start after their prerequisites merge.
Because this task forbids merges, later dependent PRs remain exact specifications,
not falsely claimed created PRs. The independent skill and dispatcher changes are
published separately after the user confirmed commits. A1 is published as a
self-contained foundation; A2/A3 remain planned until their prerequisites merge.

## 25.2 Published draft review units

| Local branch | Bounded purpose | Published draft |
|---|---|---|
| architecture-blueprint-v1 | Complete target reference, not merge-ready | [Reference change](https://entire.com/et/unpolar/-/trails/1/changes/unpolar-architecture/1) |
| docs/verification-foundation | A1: six documents, 243 additions/9 deletions after review | [Foundation change](https://entire.com/et/unpolar/-/trails/1/changes/unpolar-architecture/2) |
| infra/skill-package-audit | Reusable inventory/hash/license checker and defect fixtures | [tools-configs #88](https://github.com/bajor/tools-configs/pull/88) |
| infra/unpolar-pstack-verification | Application verification creation/maintenance pair | [tools-configs #85](https://github.com/bajor/tools-configs/pull/85) |
| infra/pstack-formal-verification | Formal creation/maintenance pair | [tools-configs #89](https://github.com/bajor/tools-configs/pull/89) |
| infra/pstack-correction | Correction and scoped absolute-comment workflow | [tools-configs #90](https://github.com/bajor/tools-configs/pull/90) |
| infra/unpolar-apple-verification | Apple build/archive/export/release workflow | [tools-configs #86](https://github.com/bajor/tools-configs/pull/86) |
| infra/apple-debug-smoke | Apple debugging/smoke/device workflow | [tools-configs #91](https://github.com/bajor/tools-configs/pull/91) |
| infra/apple-performance | Instruments/XCTest performance comparison workflow | [tools-configs #92](https://github.com/bajor/tools-configs/pull/92) |
| verification-first-orchestration | Shared verification request template/check and tests | [buildkite-pipelines #15](https://github.com/bajor/buildkite-pipelines/pull/15) |
| fix/pii-phone-token-boundaries | Separate shared phone-scanner regression fix | [github-workflows #9](https://github.com/bajor/github-workflows/pull/9) |

No current unpolar application/native repository exists. Application AGENTS and
local verification installation therefore remain the exact bootstrap below.
The six skill groups touch disjoint canonical directories. The package auditor
is separate reusable infrastructure, not duplicated in each group. Complete
upstream licenses and generated provenance are inventoried separately from the
workflow prose. No personal worktree or remote URL was overwritten.

The current shared PII scanner mistakes decimal substrings in hashes for phones.
Skill CI remains blocked until its separate fix is approved and deployed, then
rerun at the exact skill heads. The fix changes token boundaries and tests real
recognized formats beside hashes; it does not exempt provenance files or weaken
checks inside skill PRs. No automatic merge or policy promotion is authorized.

## 25.3 Bootstrap state machine

```text
Legend: --> completion prerequisite; blocked = not admitted for product work

[discovered] --> [classified] --> [pinned safeguards staged]
                                      |
                           [checks + canaries + denial tests]
                                      |
                         [reviewed and admitted] or [blocked]
```

```mermaid
stateDiagram-v2
  [*] --> Discovered
  Discovered --> Classified
  Classified --> SafeguardsStaged
  SafeguardsStaged --> Validated
  Validated --> Admitted: independent approval
  SafeguardsStaged --> Blocked: missing capability or failed check
  Validated --> Blocked: failed denial or host gate
```

1. The trusted bootstrap actor obtains repository identity and intended ownership
   scope from host inventory. Read its existing files/remotes/configuration first.
   New repository creation or Entire/auth setup is not an implicit side effect.
2. Combine approved metadata with actual targets: Xcode projects/workspaces,
   Swift package platform/product definitions, Safari extension identifiers and
   entitlements, native manifests, generated build inputs and browser/trainer
   packages. Detect metadata contradictions; naming conventions are not authority.
3. Create the single-feature-root layout and pure/effect target graph. Record
   compiler/parser/language coverage and explicit shared/composition ownership.
   Set release artifact closures so training code cannot enter Apple bundles.
4. Select approved generic skills by actual platform profile. Apple targets require
   all six Apple workflows plus applicable verification/correction/formal skills.
   Non-Apple targets do not install Apple tooling. Pin source/catalog/digests.
5. Install canonical local payloads with licenses/provenance and generated harness
   discovery links/imports. Preserve unrelated configuration. Configure official
   Apple MCP through the supported harness schema only where a Mac/Xcode target
   is available and authorized; no redundant server or XcodeBuildMCP fallback.
6. Initialize a repository-owned verification draft and generated feature-map index.
   Create feature-local scenario sources with independent requirement IDs. Once
   an infrastructure canary is runnable, explicitly execute pstack creation's
   doctor/launch/journey/evidence/cleanup proof. Until then status is blocked.
7. Install pinned shared-pipeline reference and declarative repository profile.
   Provision approved worker verifier/policy externally; candidate code cannot
   install its own authority. Register required host checks and freshness/review.
8. Execute ownership/registration/purity/comments/contracts/build/test/property/
   mutation/map/skill/privacy/evidence checks appropriate to the canary target.
   Demonstrate the mandatory negative cases from sections 20, 24 and 27.
9. On Apple workers, qualify exact Xcode/MCP tools, CLI builds/results, simulator
   and required physical rows. Missing required capability is blocked, never skip.
10. Confirm host missing-result and wrong-revision denial, evidence access/retention,
    independent review and periodic audit registration. Record signed bootstrap
    receipt with source/policy/tool/profile identities. Only then admit product work.

## 25.4 Permanent propagation and fleet audit

The audit's scope is configured repository IDs/projects/organizations, not a glob
of repository names. Discover GitHub metadata and repository trees through its
API and Entire project repositories through the installed CLI. Record pagination,
permission failures and unavailable hosts. Compare approved metadata with actual
project/target detection for every in-scope repository, including future ones.
An empty accessible result does not prove there are no repositories on another host.

The audit reports per repo: platform/target mismatch; missing/outdated shared
skills; local payload/lock drift; missing legal metadata; invalid discovery links;
wrong effective harness/MCP provider; missing local verification skill/map;
missing official Apple policy/tool pin; missing CI modules/required host checks;
stale evidence; unauthorized baseline or exception changes. Source/generated
project detection coverage itself is audited so a new build format cannot hide
an Apple target. Unknown target format requires qualification or blocks admission.

Trigger on bootstrap, project/manifest or shared-catalog changes and the scheduled
full inventory. A trusted updater opens a reviewable repair PR with applicable
skill/pipeline pins and evidence. It never rewrites local app scenarios, merges
itself or marks inaccessible repositories current. Existing unrelated Apple
projects are not modified by this unpolar task; enrollment requires declared scope.

**Acceptance:** bootstrap of a synthetic Apple repo installs all required skills,
policy and checks automatically; the non-Apple fixture installs no Apple profile;
a subsequently added Safari/native target causes automatic profile reassessment;
missing/drifted/obsolete/misclassified/unverified states remain blocked. No manual
recollection or copied pipeline body is required for future repositories.
