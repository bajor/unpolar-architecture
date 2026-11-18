---
type: Architecture View
status: Proposed
---
# 20. Enforcement: gates, hooks and protected paths

**[design choice]** Every mandatory rule has a mechanism that fails mechanically.
Performance rules are correctness rules ([ADR-0024](adr/0024-performance-as-correctness.md)):
the MODEL and PERF gates below fail a change the same way a failing test does.
The same `make` targets run in the agent harness, in git hooks and in Buildkite,
so a change that passes locally passes CI unless a CI-only step (simulator,
physical device, mutation testing or formal model checking) finds a problem.
AGENTS.md text is guidance; a rule without a gate in this table is not enforced.

## 20.1 Threat model

The coding agent is **careless, not malicious**. The failures to prevent:

1. Code that compiles but is wrong (missed edge case, stale async result).
2. Weakening a check to get green: deleting a test, loosening a lint rule,
   adding a suppression, lowering a budget, skipping a module.
3. Scattering logic: a helper outside its feature, a duplicate implementation,
   an undeclared cross-feature import.
4. Claiming success without running checks.
5. Unrelated edits and new dependencies nobody asked for.

Out of scope: an agent forging CI results. The mitigation is credentials, not
custom infrastructure. Agent tokens cannot unblock Buildkite block steps, change
pipeline settings, approve trails or merge. No trusted planner, evidence
collector or signing service is built
([ADR-0020](adr/0020-careless-agent-threat-model.md)).

## 20.2 Layers

```text
Legend: --> runs before; every layer calls the same make targets.

[agent harness hooks] --> [git pre-commit] --> [git pre-push]
                                                     |
                                                     v
                     [Buildkite PR build: same tasks + macOS + devices]
                                                     |
                                                     v
                 [protected-path block step (human)] --> [trail merge gate]
```

| Layer | Runs | Purpose | Bypass handling |
|---|---|---|---|
| Harness `Stop` hook | `make check-fast` | Agent cannot end a turn with failing fast checks | CI still runs everything |
| `pre-commit` | `make check-fast` on staged modules | Seconds; format, lint, ownership, graph, comments | `--no-verify` denied by harness hook; CI repeats |
| `pre-push` | `make check` on the affected closure | Minutes; tests, types, properties, contracts | CI repeats; push saves Buildkite minutes only |
| Buildkite PR | Same tasks plus macOS simulator, device lab | Authority for merge | Required check on the trail |
| Block step | Human unblock when protected paths change | Stops self-weakening | Only the maintainers team can unblock |

Local hooks never run a gate that CI does not run. A local pass is a cost
optimization, not evidence; Buildkite is the merge authority.

## 20.3 Gate catalog

Stage: C = pre-commit, P = pre-push, B = Buildkite PR, N = nightly, R = release.
All commands are proposed `make` targets in the product repository.
`make check` selects the section 32 targets below for device-sync, local-training,
model-management, Apple adapters and shared-contract changes and their affected
closure. Release mode runs applicable section 32 gates, including APP-01. Schema and
policy changes are protected inputs, not a way to skip the consuming modules.

**[design choice]** The protected registry's `target_release` selects the
[roadmap scope](25-roadmap.md#254-releases-after-bootstrap), cumulatively:

| First required | Gate cases |
|---|---|
| R1 | Repository/build gates; consent, site activation, local capture/undo/removal, local capture FORM-01, BUDGET-04, privacy, storage, licensing of bundled tokenizer assets, collection performance including PERF-09 and Apple submission |
| R2 | MODEL gates, inference PERF-01/PERF-08 and BUDGET-01 to BUDGET-03; model TOK-01, CAT-01 decision policy, CON-02 model schema and SEC-02 downloads; model activation FORM-01 |
| R3 | Sync/export cases of PAIR-01, VIEW-01, PRIV and SEC gates; DATA-01, CON-02 datasets, training cases of MODEL-04/TOK-01/CAT-01/BUDGET-01, TOOL-01 and sync FORM-01 |

Mixed gates run their shipped cases, not empty placeholder suites. Local and CI
selection use the same scope; future cases are not reported as passing. All
applicable budgets must be measured; unused inference budgets may remain null
in R1. A scope change needs the protected-path review, not an environment override.

**[design choice]** The protected bootstrap introduction plan from task 001 maps
current checks to actual source/targets. Foundation validation is not full R1
readiness; adding a consuming target introduces its gates before that target
merges. GEN-01 covers every currently applicable stage-B case, and the release
gate independently requires complete R1 coverage. The first merge already has
connected CI and human protection ([section 24.7](24-buildkite-automation.md#247-entire-integration)).

| ID | Rule | Mechanism | Command | Stage |
|---|---|---|---|---|
| OWN-01 | Each tracked file has exactly one owning module | Registry prefix match (section 5.5) | `make check-fast` | C P B |
| DEP-01 | Declared deps equal real imports; allowed edges and layers of [section 5.6](05-monorepo.md#56-allowed-dependencies); no cycles | `tools/repo check-graph` over SwiftPM targets (one per layer), TS and Python import data; fixtures: a feature importing another feature's `Application`, `Adapters`, `UI` or `Composition` fails, an import of an undeclared feature's `Domain` fails, `platform/*` and `perf` importing anything but `Composition` and `shared/*` fails | `make check-fast` | C P B |
| PURE-01 | Domain and Application are pure | Target deps; SwiftLint custom banned APIs; ESLint `eslint-plugin-functional` and `no-restricted-globals`; ruff banned-api | `make check-fast` | C P B |
| FMT-01 | Formatting | `swift-format`, Prettier, `ruff format --check` | `make check-fast` | C P B |
| LINT-01 | Strict lint, no inline disables | SwiftLint strict; ESLint `typescript-eslint` strict-type-checked with `noInlineConfig`; ruff with `--ignore-noqa` | `make check-fast` | C P B |
| TYPE-01 | Strict compile, zero warnings | Swift 6 mode, complete strict concurrency, warnings as errors; `tsc --strict` plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`; pyright strict | `make check` | P B |
| CMT-01 | Zero first-party comments and suppressions | Section 20.5 checker | `make check-fast` | C P B |
| SIZE-01 | Hand-written files at most 1,000 lines | Line count over owned files | `make check-fast` | C P B |
| GEN-01 | Generated files match their generator; every applicable gate with stage B has a PR step | Regenerate and diff (`steps.yml`, harness links, the site catalog and the manifest's content-script entries from `tools/repo gen-sites`, [section 6](06-plugin-architecture.md#site-plugins)). `tools/repo gen-steps` reads this table and release scope, writes the gate IDs each step runs into its label, and fails when an applicable stage-B gate has no step | `make check-fast` | C P B |
| SKL-01 | Vendored skills match `skills.lock.json` | Tree hash per skill ([section 21](21-skills.md)) | `make check-fast` | C P B |
| SKL-02 | A change that modifies, deletes or renames an existing verification skill touches only skill files and the lock, and passes only after a maintainer approves it | `tools/repo check-verification-skills` against the `verification_skills` patterns fails a mixed change; staged diff in pre-commit, merge base elsewhere; the protected-path block holds a skill-only change for a maintainer | `make check-fast` | C P B |
| HYG-01 | No secrets, model weights or datasets in git | Shared plugin `secrets` and `repo-hygiene` checks | `make check-fast` | C P B |
| TEST-01 | Unit and integration tests pass for the affected closure | `swift test`, `vitest`, `pytest` per module | `make check` | P B |
| PROP-01 | Domain transitions satisfy their properties | Property tests ([section 27](27-functional-core-verification.md)) | `make check` | P B N |
| CON-01 | Swift and TypeScript agree on every message | Both decode and re-encode every golden fixture in `shared/contracts` | `make check` | P B |
| TRACE-01 | Every delivered requirement portion has tagged coverage; no unknown REQ tags | Parse the sole REQ table, roadmap release portions, current module requirements and test tags; future portions cannot satisfy current coverage | `make check` | P B |
| TINV-01 | Tests are not silently removed | Compare test inventory with merge base; removal is a protected change | `make check` | P B |
| MUT-01 | Tests detect behavior changes | Mutation on changed domain files: Stryker incremental (TS), mutmut (Python), muter (Swift, after qualification) | Buildkite step | B N |
| APL-01 | App and extension build and pass tests | `xcodebuild build test` on simulator destinations | Buildkite step | B |
| SMK-01 | Core journeys work in Safari | XCUITest journeys on simulator | Buildkite step | B N |
| MODEL-01 | Model artifact within its profile cap (iOS 32 MB, macOS 900 MB; [section 29.3](29-device-performance.md#293-budgets-and-hard-caps)) | `tools/repo check-models` reads each model manifest and `perf/budgets.yaml` | `make check-fast` | C P B |
| MODEL-02 | The built app contains no model bytes over the cap | Measure model resources in the built `.appex` and app bundle | Buildkite step | B R |
| MODEL-03 | The app refuses an oversized, wrong-profile or wrong-contract model, bundled or user-imported (REQ-USER-MODELS) | `ArtifactValidation` tests reject over-cap, wrong-profile, wrong-contract and wrong-request-budget manifests (BUDGET-02); app-owned checks need no training CLI or producer report; an import journey in SMK-01 activates a valid fixture model from a file; `PreparationStamp` tests: a stamp that differs in any one field yields `NeedsPreparation`, the handler maps nothing and returns `Unavailable(needsPreparation)`, and a stamp-less artifact is never mapped; an SMK-01 update journey installs build N, prepares, installs build N+1 without launching the app, sees pages unchanged and the status ask to open the app, then launches the app and sees classification resume | `make check` | P B |
| MODEL-04 | The project's pipeline trains only the Mac model and derives every iOS model from it (REQ-ONE-TRAINING); the Mac screens only with an encoder derived from its model (REQ-USER-MODELS) | `tools/repo check-models` fails a project `ios-encoder` manifest without `derived_from`, recipe and derivation record digests, or with a training dataset; the `DerivationRun` input type has no label field (pyright strict); `ArtifactValidation` tests reject a student with missing or unknown lineage; `ActivationTransition` tests run the Mac model unscreened when no encoder's derivation record names it, and change one platform's model without changing the other's | `make check-fast`, `make check` | C P B |
| MODEL-05 | Converted models are numerically valid | `tools/repo check-artifact` runs each converted model on fixture inputs for every compute unit its profile allows: every output finite, maximum absolute difference from CPU at most 0.01 (M-2026-11-11 measured at most 0.0018); the app's native category head, applied to the runtime's last-token hidden state, matches the artifact's reference head outputs on the same fixtures within the same tolerance; R3 checks the framework against those fixtures too | Buildkite step (host); device lab | B N R |
| PERF-01 | Inference within device budgets, including peak handler footprint under the profile cap | On-device engine benchmark under the validation protocol ([section 29.8](29-device-performance.md#298-validation-protocol-and-pass-or-fail)): fresh process per case, kernel `ledger_phys_footprint_peak`, 3 consecutive completions, matched kernel record for any termination. The Mac corpus is complete requests (wrapper and post) at the model's `request_token_limit` (the worst case) and at the median, in passes of its `parallel_sequences`; the result records `pass_latency_p95_ms` (section 30.10) | Buildkite step | B N R |
| PERF-02 | Browsing session within energy and responsiveness budgets | Safari scroll session on physical devices | Buildkite step | N R |
| PERF-03 | Declared memory charge fits the profile cap | Steady entries plus the largest transient entry of `perf/memory-ledger.yaml` at most the cap; mapped file bytes are not summed; caches must use the shared bounded cache type with a ledger entry | `make check-fast` | C P B |
| PERF-04 | Content and background scripts within byte caps | Bundle size from the build metafile; each site plugin's content script has its own cap, because it is injected into every page of its site, including while the site is off ([section 6](06-plugin-architecture.md#activation-on-a-page)) | `make check-fast` | C P B |
| PERF-05 | No known slow patterns on hot paths | Lint rejects `sendNativeMessage` outside the batching module, `scroll` event listeners where `IntersectionObserver` applies, synchronous model or file reads in the handler (`Data(contentsOf:)` on model paths), unbounded collections named as caches, and `Timer` use in the extension | `make check-fast` | C P B |
| PERF-06 | Work per page stays bounded | Deterministic fixture tests with a fake native bridge and a synthetic 200-item feed assert: maximum native messages (at most one revision check per visibility change and none otherwise once the site states are held), items classified before scrolling (visible plus prefetch window), zero re-classification of unchanged items after DOM mutations, 100% cache hits on revisit, and tokens per item at most the cap | `make check` | P B |
| PERF-07 | No large host-side regressions | XCTest `measure` for tokenizer, model and redactor on the Buildkite Mac against the latest `main` baseline on the same host | Buildkite step | B N |
| PERF-08 | Runtime settings stay inside the measured envelope; weights are never copied | Typed `RuntimeSettings` per profile built only from the envelope in `perf/budgets.yaml`; unit tests reject Core ML `cpuAndGPU` or `all` on iOS, llama.cpp repacking on, memory mapping off, `mlock` on, a split KV cache with more than one sequence, and shapes or sequence counts outside the envelope ([section 30.2](30-inference-placement.md#302-shared-design)) | `make check` | P B |
| PERF-09 | No unverified R1 performance regression before publication | [Section 29.8.1](29-device-performance.md#2981-r1-pre-publication-regression-check) baseline/candidate comparison on all required physical devices; validate scope, exact identities, measured budgets, required rows and exploratory record. Missing/inconclusive applicable evidence or a reproduced excess fails; docs-only/pre-app non-applicability needs affected-path proof | `make check-r1-performance`; pre-push hook and generated device-lab job | P B N R |
| BUDGET-01 | No request is longer than its model's `request_token_limit`, no request carries instruction text, and no batch is larger than the context it runs in (REQ-REQUEST-BUDGET) | Golden fixtures and property tests, described below the table: Swift (`InferencePort`) and Python (`local-training`) build requests from the same `shared/contracts/request` fixtures, get identical token IDs, and stay within the limit and `n_ctx` | `make check` | P B |
| BUDGET-02 | Every Mac model carries a valid request budget bound to its tokenizer and wrapper version, a category head with one row per category, and ships no prompt (REQ-REQUEST-BUDGET) | `tools/repo check-models` recomputes `wrapper_tokens`, `request_token_limit` and `parallel_sequences` from the manifest and fails on a missing budget, a mismatch, a broken invariant of [section 30.10.2](30-inference-placement.md#30102-the-budget-record), a head whose row count differs from the category list, a derivation record whose screen pass share is above `screen_pass_share_max`, or any rubric, question or instruction text in the manifest; `ArtifactValidation` repeats it before activation (MODEL-03) | `make check` | P B R |
| BUDGET-03 | No budget number exists without a measurement (REQ-REQUEST-BUDGET) | `tools/repo check-models` fails a non-null `request_budget` value in `perf/budgets.yaml` that does not cite an existing record under `docs/measurements/`, and a release build fails on any applicable `null` value (29.8); fixture budgets in tests carry `unmeasured: true` and cannot be used by a release | `make check-fast` | C P B R |
| BUDGET-04 | A stored row never holds more text than the storage window, and every row has the same form (REQ-REQUEST-BUDGET) | `Capture` tests enforce the [capture profile](09-data-architecture.md#capture-window), reject missing limits or tokenizer digest and unmeasured limits, and produce equal stored text across devices and pair roles; R1 runs with no model installed; a handler without the capture tokenizer stores metadata only, never over-window text | `make check` | P B R |
| TOK-01 | A model is trained, scored and run with one tokenizer (REQ-MODEL-ATOMIC) | `tools/repo check-models` fails a manifest whose tuple tokenizer digest differs from the digest named by its training record (Mac model), or by its derivation record (`ios-encoder`: the trimmed tokenizer of step 3; a head-only derivation: its frozen backbone's tokenizer), or by the scored corpus manifest's primary tuple. Golden fixtures in `shared/contracts/tokenizer`, the BUDGET-01 classes plus the encoder's trimmed vocabulary edges, give identical token IDs in Swift (llama.cpp on Mac, the iOS tokenizer library on iOS) and in Python for each shipped tokenizer; a seeded change of one vocabulary entry or one ID fails both checks. `ArtifactValidation` rejects a tuple whose tokenizer bytes do not match the manifest digest (MODEL-03) | `make check` | P B R |
| DEV-01 | Devices are restricted only by store settings (REQ-DEVICE-FLOOR) | Release verification compares the archive's `UIRequiredDeviceCapabilities`, macOS architectures and deployment targets with `distribution` in `perf/budgets.yaml` ([section 29.5](29-device-performance.md#295-device-coverage)); lint rejects reading the device model, chip name or physical memory in app code outside `perf/` | `make check-fast`; release pipeline | C P B R |
| PRIV-01 | Configured redaction precedes storage and project corpus use (REQ-PII-REDACTION); it does not certify anonymity | The redactor and `local-training scrub` use the same `NSDataDetector` configuration and pass the same golden fixtures in `shared/contracts/pii` (Polish and English links, e-mail addresses, phone numbers and postal addresses, recall reported per class); property tests: redaction is idempotent and leaves no detector match; `CapturedContent` accepts only `RedactedText` and raw extracted text has no persistence encoding (TYPE-01); site-plugin fixtures assert no author fields are extracted; the redaction budget in `perf/budgets.yaml` (p95 at most 1 ms per 2,000-character item on the floor iPhone) is measured by PERF-07 and the device engine cases; an SMK-01 journey finds no fixture link, e-mail address or phone number in the App Group store, iCloud payload or export ([section 31.2](31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)) | `make check`; Buildkite step | P B |
| CAT-01 | Categories come only from LLM-named clusters, and a model answers yes or no per category (REQ-SYSTEM-LABELING, REQ-PERSONAL-OPTIN) | `ClusterRun` property tests in `local-training`: rows in clusters below the minimum size yield no category, every category is the naming LLM's output for one surviving cluster, and every cluster at or above the minimum size becomes a category, however many there are; the `ClusterRun`, `TrainingRun` and `DerivationRun` input types have no label, criteria or threshold field (TYPE-01); `EvaluatePresentation` property tests: an item is dimmed exactly when some category's head probability is above one half ([section 8.3](08-ml-architecture.md#83-categories-and-the-yes-or-no-decision)); `ArtifactValidation` rejects a release without a category list | `make check` | P B |
| PAIR-01 | Each minus collects exactly one OK sample, and training uses yes and no examples in equal number (REQ-MINUS-UNDO, REQ-SYSTEM-LABELING) | Plugin fixture tests in `content-filtering` with a fake bridge: a minus sends exactly one OK sample, picked only from items that left the viewport unmarked in the same page session, never the marked item or another marked item, never on a site that is off; with no scrolled-past item the OK sample is pending and the next scrolled-past item fills it. `FeedbackTransition` property tests: undo removes the mark and its OK sample. `ExportPreview` property tests: rows are hashed only during an export, over rows already cut to the storage window; no export holds an OK sample whose text hash equals any marked row's, including marks from another device; a pair that loses its OK sample this way is not a training pair; the check's hashes are neither stored nor exported, and capture removes nothing. `ClusterRun` property tests: the training set holds exactly as many yes as no examples, and a pair with a removed or pending row is never used | `make check` | P B |
| SEC-02 | Encrypted transit and recipient-bound authorization (REQ-ENCRYPTED-TRANSIT) | Section 32.2 network integration fixtures reject HTTP, TLS below 1.2, invalid, expired or wrong-host certificates, redirects and credential forwarding; inspect built app and extension ATS settings for weakening exceptions | `make check-transfer-security`; archive inspection | P B R |
| DATA-01 | Processing authority follows section 31.9; transfer, isolation, storage and deletion follow sections 32.2 and 32.3 | Bind a reviewed processing record to the corpus or destination policy revision. Negative fixtures deny missing, stale or mismatched records, subscriber consent substituted for another subject's authority, and raw-text fallback; reject ineligible snapshots before transfer and stale policy before training/publication. Existing integration journeys seed withdrawal/retry, erasure/upload races, cross-tenant reads, protected-data unavailability, staging expiry and provider retention/deletion; observe disk, network and logs. Technical checks validate the approved record's use, not the legal conclusion | `make check-training-privacy` | P B R |
| CON-02 | Secure-delivery wire and schema conformance | Validate batches, snapshot index records and releases against `secure-delivery.schema.json`; cross-language fixtures reject duplicate keys, UTF-8 byte excess, duplicate IDs, paths or profiles, mismatched digests/counts, missing or reordered index entries, mixed snapshots, absent blob references, incomplete provenance and nonpaired/over-window rows. A snapshot over 4,096 examples, over 16 MiB and over 1,024 file entries succeeds as bounded streamed batches; oversize batches, partial training and a cross-batch marked/OK collision fail | `make check-delivery-contracts` | P B |
| MODEL-06 | Authenticated, compatible releases only | Section 32.4 fixtures accept paired releases and primary-only user imports without project approval; reject a wrong audience or owner, unknown or revoked keys, tampering, executable payloads, replay, unsafe archives and mismatched screens or parent lineage | `make check-model-trust` | P B R |
| MODEL-07 | Installation is recoverable and stays within the runtime envelope (REQ-MODEL-ATOMIC) | Section 32.5 app and extension integration tests inject disk-full, compilation or load failure, termination before and after commit, concurrent activation and garbage collection, OS re-preparation and rollback; assert no mixed tuple and no doubled resident generations | `make check-model-install`; device lifecycle journey | P B R |
| APP-01 | Apple review and privacy evidence match the shipped behavior | Section 32.6 release checklist compares observed traffic and formats with the privacy policy, App Privacy answers, rights and processor compliance, controls and working review access; missing evidence fails; a maintainer approves the app release, not users' private imports | `make check-apple-submission`; human release block | R |
| VIEW-01 | Every user can see, remove and count rows; retention is off by default and only a confirmed user policy permits expiry; an export sends only the confirmed preview (REQ-DATA-VISIBILITY) | `CollectionStatistics`, `RetentionTransition` and `ExportPreview` properties enforce [section 9](09-data-architecture.md#retention-policy): no age deletion under `KeepForever`, positive whole days, exact cutoff, whole-pair expiry, original timestamp, policy revision races, suspended catch-up, tombstones and no resurrection. Journeys cover fresh/upgrade defaults, enable/change/disable, confirmation, pending/expired counts, withdrawal and manual erasure. R3 tests expired-preview invalidation between batches and offline replay; due rows never export. Retain local/iCloud/export erasure checks and the sync-off warning | `make check`; Buildkite step | P B |
| SITE-01 | unpolar runs only on sites the user turned on (REQ-SITE-CHOICE) | `PreferencesTransition` and `SiteStatus` property tests in `filter-settings`: every catalog site starts off, a site ID unknown to this version is kept and stays inactive, and status follows the section 6 order; plugin fixture tests in `content-filtering` with a fake bridge: on a site that is off, a 200-item feed yields zero extracted items, native messages and minus controls, and turning the site off with dimmed items reveals them and makes pending results stale; with the revision changed under a hidden page, the page applies nothing new while hidden, and when it becomes visible it checks the revision, reveals the site's dimmed items and drops pending results; `tools/repo gen-sites` fails on `<all_urls>`, a manifest host outside the catalog, or a plugin directory without a `sites` entry; SMK-01 journeys turn a site on and off from the popup and from the app and see dimming stop and resume (from the app, after Safari returns to the foreground) ([section 6](06-plugin-architecture.md#choosing-sites)) | `make check-fast`, `make check`; Buildkite step | C P B |
| LEGAL-01 | The user accepts the current terms before use, and every document and store declaration matches the system (REQ-INFORMED-CONSENT) | SMK-01 journeys on a fresh install: the app shows exactly one agreement and the app and extension do nothing before it is accepted; a changed document version shows it again; existing-data erasure/retention controls remain available after withdrawal or a document update. The `consent` module's `AgreementState` tests cover `missing`, `current` and `outdated` and the extension's background answers `off` for every site until the state is `current`; the consent record appears in no iCloud payload and no export; exports and uploads stop at a per-transfer confirmation. Release verification: the archive holds the current documents with matching digests and a complete generated Acknowledgements file. Bundle privacy manifests and `platform/apple/legal/app-privacy.yaml` match observed collection under 31.1, including SDKs; "Data Not Collected" is not hardcoded for Premium. Missing processing and consent-validity assessments under 31.9 fail the affected release; tests do not establish a legal conclusion ([section 31.6](31-privacy-consent-and-legal-notices.md#316-documents-and-store-declarations)) | Buildkite step; release pipeline | B R |
| TOOL-01 | The public framework runs the project's own device checks, and Premium uses the same framework (REQ-USER-MODELS, REQ-PREMIUM-SAME-TOOLS) | R3 `local-training check` calls the R2 model-management checks used by `make check-models` and `make check-artifact`, with no second implementation; the guide's example (cluster, name, train, derive, check, package, import) runs end to end on a tiny fixture model with a fixture naming model; the Premium pipeline in the private repository calls only tagged `local-training` commands for clustering, training, derivation and checks, and runs its own copy of this gate; `tools/repo check-graph` fails when a `local-training` test that imports the Swift helper or the Core ML runtime lacks the `apple` marker, when `make check-all-portable` or a `linux` step selects an `apple` test, or when the `macos` run does not select every `apple` test, so a Linux run never skips one silently ([section 8.11](08-ml-architecture.md#811-open-source-training-framework)) | `make check`; Buildkite step | P B N |
| PRIV-03 | Collected data is handled as special-category data (REQ-SENSITIVE-BY-DEFAULT) | Unit tests: every store of captures, events, snapshots, category lists, personal adapters and the model choice lives in the App Group container on every platform, never the app's private container, and sets `isExcludedFromBackup` and, on iOS and iPadOS, file protection `complete`; these types have no printable description, so logging them does not compile; the sync port refuses to run until the sync confirmation is recorded and writes the sensitive fields only as encrypted values. SMK-01 journeys read the protection class and backup flag of stored files, prove that export and upload stop at a confirmation naming the destination, and on a Mac mark an item in the extension and see the row on the app's Collected data screen (the extension and the app share one store) ([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)) | `make check`; Buildkite step | P B |
| FORM-01 | Activation and capture state machines hold their invariants | TLA+ models ([section 23](23-feature-maps-and-formal-verification.md)) | Buildkite step | B N |
| LIC-01 | Only commercially usable inputs (REQ-COMMERCIAL-USE) | `tools/repo check-licenses`: every bundled tokenizer/model asset and every dataset or corpus named in a training/derivation recipe or scored-corpus manifest is `approved` in root `licenses.yaml`; `excluded` or unknown fails. A corpus manifest without the personal-data scrub record (section 14) fails | `make check-fast`, release pipeline | C P B R |
| FREE-01 | Everything except Premium managed training works without paying or an account (REQ-FREE) | No module in the public repository imports StoreKit or calls a Premium API (DEP-01 banned imports); Premium code exists only in the private repository; SMK-01 journeys run on a fresh install with no purchase and cover filtering, model choice, import and rollback | `make check-fast`; Buildkite step | C P B |
| OSS-01 | The public repository builds the complete free app (REQ-OPEN-SOURCE) | `tools/repo check-open-source`: `LICENSE` is Apache-2.0, no module, lock file or pipeline references the private Premium repository or its credentials; APL-01 builds without Premium secrets; the Premium App Store build is assembled only in the private repository | `make check-fast` | C P B |
| SEC-01 | No browsing-data egress or persistence without consent | Network, filesystem and diagnostic observation in smoke journeys, including a journey with iCloud sync off that observes no CloudKit traffic; fail text, categories or vectors in diagnostic output | Buildkite step | B R |
| POL-01 | Gate configuration changes need a human | Protected paths (20.4) insert a block step | Buildkite step | B |
| PKG-01 | New third-party dependency needs a human | Lock file is a protected path | Buildkite step | B |
| REL-01 | Releases contain only their scheduled capabilities and retain prior protections | `tools/repo check-release` compares registry `target_release`, real imports, generated steps and sealed payload scope; fixtures reject an R1 model/runtime, sync/export or training dependency, R2 training code, a lowered scope and a missing current gate; SMK-01 proves R1 captures with no model and R2 imports with no training CLI | `make check-fast`, `make check`; release pipeline | C P B R |

Failure behavior for every gate: nonzero exit, the failing file and rule ID in
the output, and no automatic retry except for a lost Buildkite agent. An empty
test selection, a skipped module or a tool that cannot parse a file is a failure.

SITE-01/REL-01 also reject test-only fixture hosts, routing and resources in the
Release product. Qualification and release-compatible fixture access are owned by
[section 22.3](22-apple-verification.md#223-debugging-and-observable-smoke-verification).

**BUDGET-01 tests.** Each case builds the complete request for a fixture
budget with the production builder and counts its tokens. Failure of any
assertion fails the gate.

| Fixture class | Why it is the worst case |
|---|---|
| Longest English post at `item_text_byte_cap` | Most characters |
| Polish text with diacritics | More bytes per character |
| Emoji and joined emoji sequences, CJK | Most tokens per byte |
| Text full of placeholders (`[URL]`, `[EMAIL]`) | Short repeated pieces that tokenize badly |
| Special-token strings inside the post (the wrapper text and the tokenizer's control tokens) | Page text must not produce special tokens |
| Empty and one-character posts | Cut and format edge cases |

Assertions for each fixture and for random Unicode text up to the byte cap:

1. The complete request has at most `request_token_limit` tokens, and its
   tokens are exactly the wrapper IDs and the cut post: no instruction or
   category text.
2. `parallel_sequences` worst-case requests total at most `n_ctx`, and each
   is at most `n_ubatch`.
3. The cut keeps the first characters of the post unchanged, ends on a whole
   character and never adds text, and a post that contains special-token
   strings yields only ordinary post tokens.
4. Swift and Python give the same token IDs for the same input.
5. A budget that breaks an invariant of section 30.10.2 does not construct,
   and a seeded change (the limit raised by one token) fails the gate.
6. Non-post tokens are fewer than half of every request (invariant 5): for
   every fixture, the wrapper tokens times 2 are less than the request's
   token count, and a fixture budget whose wrapper is half the request or
   more does not construct.

## 20.4 Protected paths

Changes under these paths make the Buildkite `policy-gate` step upload a block
step. The build cannot pass until a member of the maintainers team unblocks it.
The step runs on every build. It reads the patterns from one file,
`tools/repo/protected-paths.yaml` (protected because it is under
`tools/repo/**`), and it also blocks when the TINV-01 inventory diff reports a
removed test. No other file lists these patterns.

- `.buildkite/**`, `.githooks/**`, `tools/repo/**`, `Makefile`
- `modules.yaml` fields `target_release`, `release`, `requirements`, `depends_on`, `languages`, `kind`, `sites` (a new
  site widens what the extension can read, [section 6](06-plugin-architecture.md#site-plugins))
- Lint, format and compiler configuration (`.swiftlint.yml`, `eslint.config.*`,
  `tsconfig*.json`, `pyproject.toml` tool sections, Swift settings in `Package.swift`)
- Lock files: `Package.resolved`, `pnpm-lock.yaml`, `uv.lock`, `skills.lock.json`
- Verification skills: the `verification_skills` patterns (SKL-02)
- `licenses.yaml` (license register)
- `perf/budgets.yaml`, `perf/memory-ledger.yaml`, model manifests, mutation and
  property budget files, test inventory baseline
- `AGENTS.md` and nested `AGENTS.md` files, `.claude/settings.json` and other
  harness hook configuration
- `docs/architecture/02-product-business-architecture.md` (requirements)
- `platform/apple/legal/**` (Terms of Use, Privacy Policy, privacy label
  answers) and the privacy manifests
- `docs/architecture/32-secure-training-model-delivery.md`,
  `shared/contracts/secure-delivery.schema.json`, `features/model-management/trust/**`

The block step shows the protected files that changed. Example:
[steps.example.yml](specs/steps.example.yml).

## 20.5 Zero-comment rule (CMT-01)

**[design choice, user requirement]** First-party source has no comments: no
line, block or documentation comments, no TODO/FIXME, no commented-out code and
no suppression directives. Names, types, tests and Markdown explain intent.

- Checker: one Python tool in `tools/repo` using pinned tree-sitter grammars for
  Swift, TypeScript and Python, which expose comments as explicit syntax nodes.
  Python docstrings (first-statement string literals) are flagged by AST check.
  Strings and URLs that contain comment markers are not violations.
- Allowed tool metadata, by exact path and pattern in protected policy: the
  SwiftPM `swift-tools-version` line and executable shebangs. Legal text stays in
  `LICENSE`, `NOTICE` and vendored third-party files, which are not first-party.
- Second layer: ESLint `noInlineConfig: true` and ruff `--ignore-noqa` make
  suppression comments ineffective even before CMT-01 rejects them.
- Fixtures: each grammar has passing literals and failing comments; an unknown
  file extension under a module path fails rather than being skipped.

## 20.6 Agent harness hooks

In the product repository (configuration is a protected path):

1. Claude Code `.claude/settings.json`: `PreToolUse` on Bash denies
   `git commit --no-verify`, `git commit -n`, `git push --no-verify`, changes to
   `core.hooksPath`, and force pushes. A `Stop` hook runs `make check-fast` and
   exits 2 with the failure output, so the agent continues until it passes.
2. `CLAUDE.md` contains `@AGENTS.md`, so Claude Code and AGENTS.md-reading
   harnesses get one instruction source.
3. Codex, Pi and OpenCode: configure the equivalent hook through each harness's
   installed hook or extension mechanism in PR [7/8]. **[assumption]** Each
   harness supports a pre-tool and end-of-turn hook; record any gap. Buildkite
   remains the authority when a harness has no hook.

**Acceptance:** for each gate, a seeded violation (a comment, an undeclared
import, a removed test, a raised budget, an edited vendored skill, a lint
disable) fails at the earliest stage listed. A change confined to any one
pattern in `tools/repo/protected-paths.yaml`, and a change that removes one
test, each leave the Buildkite build blocked until a maintainer unblocks it
(one `policy-gate` fixture per pattern).
