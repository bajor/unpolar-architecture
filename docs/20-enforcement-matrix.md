---
type: Architecture View
title: Mandatory enforcement and verification matrix
status: proposed
timestamp: 2026-11-09
---

# 20. Mandatory enforcement and verification matrix

**[design choice]** Every row below is a mandatory requirement for the applicable
repository or target. IDs remain stable when wording changes. The commands are
future local interfaces, not installed commands or successful checks in this
documentation repository. [Functional-core verification](27-functional-core-verification.md)
defines purity, property testing, mutation testing and their limitations.

## 20.1 Authority and command contract

**[design choice]** `make verify` runs the complete applicable local profile.
Its named targets below expose one reproducible interface. Profile selection comes
from approved repository metadata, detected targets and the trusted change-impact
analysis, including shared dependencies, deleted/renamed files and build inputs.
Unknown impact expands verification or blocks; it never implies no tests apply.

The selected canonical CI implementation is
[bajor/buildkite-pipelines](https://github.com/bajor/buildkite-pipelines).
Application repositories contain pinned references and application configuration,
not independently maintained pipeline implementations. Protected Buildkite jobs
invoke approved external verifier binaries/modules at exact revisions against
the candidate checkout. They do not trust a candidate's `make`, scripts, policy,
test selectors or expected-results files as the authority for passing a gate.
The proposed shared dispatcher must fail closed when its approved worker verifier
is absent; a dispatcher skeleton cannot substitute for implemented checks.

Each gate consumes signed external policy, independent requirement/scenario
inventories and its expected evidence schema. Implementation agents cannot approve
exclusions, suppress tests, grant not-applicable status, change baseline budgets,
promote policy or modify required host gates. An applicability exception requires
an existing independent approval bound to the rule, source/policy digest and
expiry/review date. Missing, stale, unknown, skipped or canceled mandatory work
remains nonpassing. Report infrastructure failure separately from product failure.

## 20.2 Structural, contract and agent controls

**[design choice]** Gate names are proposed Buildkite job keys. They are not
assumed native Entire check selectors. Evidence includes raw outputs and the
identity envelope in section 20.5; a source-authored assertion is not evidence.

| Rule ID and requirement | Enforcement mechanism | Future local command | Buildkite gate | Evidence | Failure behavior |
|---|---|---|---|---|---|
| OWN-01: Exactly one directory owns each feature and its source, tests, fixtures, UI, resources and adapters. | Complete inventory, canonical realpaths, approved feature registry and explicit shared/composition/generated exceptions. | `make verify-ownership` | `ownership` | File-to-owner inventory, registry and exception digests. | Reject unowned/duplicate files, aliases, symlink escapes or false shared/vendor classification. |
| OWN-02: Registered features equal actual packaged capabilities. | Generate registration from registry; compare source membership, targets and packaged assets. | `make verify-registration` | `registration` | Expected/actual feature and target lists. | Missing, duplicate, phantom or unregistered feature blocks. |
| DEP-01: Dependencies follow declared directions and expose private implementation only to its owner. | Compiler module access plus resolved Swift/TypeScript/Python import, re-export and build-graph analysis. | `make verify-boundaries` | `boundaries` | Resolved edges, exports, compiler diagnostics and graph digest. | Reject forbidden edges, sibling test access, dynamic bypass or unresolved analysis. |
| DEP-02: Feature/module dependency graphs are acyclic. | Cycle analysis over resolved source, generated and packaged dependency closure. | `make verify-boundaries` | `boundaries` | Complete graph and cycle witnesses. | Any prohibited cycle or missing graph coverage blocks. |
| PURE-01: Domain functions are pure with immutable explicit state and isolated effects. | Approved compiler targets, resolved call/type allowlists, AST checks, alias/input-mutation and effect-denial tests. | `make verify-purity` | `purity` | Owned core inventory, admitted calls/types, diagnostics and negative fixtures. | Hidden state, mutation, IO/clock/RNG access or unknown call blocks; types alone do not prove purity. |
| CON-01: Boundary contracts preserve validated invariants, explicit failures, retry/cancellation/idempotency and supported versions. | Schema/binding drift checks; version-pair conformance fixtures and released external-consumer tests where applicable. | `make verify-contracts` | `contracts` | Schema/fixture hashes, compatibility pairs, state-transition and consumer results. | Reject silent break, stale generated bindings, missing semantic tests or unsupported consumer version. |
| COM-01: No first-party source comments or inline suppressions. | Parser/trivia/token checks for Swift, TypeScript/JavaScript and Python; qualify shell/formal/other grammars before admission. Strings/URLs remain data; legal/tool records are externally approved. | `make verify-comments` | `comments` | Complete language/source inventory, parser versions, spans and exact legal exceptions. | Actual prohibited comment, unknown grammar, parse failure or reclassified source blocks; retain third-party legal protections. |
| SKL-01: Shared skills have one approved source, exact pins, intact attribution and discoverable local copies. | Approved catalog/lock comparison, per-file digests, license checks and fresh harness discovery probes for Claude Code, Codex, Pi and OpenCode. | `make verify-skills` | `skills` | Source commit, provenance, selected skill inventory and discovery results. | Missing/outdated pin, local drift, invalid path or unproved required discovery blocks. |
| BOOT-01: Existing/future executable repositories receive all applicable safeguards automatically. | Bootstrap state machine plus scheduled fleet audit combines explicit metadata, host inventory and actual project/target detection. | `make verify-bootstrap`; `make verify-fleet` | `bootstrap`; `fleet` | Repository/target inventory, platform match, skills, local verification skill/map, tooling and required-CI audit. | Missing policy/skill/check or metadata-target contradiction blocks bootstrap/admission; discovery failure reports incomplete audit. |
| REQ-01: Independent requirements control expected behavior. | Human-approved requirement/contract IDs and protected scenario inventory; compare candidate changes against that authority. | `make verify-requirements` | `requirements` | Requirement/scenario digests, changed expectations and independent approvals. | Candidate tests, maps or commit messages cannot authorize weaker behavior; unresolved disagreement blocks. |
| MAP-01: Every affected feature has a current verification map and executed mandatory evidence. | Source/dependency impact, input digests and application-local skill/map consistency checks; requirement-aware maintenance. | `make verify-feature-map` | `feature-map` | Affected-feature closure, owner/entry points, contracts, scenarios, debug/performance recipes and fresh results. | Missing feature, stale reference, edited verification date without execution or concealed regression blocks. |
| SIZE-01: Handwritten first-party files remain at most 1,000 lines. | Count every owned source/document file; exclude only approved generated/vendor/fixture classifications. | `make verify-size` | `size` | File/line inventory and controlled exclusions. | Oversize or unclassified/excluded first-party file blocks. |
| DOC-01: Architecture, ADRs, maps and provenance stay consistent and sourced. | Markdown/link/schema and index validation; claim/source presence checks plus independent review; diagram-format validation. | `make verify-docs` | `docs` | Link/index/schema results, document digests and source-review findings. | Broken reference, stale index, unsupported verified claim or required decision mismatch blocks. |

## 20.3 Functional, native and model controls

| Rule ID and requirement | Enforcement mechanism | Future local command | Buildkite gate | Evidence | Failure behavior |
|---|---|---|---|---|---|
| BUILD-01: Every required target compiles with strict checks and no new warnings. | Pinned compilers/type checkers; compare required target/configuration inventory. | `make verify-build` | `build`; `types` | Versions, SDK/configuration, target list and raw diagnostics. | Error, introduced warning or absent applicable target blocks. |
| LINT-01: Required formatting and linting pass without source suppressions. | Pinned format/lint rules from approved policy. | `make verify-lint` | `lint`; `format` | Tool/rule digests and diffs/diagnostics. | Unformatted source, violation or unapproved rule weakening blocks. |
| UNIT-01: Observable domain contracts have meaningful unit coverage. | Independent scenario inventory and behavioral tests of pure transitions and boundary decoding. | `make verify-unit` | `unit` | Executed test IDs, assertions, seeds where used and results. | Failed/missing mandatory scenario or empty selection blocks; coverage percentage alone cannot pass. |
| INT-01: Real boundaries and state owners cooperate correctly. | Integration tests for persistence, message authorization, sync, crash/replay and effect execution. | `make verify-integration` | `integration` | Versioned fixtures, side effects, logs and scenario results. | Contract mismatch, unsafe side effect or mocked-away required boundary blocks. |
| PROP-01: Domain invariants hold over generated values and sequences. | Qualified property/state-machine runners, shrinking and replay corpus in each applicable language. | `make test-properties` | `property-swift`; `property-typescript`; `property-python` | Property/generator inventory, budgets, seeds, shrunk failures and replay results. | Failure, excessive discarded cases, empty suite, missing runner or exhausted mandatory budget blocks. |
| MUT-01: Tests detect contract-critical behavioral defects. | Clean baseline then valid targeted mutations and seeded semantic defects. | `make test-mutation` | `mutation-swift`; `mutation-typescript`; `mutation-python` | Mutant patches, compiled status, selected tests and detecting assertions. | Critical survivor/unresolved mutant blocks; compilation failures, timeouts and crashes cannot inflate kills. |
| TEST-01: An implementation cannot weaken its own verification. | External policy and protected requirement/test inventory compare removed tests, scopes, generators, exclusions and budgets. | `make verify-test-policy` | `test-policy` | Before/after policy inventory and independent approvals. | Unapproved removal, changed oracle, empty selector or self-approved exclusion blocks. |
| FORM-01: Critical state-machine properties remain true to current implementation. | Qualified pinned model checker/SMT workflow, code-to-model mapping and broken-variant demonstration. | `make verify-formal` | `formal` | Property IDs, assumptions/bounds, atomicity map, checked-state logs and counterexamples. | Failed/unchecked property, stale mapping, missing tool or unapproved reduced scope blocks. |
| APPLE-01: Apple targets use official tooling for supported operations. | Approved interactive `xcrun mcpbridge` configuration/capability probe; official CLI receipts for unattended builds/tests/device/result/profiling operations. | `make verify-apple-tools` | `apple-tools` | Xcode/SDK/tool versions, discovered MCP schema and command receipts. | Silent MCP substitution, invented capability or unavailable required official workflow blocks; CI never requires interactive MCP. |
| SMOKE-01: Critical native user journeys work in an isolated real application run. | Official Apple CLI plus XCTest/Swift Testing/XCUITest and approved local verification skill. | `make verify-smoke` | `native-smoke` | Source/binary identity, action/result captures, native logs, screenshots and test-result bundles. | Launch/journey failure, missing side-effect proof or empty UI suite blocks; screenshot alone is insufficient. |
| DEBUG-01: Native fixes have a reproducible diagnosis and verified repair. | Approved Apple debugging workflow uses logs/crash reports, stack/LLDB inspection and applicable hang, concurrency or memory diagnostics with official supported tools. | `make verify-debug` | `native-debug` | Failed reproduction, device/build identity, diagnostic artifacts and repaired reproduction/regression results. | Unreproduced defect, unavailable required diagnostic capability or untested repair blocks the fix's verification claim. |
| DEV-01: Required OS/device/configuration combinations are verified. | Approved matrix: fast PR simulators; expanded scheduled/release compatibility; physical devices for hardware-dependent assertions. | `make verify-device-matrix` | `device-matrix` | Device/OS/screen/Safari/accessibility/language inventory, selected scenarios and outcomes. | Missing applicable configuration or unsupported simulator claim blocks; an agent cannot waive physical evidence. |
| SEC-01: Privacy, permissions and software/model supply chains meet independent policy. | Threat-based tests, consent/egress and secret checks, dependency/license scanning, artifact digest/signature and hostile-archive tests. | `make verify-security`; `make verify-privacy` | `security`; `privacy` | Threat/scenario IDs, permitted/denied network actions, scan outputs and artifact lineage. | Unauthorized capture/delivery, unsafe artifact, secret or unresolved policy violation blocks. |
| PKG-01: Release packages include only permitted code, dependencies, data and capabilities. | Inspect resolved dependency closure, signed app/extension archives, entitlements and distribution metadata; exclude trainer and future premium code from V1 app artifacts. | `make verify-packaging` | `packaging`; `release` | Archive contents, provenance, signing/entitlement and dependency inventories. | Trainer/cloud leakage, unapproved entitlement, invalid signing/package or bundled private data blocks. |
| PERF-01: Relevant native/model performance meets approved baselines. | Repeated controlled baseline/candidate runs using Instruments/xctrace and qualified physical hardware where required. | `make verify-performance` | `performance` | Raw traces, measured values/variability, device/OS/build/source/configuration and baseline origin. | Confirmed budget regression blocks; noisy/inconclusive result requires controlled rerun or independent disposition, never automatic baseline replacement. |
| ML-01: Classification quality is evaluated independently of training and personal preference labels. | Frozen independent eval splits, provenance/dedup checks, viewpoint/language/ambiguous/adversarial slices, override and rollback tests. | `make verify-model` | `model-assurance` | Model/data hashes, split lineage, FP/FN and calibration results with uncertainty and slice coverage. | Leakage, missing slice, rhetoric/preference conflation or unsupported quality claim blocks; no invented benchmark threshold. |

## 20.4 Admission, provenance and correction

| Rule ID and requirement | Enforcement mechanism | Future local command | Buildkite gate | Evidence | Failure behavior |
|---|---|---|---|---|---|
| TRUST-01: Required verification cannot be replaced by candidate-controlled code. | Separately approved verifier/pipeline revisions, protected worker configuration and signer isolation; candidate code runs without promotion/status/signing authority. | `make verify-ci-policy` | `ci-policy` | Policy/verifier/image identities, permission audit and allowed/denied fixture results. | Missing trusted verifier, unsigned/tampered job, uncontrolled environment or policy self-promotion blocks. |
| EVID-01: Evidence proves executed checks for the accepted revision and attempt. | Trusted external collection, immutable artifact digests, authenticated receipts, complete expected-job/scenario inventory and signed manifest validation. | `make verify-evidence` | `evidence`; `admission` | Section 20.5 envelope, raw outputs and retention receipts. | Wrong/stale SHA, replayed attempt, forged output, missing job or expired required evidence blocks. |
| MERGE-01: Admission covers the exact revision and current base that will merge. | Protected native host checks, blocking freshness, fresh independent approval and no implementation-identity bypass/direct push; reverify after head/base movement. | `make verify-admission`; `entire trail merge --dry-run --json` | `admission` plus native host gates | Candidate/base identity, accepted attempt, host gate snapshot and denial probes. | Missing result, changed revision/base, disabled gate or unproved atomic admission blocks; dry-run alone does not prove race-free merging. |
| COR-01: Recurring defects produce demonstrated prevention. | Correction workflow prefers architecture/pure immutable state, then types, deterministic gates and regression/property tests; skills/maps follow approved expectations. | `make verify-corrections` | `correction-sensitivity` | Defect class -> prevention -> check -> executed failing fixture and repaired baseline. | New prose without required prevention, surviving known defect or unverifiable improvement blocks closure. |

## 20.5 Evidence envelope and deny-case acceptance

**[design choice]** Every required result binds repository ID, full candidate and
base SHAs, source/binary hashes, verifier/policy/requirements/contracts/skills-lock
digests, worker image, tool versions, Buildkite build/job/attempt IDs, collector
nonce, scenario IDs, command arguments, exit status, timing, device/OS/configuration,
artifact hashes/locations, collector identity/signature and retention/privacy class.
Collectors and signing keys remain outside candidate-writable processes/storage.
Synthetic fixtures are the default; private screenshots, traces and logs require
controlled access and retention. Entire links the evidence and review provenance;
its transcript or reviewer score does not prove test execution.

**[verified]** Buildkite documents external enforcement and separate signing and
execution roles. Signatures do not protect mutable script contents or all worker
environment values. Native Entire integration reports overall pipeline checks,
not per-job proof. See [external controls](https://buildkite.com/docs/platform/security/enforcing-security-controls),
[signed pipelines](https://buildkite.com/docs/agent/self-hosted/security/signed-pipelines)
and [Entire integration](https://buildkite.com/docs/pipelines/source-control/entire).

**[design choice]** Each infrastructure gate needs a passing fixture and a
deliberately violating fixture before it can authorize product work. Required
adversarial probes include an alias import, unowned helper, hidden mutable state,
actual comment beside a URL string, modified skill plus rewritten local lock,
empty test selector, changed feature expectation, surviving semantic mutant,
weakened formal bound, replaced performance baseline, forged old test bundle,
removed CI step and wrong-SHA/missing/canceled result. The trusted verifier must
reject the violating case while the unchanged baseline passes. A self-authored
green report, no-op dispatcher or lint of an unexecuted workflow cannot satisfy it.

**[verified]** Entire's check guide and Buildkite's provider guide differ on check
selectors/default missing-result behavior; Entire also documents pre-install
missing-check exceptions. Resolve the actual reported selector with a controlled
run and prove missing/pending/failed/pre-install denial before enabling product
admission. [Entire check requirements](https://docs.entire.com/guides/ci/checks)
and [Buildkite provider behavior](https://buildkite.com/docs/pipelines/source-control/entire).

**Acceptance:** all applicable rules have approved implementations, exact-version
local and Buildkite executions, effective negative fixtures and retrievable signed
evidence. Missing worker/tool/device/gate capabilities remain explicit blockers.
This document establishes the contract, not operational verification results.
