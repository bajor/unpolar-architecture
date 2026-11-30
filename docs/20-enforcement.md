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

Stage: C = pre-commit, P = pre-push, B = Buildkite PR, N = nightly, R = release,
T = the training repository's own hooks and build
([section 20.7](#207-the-training-repository)), I = the inference repository's
own hooks and build ([section 20.8](#208-the-inference-repository)), S = the
sites repository's own hooks and build
([section 20.9](#209-the-sites-repository)). GEN-01 requires a step in this
repository's PR build only for a gate with stage B.
All commands are proposed `make` targets in the product repository, except
those with stage T, I or S, which are those repositories' own.
`make check` selects the section 32 targets below for training-export,
model-management, Apple adapters and shared-contract changes and their affected
closure. Release mode runs applicable section 32 gates, including APP-01. Schema and
policy changes are protected inputs, not a way to skip the consuming modules.

**[design choice]** The protected registry's `target_release` selects the
[roadmap scope](25-roadmap.md#254-releases-after-bootstrap), cumulatively:

| First required | Gate cases |
|---|---|
| R1 | Repository/build gates; consent, site activation, local capture/undo/removal, local capture FORM-01, BUDGET-04, privacy, storage, licensing of bundled tokenizer and model assets (LIC-01), collection performance including PERF-09 and Apple submission. Since [ADR-0034](adr/0034-inference-ships-in-r1.md) also the inference cases: MODEL gates, DEC-01, DEC-02, FILTER-01, FILTER-02, inference PERF-01/PERF-08/PERF-10 and BUDGET-03; model TOK-01, CON-02 model schema and SEC-02 downloads; model activation FORM-01. Imported sites add SITE-02 and the imported cases of SITE-01, PERF-04, PERF-06, PRIV-01, PRIV-03 and BUDGET-04 ([ADR-0035](adr/0035-imported-site-plugins.md)). Since [ADR-0043](adr/0043-icloud-sync-ships-in-r1.md) also the sync cases: CFG-01, the sync cases of PAIR-01, VIEW-01, PRIV-03 and SEC-01, and the sync and configuration models of FORM-01 |
| R2 | Retired on 2026-11-24; its cases are listed under R1 |
| R3 | Export cases of PAIR-01, VIEW-01, FILTER-01, PRIV and SEC gates; DATA-01, CON-02 datasets, training cases of MODEL-04/TOK-01/DEC-01, CAT-01, TOOL-01, MEAS-01 and the record cases of MEAS-02. The Premium cases of MEAS-02 start with Premium |

Mixed gates run their shipped cases, not empty placeholder suites. Local and CI
selection use the same scope; future cases are not reported as passing. All
applicable budgets must be measured. An inference budget may remain null only
for a platform that ships R1 without inference
([ADR-0034](adr/0034-inference-ships-in-r1.md), consequence 3). A scope change
needs the protected-path review, not an environment override.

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
| CMT-01 | Zero first-party comments and suppressions | The shared `comments` check at the pinned tag and the `tools/repo` language check (section 20.5) | `make check-fast` | C P B |
| SIZE-01 | Hand-written files at most 1,000 lines | Line count over owned files | `make check-fast` | C P B |
| GEN-01 | Generated files match their generator; every applicable gate with stage B has a PR step | Regenerate and diff (`steps.yml`, harness links, the site catalog and the manifest's content-script entries that `tools/repo gen-sites` writes from the `sites` entries and the pinned plugins' `plugin.json` files, [section 6](06-plugin-architecture.md#site-plugins)). `tools/repo gen-steps` reads this table and release scope, writes the gate IDs each step runs into its label, and fails when an applicable stage-B gate has no step | `make check-fast` | C P B |
| SKL-01 | Vendored skills match `skills.lock.json` | Tree hash per skill ([section 21](21-skills.md)) | `make check-fast` | C P B |
| SKL-02 | A change that modifies, deletes or renames an existing verification skill touches only skill files and the lock, and passes only after a maintainer approves it | `tools/repo check-verification-skills` against the `verification_skills` patterns fails a mixed change; staged diff in pre-commit, merge base elsewhere; the protected-path block holds a skill-only change for a maintainer | `make check-fast` | C P B |
| DIAG-01 | The committed architecture diagram equals a fresh render of what the repository currently builds | `tools/repo gen-arch-diagram` renders the modules and declared dependency edges DEP-01 reads (`modules.yaml`, SwiftPM, TypeScript and Python manifests) into `docs/architecture/diagrams/architecture.svg`, deterministically (stable ordering, no timestamps), and fails on any byte difference from the committed file; the diagram is updated by regenerating, never by hand; the training, inference and sites repositories run their own copy over their own build manifests into `docs/diagrams/architecture.svg` (20.7 to 20.9; tasks P03b, 036b, 066d and 066e) | `make check-fast` | C P B |
| HIST-01 | Before every push, the training and inference repositories record their current metrics with the UTC time and the measured commit; runnability and performance numbers only, never a model's measured quality: a measurement record belongs to one release and stays with it ([section 8.9](08-ml-architecture.md#89-measurement-against-the-original)), and these builds measure synthetic fixtures only | The `metrics-history` skill appends one entry under each repository's `docs/measurements/history/`: UTC time, full measured commit, tool versions and each value with its source. Their `make check` fails when the newest entry does not name the measured commit, when a measured path changed after it or when a value lacks its source; evidence-only commits after the measured commit keep the entry valid (tasks 066f and 069a) | their own `make check` | T I |
| HYG-01 | No secrets, model weights or datasets in git | Shared plugin `secrets` and `repo-hygiene` checks | `make check-fast` | C P B |
| TEST-01 | Unit and integration tests pass for the affected closure | `swift test`, `vitest`, `pytest` per module | `make check` | P B |
| PROP-01 | Domain transitions satisfy their properties | Property tests ([section 27](27-functional-core-verification.md)) | `make check` | P B N |
| CON-01 | Swift and TypeScript agree on every message | Both decode and re-encode every golden fixture in `shared/contracts` | `make check` | P B |
| TRACE-01 | Every delivered requirement portion has tagged coverage; no unknown REQ tags | Parse the sole REQ table, roadmap release portions, current module requirements and test tags; future portions cannot satisfy current coverage. A portion the release matrix assigns to another repository is covered there, by that repository's tagged tests. For the inference and sites repositories, this check reads those tags at the revisions `Package.resolved` and `pnpm-lock.yaml` pin and checks them against this REQ table ([ADR-0037](adr/0037-inference-repository.md), [ADR-0038](adr/0038-site-plugins-repository.md)). For the training repository, its tests are checked against the REQ table of the product commit its `product.lock.json` records, and here the portion is recorded as delivered elsewhere with that commit; MODEL-08 fails a stale pin, so no portion is counted twice or lost ([ADR-0036](adr/0036-separate-training-repository.md)) | `make check` | P B |
| TINV-01 | Tests are not silently removed | Compare test inventory with merge base; removal is a protected change | `make check` | P B |
| BDD-01 | The Gherkin scenarios of each follow-up card pass on the commit that merges it and keep passing after it ([follow-up protocol](r1-delivery/bdd-follow-ups.md)) | `make check-scenarios` (task P08) runs every plain scenario of the affected closure tagged `@task-<ID>`, one tagged none of `@device`, `@agent` and `@release`, on the exact commit under P08's failure rules: a failed, skipped, pending or undefined step, results that name another commit, or a `@task-` tag naming no active card fails, and so does a change declared as a follow-up (task P07) that changes a file outside the scenario folders, other than a protected path a maintainer approves or, in the change that adds a runner, that runner's dependency entry. Task P15's device-lab step reruns the affected `@device` scenarios that carry neither `@agent` nor `@release` under task 017a's locks, where a missing device fails. `@agent` and `@release` scenarios are recorded runs: an `@agent` one is repeated in a change that edits the skill or document it verifies, whose reviewer checks the record (for a skill-only change, the maintainer who unblocks it, SKL-02), and a `@release` one runs under its card's authorization for each release candidate. The TINV-01 inventory includes these scenarios, so removing one is a protected change. The training, inference and sites repositories run their own copy over their own scenarios, on the runner their first follow-up qualifies (20.7 to 20.9); the product reads the inference and sites `@task-` tags at the revisions it pins (task P08), and the training repository reads the cards of the product commit its `product.lock.json` records, as TRACE-01 does for REQ tags | `make check-scenarios`; device-lab step; their own | P B R T I S |
| MUT-01 | Tests detect behavior changes | Mutation on changed domain files: Stryker incremental (TS), mutmut (Python), muter (Swift, after qualification) | Buildkite step | B N |
| APL-01 | App and extension build and pass tests | `xcodebuild build test` on simulator destinations | Buildkite step | B |
| SMK-01 | Core journeys work in Safari | XCUITest journeys on simulator | Buildkite step | B N |
| MODEL-01 | Model artifact within its profile cap (iOS 600 MB, macOS 900 MB; [section 29.3](29-device-performance.md#293-budgets-and-hard-caps)) | In the inference repository (20.8), `decisions check` and its own `make check-fast` read each model manifest against `contract/profiles.yaml`; here `tools/repo check-models` runs the pinned `decisions check` on every bundled default | `make check-fast`; its own | C P B I |
| MODEL-02 | The built app contains no model bytes over the cap | Measure model resources in the built `.appex` and app bundle | Buildkite step | B R |
| MODEL-03 | The app refuses an oversized, wrong-profile, wrong-contract or non-basal model, bundled or user-imported (REQ-USER-MODELS, REQ-BASAL-MODELS) | In the inference repository (20.8): `ArtifactValidation` tests reject over-cap, wrong-profile and wrong-contract manifests (DEC-02), a lineage that does not end at a base in the basal register and a `runtime` that DecisionKit does not contain; `PreparationStamp` tests: a stamp that differs in any one field yields `NeedsPreparation`, and a stamp-less artifact is never usable. Here: the app calls the pinned `ModelAdmission` and holds no second implementation (DEP-01); the checks need no training CLI or producer report; on `NeedsPreparation` the handler maps nothing and returns `Unavailable(needsPreparation)`; an import journey in SMK-01 activates a valid fixture model from a file; an SMK-01 update journey installs build N, prepares, installs build N+1 without launching the app, sees pages unchanged and the status ask to open the app, then launches the app and sees classification resume | `make check`; its own | P B I |
| MODEL-04 | The project's pipeline trains only the Mac model and derives every iOS model from it, keeping its architecture (REQ-ONE-TRAINING) | `decisions check` in the inference repository fails a project `ios-decision` profile that is neither a registered basal base used as published (`derivation: none`) nor a trim or student with `derived_from`, recipe and derivation record digests, one with a training dataset, and one with an architecture other than its parent's; there, `ArtifactValidation` tests reject a derived model with missing or unknown lineage; in the training repository the `DerivationRun` input type has no gold-answer field (pyright strict); here `tools/repo check-models` runs the pinned check on every bundled default, and `ActivationTransition` tests change one platform's model without changing the other's | `make check-fast`, `make check`; the other repositories' own | C P B I T |
| MODEL-05 | Converted and derived models are numerically valid | `decisions check` runs each model on fixture prompts through `BasalRuntime` on the host and on each backend its profile allows, in the inference repository and, through the pinned command in `tools/repo check-artifact`, here on every bundled default: every readout finite; a trimmed model fed the identical sequence of token pieces as its source returns the same probabilities within 0.01, which tests the trim's arithmetic (**[measured, M-2026-11-24]** the difference was 0.000e+00); the same model's divergence from its source over the fixture corpus as each model tokenizes it is reported with the artifact and compared against the value the product owner set, not bounded at 0.01, because no realistic prompt tokenizes identically ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model)); when state reuse is enabled, a reused state's probabilities differ from the same prompt decoded from its first token by at most 0.01 (**[measured]** 0.000e+00 on the Mac and 3.6e-03 on the iPad for a sequence copy); for `macos-decision` the comparison also runs against the CPU reference build, which is not a profile backend, as the separate `decisions-reference` process on the host and in the Safari handler on the floor Mac: the Metal build's probabilities differ from the reference's by at most 0.01 and every fixture filter's gate decision matches, except within 0.01 of the threshold ([section 30.4](30-inference-placement.md#the-metal-build-in-the-safari-handler)); R3 checks the framework's GGUF export against the same fixtures | Buildkite step (host); device lab; its own | B N R I |
| PERF-01 | Inference within device budgets, including peak handler footprint under the profile cap | On-device engine benchmark under the validation protocol ([section 29.8](29-device-performance.md#298-validation-protocol-and-pass-or-fail)): fresh process per case, kernel `ledger_phys_footprint_peak`, 3 consecutive completions, matched kernel record for any termination. Each fixture item is asked one fixture filter at the longest allowed question and answers, with the state at the storage window and at the median; the result records `item_latency_p95_ms` ([section 30.5](30-inference-placement.md#305-filters-at-inference)). On the floor Mac the peak stays at most 730 MB and the rise in wired pages stays within the engine ledger's steady entries. In the inference repository's `bench/` (20.8), every floor-Mac case also runs on the CPU reference build, and the Metal build's p95 must be lower than the reference's ([section 30.4](30-inference-placement.md#the-metal-build-in-the-safari-handler)) | Buildkite step; its own | B N R I |
| PERF-02 | Browsing session within energy and responsiveness budgets | Safari scroll session on physical devices | Buildkite step | N R |
| PERF-03 | Declared memory charge fits the profile cap | Here: this repository's steady entries, the pinned engine peak (until it is measured, the engine ledger's sum) and the largest transient entry of `perf/memory-ledger.yaml` at most the profile's peak handler footprint cap. In the inference repository (20.8): the engine ledger's steady entries plus its largest transient entry at most its engine peak; a `null` entry is reported as unmeasured and fails only a release build (29.8); mapped file bytes are not summed; caches must use the shared bounded cache type with a ledger entry | `make check-fast`; its own | C P B I |
| PERF-04 | Content and background scripts within byte caps | Bundle size from the build metafile; each bundled site plugin's content script has its own cap, because it is injected into every page of its site, including while the site is off, and the site-document engine has its own, because one copy is injected into every page of every imported site that is on ([section 6](06-plugin-architecture.md#activation-on-a-page)) | `make check-fast` | C P B |
| PERF-05 | No known slow patterns on hot paths | Lint rejects `sendNativeMessage` outside the batching module, `scroll` event listeners where `IntersectionObserver` applies, synchronous model or file reads in the handler (`Data(contentsOf:)` on model paths), unbounded collections named as caches, and `Timer` use in the extension | `make check-fast` | C P B |
| PERF-06 | Work per page stays bounded | Deterministic fixture tests with a fake native bridge and a synthetic 200-item feed assert: maximum native messages (at most one revision check per visibility change and none otherwise once the site states are held), items classified before scrolling (visible plus prefetch window), zero re-classification of unchanged items after DOM mutations, 100% cache hits on revisit, one prompt per item when the page's domain has an active filter and none otherwise, the state decoded once per item unless the spike set `state_reuse` to `none`, zero inference after a threshold or hiding-answer change, and, with two tabs in one window and a second window ([active-tab scheduling](30-inference-placement.md#active-tab-scheduling)): item messages only from the active tab of the focused window, at most `scheduler.max_pending_items` pending, `max_outstanding_per_activation` messages of the current activation and `max_outstanding_total` in all, one `Supersede` per activation change, and the section's trace replayed with zero presentation commands and zero retries from a reply of an earlier activation, also after a return to the same tab; a Swift test of the handler adapter with a fake `DecisionEngine` replays the same trace: after `Supersede` no item of an earlier activation reaches the engine except the one already running, and a cached item is answered without the executor; the same fixtures run through the site-document engine with the worst allowed document, 8 rules of one container and four text selectors, 40 queries per pass ([section 6](06-plugin-architecture.md#the-site-document)) | `make check` | P B |
| PERF-07 | No large host-side regressions | XCTest `measure` for tokenizer, model and redactor on the Buildkite Mac against the latest `main` baseline on the same host | Buildkite step | B N |
| PERF-08 | Runtime settings and the runtime build stay inside the measured envelope; weights are never copied | In the inference repository (20.8): typed `RuntimeSettings` per profile built only from the envelope in `contract/profiles.yaml`; unit tests reject `load_mode` other than `MMAP`, `use_extra_bufts` on, more than one sequence in one `llama_decode`, `n_outputs_max` below `n_seq_max` (which aborts the process rather than failing, **[measured, M-2026-11-24]**), `n_rs_seq` other than 0, and shapes or thread counts outside the envelope ([section 30.2](30-inference-placement.md#302-shared-design)). On macOS, `RuntimeSettings` also build the envelope's `gpu_offload` block and nothing else: only the Metal device, every layer (`n_gpu_layers` -1), `offload_kqv` and `op_offload` on. The build is checked too, because a setting cannot undo it ([section 30.2](30-inference-placement.md#the-llamacpp-build-is-part-of-the-envelope), [ADR-0037](adr/0037-inference-repository.md) decision 2): each linked runtime's SHA-256 equals its platform's digest in the envelope; on iOS, `nm` finds no Metal symbol in any slice, `otool -L` finds no Metal framework in the built extension or app, the bundle holds no `.metallib`, and only the CPU and BLAS backends register at start-up, while the same symbol check on the Mac slice must fail; on macOS, every item of the [Safari handler checks](30-inference-placement.md#the-metal-build-in-the-safari-handler) shows GPU execution by graph placement and by the process's GPU time, and the CPU reference build shows neither. Here: the extension links only the pinned DecisionKit build, whose binary digest must equal the envelope's | `make check`; its own, with the GPU-execution cases in its `bench/` device-lab step on the floor Mac | P B N I |
| PERF-09 | No unverified R1 performance regression before publication | [Section 29.8.1](29-device-performance.md#2981-r1-pre-publication-regression-check) baseline/candidate comparison on all required physical devices; validate scope, exact identities, measured budgets, required rows and exploratory record. Missing/inconclusive applicable evidence or a reproduced excess fails; docs-only/pre-app non-applicability needs affected-path proof | `make check-r1-performance`; pre-push hook and generated device-lab job | P B N R |
| PERF-10 | The measured per-item latency with the one filter a page asks is recorded with every device run and stays within the latency budget | The engine benchmark and the task P09 history record `item_latency_p95_ms` with one filter per required device in `performance/measurements/`, tied to the measured commit; `make check-filter-latency` fails when the newest record misses the one-filter row or belongs to other code and, once `item_latency_p95_max_ms` is set, when that row exceeds it on any required device; a `null` budget blocks release (29.8), not earlier stages ([section 30.5](30-inference-placement.md#305-filters-at-inference) item 9, [ADR-0045](adr/0045-one-filter-per-domain.md)) | `make check-filter-latency`; Buildkite step | P B N R |
| BUDGET-03 | No inference or capture budget number exists without a measurement (REQ-EFFICIENCY) | `tools/repo check-models` fails a `{value, cites}` entry in `perf/budgets.yaml` `decision_runtime` or `capture_profile` whose non-null `value` does not cite an existing record under `docs/measurements/`, and the inference repository's own check does the same for the envelopes and engine peaks in `contract/profiles.yaml` against its measurement records (20.8); a release build fails on any applicable `null` value (29.8); fixture values in tests carry `unmeasured: true` and cannot be used by a release | `make check-fast`; its own | C P B R I |
| BUDGET-04 | A stored row never holds more text than the storage window, every row has the same form, and inference reads that window as the state (REQ-RUNTIME-PROMPTS) | `Capture` tests enforce the [capture profile](09-data-architecture.md#capture-window), reject missing limits or tokenizer digest and unmeasured limits, and produce equal stored text across devices and pair roles; capture runs with no model installed; a handler without the capture tokenizer stores metadata only, never over-window text; the request builder's state equals the stored-window text of the same item | `make check` | P B R |
| TOK-01 | A model is trained, distilled and run with one tokenizer (REQ-MODEL-ATOMIC) | `decisions check` in the inference repository, and its pinned copy in `tools/repo check-models` here, fails a manifest whose tuple tokenizer digest differs from the digest named by its training record (Mac model) or by its derivation record (`pico-t`: the trimmed tokenizer of the trim step; a student: the tokenizer it was distilled with), or by the answer corpus manifest's primary tuple. The fixtures below give identical token IDs from llama.cpp in Swift and from the Hugging Face tokenizer in Python for each shipped tokenizer, and every format-2 code is one token of it; a seeded change of one vocabulary entry or one ID fails both checks. `ArtifactValidation` rejects a tuple whose tokenizer bytes do not match the manifest digest (MODEL-03) | `make check`; its own | P B R I |
| DEV-01 | Devices are restricted only by store settings (REQ-DEVICE-FLOOR) | Release verification compares the archive's `UIRequiredDeviceCapabilities`, macOS architectures and deployment targets with `distribution` in `perf/budgets.yaml` ([section 29.5](29-device-performance.md#295-device-coverage)); lint rejects reading the device model, chip name or physical memory in app code outside `perf/` | `make check-fast`; release pipeline | C P B R |
| PRIV-01 | Configured redaction precedes storage and project corpus use (REQ-PII-REDACTION); it does not certify anonymity | The redactor and `local-training scrub` use the same redaction configuration (the `NSDataDetector` types, the handle pattern and the `NLTagger` name scheme of [section 31.2](31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage) step 2) and pass the same golden fixtures in `shared/contracts/pii` (Polish and English links, e-mail addresses, phone numbers, postal addresses, handles and personal names, recall reported per class and language, so the Polish names the tagger cannot find stay visible), which `scrub` builds and reads from the product commit its `product.lock.json` pins (20.7); property tests: redaction is idempotent and leaves no match of any of the three, which holds because the rescan stores a mark without text whenever a finder still matches (31.2 step 4); the name fixtures assert placeholders and report recall per OS build, because the OS supplies the tagger's model; lint rejects any call to `NLTagger.requestAssets` ([ADR-0046](adr/0046-redact-handles-and-names.md)); `CapturedContent` accepts only `RedactedText` and raw extracted text has no persistence encoding (TYPE-01); the sites repository's plugin fixtures assert no author fields are extracted (20.9), while an imported document's selectors are the user's own choice and can name any element, so the engine applies the same redaction and caps and the import preview states what it reads (SITE-02, [ADR-0035](adr/0035-imported-site-plugins.md)); the redaction budget in `perf/budgets.yaml` (`redaction_p95_ms_per_item`; its value is owned by [section 31.2](31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage) step 3, whose 1 ms draft is measured as missed on all three floor devices by the data detector alone and must be revised by the owner on the 33.18 re-run with all three finders before R1) is measured by PERF-07 and the device engine cases; an SMK-01 journey finds no fixture link, e-mail address, phone number, handle or English name in the App Group store, iCloud payload or export ([section 31.2](31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)) | `make check`; Buildkite step; their `make check` | P B T S |
| CAT-01 | Training examples come only from clusters matched by basal decisions, and suggestions only from unmatched clusters (REQ-SYSTEM-LABELING, REQ-PERSONAL-OPTIN) | Here: `ArtifactValidation` rejects a release without its trained-filter list, which no other gate asserts. In the training repository (20.7), `ClusterRun` property tests: rows in clusters below the minimum size yield no example; every kept cluster yields exactly one matched question, which trains every filter that asks it, or one suggestion; a suggestion's question is the fixed template filled with one of the cluster's own candidate phrases; no generated-text field exists; the `ClusterRun`, `TrainingRun` and `DerivationRun` input types have no annotation field (TYPE-01); a release's trained filters are a subset of the exported filter revision plus its suggestions; | `make check`; its `make check` | P B T |
| FILTER-01 | Filters are the user's, and an item is covered exactly when the filter gate of its domain's active filter fires (REQ-USER-FILTERS, REQ-AGENCY) | `FilterDefinition` construction tests accept exactly 2 and exactly 5 answers and reject 1 and 6, and reject an empty or over-long question or answer, duplicate answers, including two equal under the bounded-text Unicode rule such as one text in NFC and in NFD, an empty or complete hiding set, a hiding `AnswerId` the filter does not list, and a threshold outside 0.05 to 0.95 or off its 0.05 step ([ADR-0042](adr/0042-site-filters-with-answer-choices.md)); `FilterTransition` property tests: at most 1,024 saved, a fresh install has no filter, an example or suggestion becomes a filter only by an explicit add or replace on a domain, an add to a domain that no pattern of a catalog site or a saved import names is rejected, `EditFilter` keeps the filter's `FilterId`, domain and active flag, reordering a filter's answers keeps its hiding `AnswerId`s, `AddSuggestion` selects exactly the answers whose text equals one of its hiding texts and is rejected when that selects no answer or every answer; `FilterGate.covers` property tests: covered exactly when the sum of the hiding probabilities is above the threshold, and lint allows no other comparison of a probability with a threshold; `EvaluatePresentation` property tests: a threshold or hiding-answer change re-applies cached probabilities with zero inference, a change of the question, an answer's text, the answer count or the answer order makes a new question digest and is asked again, a covered item names its domain's filter, a filter that is off or belongs to another domain is never asked, and the active filter of the page's domain is asked about every item; SMK-01 journeys write a yes/no/maybe filter for x.com, try it on fixture rows, save it, see a fixture post covered with the filter's name, reveal it, change the threshold and the hiding answers without new inference, and reorder its answers with the selection kept; with a stored filter for a domain no fixture site covers, the editor lists it under "No site covers this domain", and it can be deleted ([section 30.5](30-inference-placement.md#305-filters-at-inference)) | `make check`; Buildkite step | P B |
| FILTER-02 | A registrable domain never holds or runs more than one filter, and a new one only replaces it (REQ-USER-FILTERS, [ADR-0045](adr/0045-one-filter-per-domain.md)) | Type tests: `FilterRevision` keys filters by `RegistrableDomain`, so no value holds two filters for one domain (TYPE-01); `RegistrableDomain` tests pass every case of the Public Suffix List's `tests/test_psl.txt` at the pinned snapshot's commit, including `www.example.com` and `example.com` giving `example.com`, `news.bbc.co.uk` giving `bbc.co.uk` and `co.uk` giving none; `FilterTransition` property tests: with a filter for `example.com`, an `AddFilter` or `AddSuggestion` for `example.com`, from a page on `www.example.com` or any other host of that domain, is rejected naming the held filter and changes nothing, while one for the domain of a second, fixture site is accepted; `ReplaceFilter` leaves exactly the new filter on the domain, with a new `FilterId`, and a replace that names a filter the domain no longer holds is rejected as stale; two sites on one domain run the same filter; `InferencePort` tests: no request asks one item more than one question; `tools/repo gen-sites` fails when the generated catalog's pattern domains differ from those the pinned snapshot gives; SMK-01: adding a second filter for x.com shows the held filter and the replace, which after confirming leaves only the new one (task 074) | `make check-fast`, `make check` | C P B |
| DEC-01 | The app's runtime gives basal's prompts and answers (REQ-BASAL-MODELS) | Golden prompts in the inference repository's `contract/basal-format2/`: the 26 request bodies of basal's `format2_vectors.jsonl` that use only `noul`, `choice` and `score` (synthetic, Apache-2.0, vendored from the pinned basal tag), plus requests with special-token text in a state, a question and an answer, Polish in NFD and both languages. For each shipped model, basal's own `basal/prompt.py` at the pinned tag renders the expected prompt string, token IDs, `state_end` and code IDs with that model's tokenizer and chat template (pico: no BOS token, an empty think block after the assistant header), and `BasalRuntime` reproduces them exactly. The vectors' own token IDs come from the basal-1.5 tokenizer, a Bielik-family file the register excludes, so they are not used. Unit tests apply calibration files and assemble `noul`, `choice` and `score` answers as FORMAT2.md sections 5 to 7 define. On the macOS host `decisions serve` serves `GET /v1/models` and `POST /v1/systemone` on 127.0.0.1, and the unmodified `basal-selfcheck` at the pinned tag passes with its default gate against the shipped reference of each bundled base model; for a fused or trimmed model, `basal-selfcheck --make-reference` against `basal-serve` on that model's own files makes the reference first. Here, the pinned `decisions check` reruns both on every bundled default whenever the pin moves | `make check` (golden prompts); Buildkite `macos` step (selfcheck); its own | P B N R I |
| DEC-02 | No model carries a baked task, and every allowed filter fits the context of every model that can be activated (REQ-RUNTIME-PROMPTS) | In the inference repository (20.8), `decisions check` and `ArtifactValidation` reject a manifest without `basal.json` `"prompt": 2`, with an option code that is not a single token, without a calibration file of the same format, or with a category head, question list or prompt text; request-builder property tests there: every request is exactly the format-2 rendering of one filter over the item's stored-window text, the state is never cut below the storage window, and no other instruction text appears. Here: `ActivationTransition` tests refuse a model whose `n_ctx` cannot hold the longest allowed prompt (a state at the storage window and the longest allowed filter); governor tests: no step-down action removes a filter or shortens a question | `make check`; its own | P B R I |
| PAIR-01 | Each minus collects exactly one OK sample, and training uses yes and no examples in equal number (REQ-MINUS-UNDO, REQ-SYSTEM-LABELING) | Host fixture tests in `content-filtering` with a fake bridge and the pinned plugins: a minus sends exactly one OK sample, picked only from items that left the viewport unmarked in the same page session, never the marked item or another marked item, never on a site that is off; with no scrolled-past item the OK sample is pending and the next scrolled-past item fills it. `FeedbackTransition` property tests: undo removes the mark and its OK sample. `ExportPreview` property tests: rows are hashed only during an export, over rows already cut to the storage window; no export holds an OK sample whose text hash equals any marked row's, including marks from another device; a pair that loses its OK sample this way is not a training pair; the check's hashes are neither stored nor exported, and capture removes nothing. `ClusterRun` property tests: the training set holds exactly as many yes as no examples, each OK sample is a no example for exactly the filters its mark trains, and a pair with a removed or pending row is never used | `make check` | P B |
| SEC-02 | Encrypted transit and recipient-bound authorization (REQ-ENCRYPTED-TRANSIT) | Section 32.2 network integration fixtures reject HTTP, TLS below 1.2, invalid, expired or wrong-host certificates, redirects and credential forwarding; inspect built app and extension ATS settings for weakening exceptions | `make check-transfer-security`; archive inspection | P B R |
| DATA-01 | Processing authority follows section 31.9; transfer, isolation, storage and deletion follow sections 32.2 and 32.3 | Bind a reviewed processing record to the corpus or destination policy revision. Negative fixtures deny missing, stale or mismatched records, subscriber consent substituted for another subject's authority, and raw-text fallback; reject ineligible snapshots before transfer and stale policy before training/publication. Existing integration journeys seed withdrawal/retry, erasure/upload races, cross-tenant reads, protected-data unavailability, staging expiry and provider retention/deletion; observe disk, network and logs. Technical checks validate the approved record's use, not the legal conclusion. The destination half runs here; the corpus half runs in the training repository, which holds the corpora and `scrub` (20.7) | `make check-training-privacy`; its own | P B R T |
| CON-02 | Secure-delivery wire and schema conformance | Validate batches, snapshot index records and releases against `secure-delivery.schema.json`; cross-language fixtures reject duplicate keys, UTF-8 byte excess, duplicate IDs, paths or profiles, mismatched digests/counts, missing or reordered index entries, mixed snapshots, absent blob references, incomplete provenance, nonpaired/over-window rows, and filter records that differ from the confirmed preview's, break a `FilterDefinition` rule, repeat one domain, repeat an answer text under the bounded-text Unicode rule, name a hiding answer the record does not list, or disagree with the header's `filter_count`; a snapshot with 1,024 maximum-size filters on 1,024 domains succeeds as bounded records. A snapshot over 4,096 examples, over 16 MiB and over 1,024 file entries succeeds as bounded streamed batches; oversize batches, partial training and a cross-batch marked/OK collision fail | `make check-delivery-contracts` | P B |
| MODEL-06 | Authenticated, compatible releases only | Section 32.4 fixtures accept paired releases and primary-only user imports without project approval; reject a wrong audience or owner, unknown or revoked keys, tampering, executable payloads, replay, unsafe archives, a non-basal base and mismatched parent lineage. The release schema and the signature check are DecisionKit's and are tested there (20.8); trust, key enrollment and replay state are this repository's | `make check-model-trust`; its own | P B R I |
| MODEL-08 | The model import contract is published, versioned and tagged by the inference repository; the product and the training repository pin it, and the copy the app was built with is the only authority on what may be imported (REQ-USER-MODELS, REQ-BASAL-MODELS) | In the inference repository (20.8): `check-contract-version` fails a change under `contract/**` or to `BasalRuntime`'s format-2 rules that does not raise `contract/VERSION`, and its pipeline tags each new version when that change merges to its `main`, independently of any app release. Here: `tools/repo check-pins` fails when `Package.resolved` pins DecisionKit at a revision that is not a tag of the inference repository; the pin is a protected lock file. In the training repository (20.7): `model-import.lock.json` records the inference tag, the contract `VERSION` and a tree hash per contract path; its build fails when the lock is missing or when the fetched contract's tag or hashes differ from it, and `check` and `package` refuse to write a release when the pinned `VERSION` is behind the latest contract tag or when the report comes from another tag, so a new tag never reddens a build that changed nothing. Fixtures: an edited contract path without a `VERSION` raise, a lowered cap without a `VERSION` raise, a product pin at an untagged revision, a training lock at an untagged revision, and a `package` run with a report from another tag each fail ([ADR-0037](adr/0037-inference-repository.md)) | `make check-fast`, release pipeline; the other repositories' own builds | C P B R T I |
| MODEL-07 | Installation is recoverable and stays within the runtime envelope (REQ-MODEL-ATOMIC) | Section 32.5 app and extension integration tests inject disk-full, load or self-check failure, termination before and after commit, concurrent activation and garbage collection, OS re-preparation and rollback; assert no mixed tuple and no doubled resident generations | `make check-model-install`; device lifecycle journey | P B R |
| APP-01 | Apple review and privacy evidence match the shipped behavior | Section 32.6 release checklist compares observed traffic and formats with the privacy policy, App Privacy answers, rights and processor compliance, controls and working review access; missing evidence fails; a maintainer approves the app release, not users' private imports | `make check-apple-submission`; human release block | R |
| VIEW-01 | Every user can see, remove and count rows; retention is off by default and only a confirmed user policy permits expiry; an export sends only the confirmed preview (REQ-DATA-VISIBILITY) | `CollectionStatistics`, `RetentionTransition` and `ExportPreview` properties enforce [section 9](09-data-architecture.md#retention-policy): no age deletion under `KeepForever`, positive whole days, exact cutoff, whole-pair expiry, original timestamp, policy revision races, suspended catch-up, tombstones and no resurrection. Journeys cover fresh/upgrade defaults, enable/change/disable, confirmation, pending/expired counts, withdrawal and manual erasure. R3 tests expired-preview invalidation between batches and offline replay; due rows never export. The preview shows every filter the export sends, a filter the user leaves out is absent from the snapshot, and the exported filter records equal the confirmed preview's. Retain local/iCloud/export erasure checks and the sync-off warning | `make check`; Buildkite step | P B |
| CFG-01 | The configuration is the same on every synced device, converges within the caps, restores without loss and holds no captured content (REQ-CONFIG-SYNC, [ADR-0040](adr/0040-configuration-sync-and-history.md)) | `ConfigurationMerge` property tests in `filter-settings` over generated histories: the result and its ID are the same for either head order and any arrival order; it never puts two filters on one domain or holds more than 1,024 filters or 32 documents, and when both heads add or replace a filter for one domain, the merged revision holds the filter of the head with the lower revision ID and a conflict that names the rule holds the other with its full definition; when one head removed an imported site and the other edited or added a filter for one of its domains, the merged revision keeps that filter, inactive while no site covers its domain, and records the removal as a conflict; every addition in either head is in the revision or in a conflict; a switch changed both ways ends off; the function reads no clock (lint bans time APIs in the module's domain target, PURE-01). `ConfigurationRestore` tests: the new revision's content equals the kept one's, its parent is the current head, no revision is removed, content that fails current limits is listed and not restored, a filter whose domain no restored site covers is restored inactive, and a stale head is a conflict. History tests: pruning keeps exactly the 100 most recent revisions and no unreferenced definition or document, the same on every device; a configuration erasure removes every revision, definition, document and conflict, and a pre-epoch revision from an offline device is discarded. Type tests: `ConfigurationRevision` has no field for a capture, OK sample, event, statistic, consent record, Safari access or model weights (TYPE-01). Integration tests run two device stores against an in-memory CloudKit fake through `SyncPort`; FORM-01 checks the configuration model of [section 23](23-feature-maps-and-formal-verification.md#233-formal-checks-form-01). SMK-01 journeys run both acceptance scenarios of [section 10](10-critical-data-flows.md#configuration-sync-and-restore) on two devices signed in to one test iCloud account, and SEC-01 finds no fixture capture text in any configuration record | `make check`; Buildkite step; release pipeline | P B R |
| SITE-01 | unpolar runs only on sites that are on, and each supported site is on unless the user turned it off (REQ-SITE-CHOICE) | `PreferencesTransition` and `SiteStatus` property tests in `filter-settings`: with no stored choice every catalog site and every confirmed import is on and filtering is on; a stored off survives any catalog change; `AdoptCatalog` records off for a bundled plugin that supersedes a document stored off, also when that off arrives in a later synced revision, keeps an existing choice, is idempotent, leaves the choice unchanged when the document is later removed, and keeps the document superseded when a later catalog drops the plugin; it runs again when a later synced off arrives although the pair is recorded; until it commits, or when its write fails, that plugin is `Paused(settingsPending)`; `MarkSeen` and the supersession pairs never enter a configuration revision; removing a document drops its stored choice; configuration merges compare site switches by effective value; a document whose `format` this version does not read is `Unsupported` and never runs; a superseded document cannot be switched and never runs; `notGranted` Safari access yields `NeedsSafariAccess` and leaves the choice on; a site ID unknown to this version is kept and stays inactive; and status follows the section 6 order; plugin fixture tests in `content-filtering` with a fake bridge: on a site that is off, a 200-item feed yields zero extracted items, native messages and minus controls; on a site that is on with no active filter, it yields zero inference requests and zero dimmed items; popup fixture tests assert the status line of each row of the section 6 wording table, including the no-filter line, the Allow button for an imported site that needs Safari access and the "New" marker only for a site added by an update or an import; and turning the site off with dimmed items reveals them and makes pending results stale; with the revision changed under a hidden page, the page applies nothing new while hidden, and when it becomes visible it checks the revision, reveals the site's dimmed items and drops pending results; `tools/repo gen-sites` fails on `<all_urls>` or a host outside the catalog in the manifest's required `host_permissions` or `content_scripts`, on a `sites` entry whose plugin the pinned package does not contain, and on optional host access other than the single `https://*/*` entry that imported sites need ([section 6](06-plugin-architecture.md#the-site-document-engine)); in the sites repository (20.9) every `plugin.json` names only literal `https` hosts, with no `<all_urls>` and no wildcard host; SMK-01 journeys turn a site on and off from the popup and from the app and see dimming stop and resume (from the app, after Safari returns to the foreground), and run the fresh-install, denied-permission and upgrade cases of [section 6](06-plugin-architecture.md#compatibility-and-resilience) ([section 6](06-plugin-architecture.md#choosing-sites)) | `make check-fast`, `make check`; Buildkite step; its own | C P B S |
| SITE-02 | An imported site is a validated document the user pasted, and nothing else (REQ-IMPORTED-SITES) | `SiteDocument` construction tests reject an unknown or duplicate key, a wrong type, a missing field, a `format` other than 1, a name over 60 characters or with a control, formatting or bidirectional character, more than 4 patterns, a pattern that is not `https`, whose host is not literal (a wildcard, a port, credentials or an IP address) or has no registrable domain (such as `co.uk`), or whose path holds a wildcard anywhere but at its end, more than 8 item rules or 4 text selectors, a selector outside the grammar of [section 6](06-plugin-architecture.md#the-site-document) or over 120 characters, a document over 8,192 bytes, a 33rd saved document, and patterns overlapping a bundled plugin's or another document's; each rejection names the field and the limit and stores nothing. A saved document that a later update's bundled plugin comes to overlap on any pattern is `Superseded` as a whole with its own choice unchanged, and the engine is not registered for it. `ImportedSiteTransition` property tests: a confirmed import writes no site choice, so its site is on, identical bytes give the same `SiteId` and a changed byte a different one, and removal leaves no copy, no row deleted and, in the same configuration revision, no filter of a domain no other site covers, while a domain another site still covers keeps its filter ([ADR-0045](adr/0045-one-filter-per-domain.md)). In the sites repository (20.9): the TypeScript validator passes the conformance fixtures, each published document validates and extracts at least one item from its fixture page, and engine fixture tests show that selectors outside the grammar never reach the DOM query, extraction stays within `item_text_byte_cap` and a rule matching nothing reports `Degraded`. Here: the Swift `SiteDocument` passes the same conformance fixtures at the pinned commit, and a document is registered only while its site is on and its host access is granted. Extension fixture tests: the popup requests exactly the patterns of the saved document whose Allow button or switch the user pressed, with no wider pattern, no pattern absent from a saved document and no request while the agreement is missing; a denied grant leaves the site `NeedsSafariAccess` and registers nothing. Lint and build inspection: no `eval`, `new Function`, `Blob`/`data:` script URL, `scripting.executeScript` with imported text or dynamic import of stored text anywhere in the extension or the app; no network request on any import path; the app contains no document index. SMK-01 journeys paste a fixture document, see the preview and the not-reviewed statement, confirm, find the site on and reading nothing, press Allow in the popup, see an item dimmed on a fixture page, and remove it, after a confirmation that names how many of its filters go, and see the page revealed; with a fixture catalog that supersedes a saved document, the document's filters are listed with it, no new filter can be added there, and one copied to the bundled plugin runs there ([ADR-0035](adr/0035-imported-site-plugins.md), [ADR-0038](adr/0038-site-plugins-repository.md)) | `make check-fast`, `make check`; Buildkite step; its own | C P B S |
| LEGAL-01 | The user accepts the current terms before use, and every document and store declaration matches the system (REQ-INFORMED-CONSENT) | SMK-01 journeys on a fresh install: the app shows exactly one agreement and the app and extension do nothing before it is accepted; a changed document version shows it again; existing-data erasure/retention controls remain available after withdrawal or a document update. The `consent` module's `AgreementState` tests cover `missing`, `current` and `outdated` and the extension's background answers `off` for every site until the state is `current`; the consent record appears in no iCloud payload and no export; exports and uploads stop at a per-transfer confirmation. A summary fixture test asserts that the sites bullet of the agreement summary states that every supported site, including one added by an update or imported, is on until the user turns it off ([ADR-0041](adr/0041-sites-on-by-default.md)). Release verification: the archive holds the current documents with matching digests and a complete generated Acknowledgements file. Bundle privacy manifests and `platform/apple/legal/app-privacy.yaml` match observed collection under 31.1, including SDKs; "Data Not Collected" is not hardcoded for Premium. Missing processing and consent-validity assessments under 31.9 fail the affected release; tests do not establish a legal conclusion ([section 31.6](31-privacy-consent-and-legal-notices.md#316-documents-and-store-declarations)) | Buildkite step; release pipeline | B R |
| MEAS-01 | The framework releases a trained model only when the measurement shows it is no worse than its original, and the measurement cannot be steered (REQ-MEASURED-RELEASE, [ADR-0047](adr/0047-measured-training-and-premium-model-history.md)) | In the training repository (20.7). `SplitPlan` property tests: a pair is a test pair exactly when the hash of its marked row's `group_id` and the fixed salt is below the test share, whatever else the snapshot holds, so a test pair of a snapshot is a test pair of every larger snapshot; no test pair, no pair that holds a row with the `group_id` of a test pair's OK sample and no pair that holds a row with the stored text of a test row, exact or near duplicate, is in an input of clustering, `basal-finetune`, `basal-calibrate` or a distillation; no retention-suite case is in any of those inputs; a test decision carries no gold answer, and a test pair given no cluster or a dropped one yields none. `MeasurementGate` property tests on the pure verdict, with fixture constants: the same answers and constants give the same record; a candidate whose answers equal its original's is `noWorse` for any margin; raising the candidate's hide probability of a marked test row, or lowering it for an OK sample, never turns `noWorse` into `unproven`; a verdict is `noWorse` exactly when every gated statistic's lower bound is at or above minus its margin; fewer test pairs than the minimum or a tuple that left an item unanswered yields no record. A command-line test compares the options of `measure` with a fixed list that holds no score, margin, seed, split or constants option, and `measure` exits with an error while a constant in the protected constants file is unset. `package` tests refuse a model that `train` produced or `derive` made from one when it has no record, an `unproven` record, a record whose tuple hashes, snapshot digest or metrics version do not match, a record for another profile, or a record whose constants and suite digest is not that of the protected constants file, and accept a `noWorse` record that carries that digest. The guide's example (TOOL-01) runs the whole pipeline on a synthetic fixture suite; its measurement step calls the function the `measure` command wraps, with fixture constants and enough fixture pairs to pass their minimum, because the command itself reads only the protected file: the normal run must end `noWorse`, a run trained on swapped labels must end `unproven`, naming a test-pair statistic, and `package` must refuse both records, because fixture constants are not the protected ones. The constants file is a protected path there. The Premium pipeline in the private repository calls the tagged `measure` and `package` and runs its own copy of this gate. Here: `tools/repo check-models` fails a project release in which a model with a fused adapter, or a model derived from one, lists no `noWorse` record | its `make check` and its build; `make check-models` | B R T |
| MEAS-02 | The app shows a measurement record and never decides by it, and a user can go back to any delivered release (REQ-MEASURED-RELEASE, REQ-PREMIUM-MODEL-HISTORY, REQ-USER-MODELS) | In the inference repository (20.8): `ArtifactValidation` fixtures admit a release whose profile lists no measurement record; admit one whose listed record matches its digest and schema; refuse one whose listed record has a wrong digest, an unknown field or row text, as they refuse any malformed listed blob; and give the same result for two well-formed records that differ only in their values or verdict. Here: the model screen journey shows the record of a fixture release and "not measured" for one without; with two fixture releases whose records differ, the model screen and the history list order them by date and show no rank, badge or recommendation; `ActivationTransition` tests activate an older trusted release chosen by its digest as an explicit choice, with a new generation, without lowering the replay high-water mark of [section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust), and its input type holds no measurement record. In the private Premium repository, when it exists: the history lists every delivered release the service keeps, lists no withheld model, orders by date only, and a removal request deletes the release and its record | `make check`; Buildkite step; its own | P B I |
| TOOL-01 | The public framework runs the project's own device checks, and Premium uses the same framework (REQ-USER-MODELS, REQ-PREMIUM-SAME-TOOLS) | In the training repository (20.7): `local-training check` runs `decisions check`, the command this repository's `make check-models` and `make check-artifact` run, built from the inference tag its lock pins, with no second implementation; the guide's example (cluster, match and suggest, train with `basal-finetune`, export with `basal-export-gguf` and calibrate with `basal-calibrate`, measure, check, package, import) runs end to end on a tiny fixture model in basal's format; `local-training` runs basal's tools only at the pinned basal tag; the Premium pipeline in the private repository calls only tagged `local-training` commands for clustering, training, derivation, measurement and checks, and runs its own copy of this gate; its own graph check fails when a test that imports the Swift helper or the `decisions` command lacks the `apple` marker, when its portable target or a `linux` step selects an `apple` test, or when its `macos` run does not select every `apple` test, so a Linux run never skips one silently ([section 8.11](08-ml-architecture.md#811-open-source-training-framework)) | its `make check` and its build | T |
| PRIV-03 | Collected data is handled as special-category data (REQ-SENSITIVE-BY-DEFAULT) | Unit tests: every store of captures, events, snapshots, filters, imported site documents, trained and suggested filter lists, measurement records, personal models and the model choice lives in the App Group container on every platform, never the app's private container, and sets `isExcludedFromBackup` and, on iOS and iPadOS, file protection `complete`; these types have no printable description, so logging them does not compile; the sync port refuses to run until the accepted agreement that discloses sync is recorded and the sync setting is on, and writes the sensitive fields only as encrypted values. SMK-01 journeys read the protection class and backup flag of stored files, prove that a fresh install's sync setting is on after acceptance and stays off after the user turns it off, prove that export and upload stop at a confirmation naming the destination, and on a Mac mark an item in the extension and see the row on the app's Collected data screen (the extension and the app share one store) ([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)) | `make check`; Buildkite step | P B |
| FORM-01 | Activation and capture state machines hold their invariants | TLA+ models ([section 23](23-feature-maps-and-formal-verification.md)) | Buildkite step | B N |
| LIC-01 | Only commercially usable inputs (REQ-COMMERCIAL-USE) | `tools/repo check-licenses`: every bundled tokenizer/model asset, the bundled Public Suffix List snapshot and every vendored basal fixture is `approved` in root `licenses.yaml`; `excluded` or unknown fails. The training repository runs the same check over its own register for every dataset or corpus named in a training, derivation or answer corpus manifest, and a corpus manifest without the personal-data scrub record (section 14) fails there (20.7); the inference repository runs it over its own register for the llama.cpp source and the basal fixtures it vendors and builds (20.8) | `make check-fast`, release pipeline; their `make check-fast` | C P B R T I |
| FREE-01 | Everything except Premium managed training works without paying or an account (REQ-FREE) | No module in the public repository imports StoreKit or calls a Premium API (DEP-01 banned imports); Premium code exists only in the private repository; SMK-01 journeys run on a fresh install with no purchase and cover filtering, model choice, import and rollback | `make check-fast`; Buildkite step | C P B |
| OSS-01 | The public repository builds the complete free app (REQ-OPEN-SOURCE) | `tools/repo check-open-source`: `LICENSE` is Apache-2.0, no module, lock file or pipeline references the private Premium repository or its credentials; APL-01 builds without Premium secrets and without the training repository, with the inference and sites repositories fetched only at their pinned tags; the Premium App Store build is assembled only in the private repository. The training, inference and sites repositories run the same check for their own `LICENSE` and locks | `make check-fast`; their `make check-fast` | C P B T I S |
| SEC-01 | No browsing-data egress or persistence without consent | Network, filesystem and diagnostic observation in smoke journeys, including a journey with iCloud sync off that observes no CloudKit traffic; fail text, filter questions, probabilities or vectors in diagnostic output | Buildkite step | B R |
| POL-01 | Gate configuration changes need a human | Protected paths (20.4) insert a block step | Buildkite step | B |
| PKG-01 | New third-party dependency needs a human | Lock file is a protected path | Buildkite step | B |
| REL-01 | Releases contain only their scheduled capabilities and retain prior protections | `tools/repo check-release` compares registry `target_release`, real imports, generated steps and sealed payload scope; fixtures accept an R1 `device-sync` edge and reject an R1 `training-export` dependency ([ADR-0043](adr/0043-icloud-sync-ships-in-r1.md)), a bundled plugin whose `sites` entry is not scheduled for the release ([ADR-0044](adr/0044-r1-bundles-only-x.md)), any training code or training dependency at all ([ADR-0036](adr/0036-separate-training-repository.md)), a model asset that is not a scheduled prebuilt default, a lowered scope and a missing current gate; SMK-01 proves R1 captures with no model activated and imports with no training CLI | `make check-fast`, `make check`; release pipeline | C P B R |

Failure behavior for every gate: nonzero exit, the failing file and rule ID in
the output, and no automatic retry except for a lost Buildkite agent. An empty
test selection, a skipped module or a tool that cannot parse a file is a failure.

SITE-01/REL-01 also reject test-only fixture hosts, routing and resources in the
Release product. Qualification and release-compatible fixture access are owned by
[section 22.3](22-apple-verification.md#223-debugging-and-observable-smoke-verification).

**TOK-01 and DEC-02 fixtures.** Each case renders the complete format-2
prompt with the production renderer for a fixture filter set and tokenizes it.
Failure of any assertion fails the gate. The fixtures and their tests live in
the inference repository's `contract/` and run there (20.8); this repository
reruns them through the pinned `decisions check`.

| Fixture class | Why it is the worst case |
|---|---|
| The DEC-01 golden prompts, rendered by basal's own code with each shipped model's files | The reference renderings, both languages |
| Longest English post at `item_text_byte_cap`, cut to the storage window | Most characters in the state |
| Polish text with diacritics, also in NFD | More bytes per character; the language rule |
| Emoji and joined emoji sequences, CJK | Most tokens per byte |
| Text full of placeholders (`[URL]`, `[EMAIL]`, `[HANDLE]`, `[NAME]`) | Short repeated pieces that tokenize badly |
| Special-token strings inside the post, a question or an answer | Page or filter text must not produce control tokens |
| Empty and one-character posts | Cut and format edge cases |
| The longest allowed filter (300-character question, 5 answers of 60 characters) | The longest suffix |

Assertions for each fixture and for random Unicode text up to the byte cap:

1. Swift (llama.cpp) and Python (Hugging Face) give the same token IDs for the
   same rendered prompt, for the full and the trimmed tokenizer.
2. Special-token strings in a post, question or answer yield only ordinary
   tokens after the zero-width-space neutralization, and the rendered prompt
   equals basal's rendering of the same request.
3. The longest prompt (template, a state at the storage window, the longest
   allowed filter, prefill) fits `n_ctx`; a filter that does not fit is
   rejected when it is saved.
4. The state equals the stored-window text: never cut further and never longer.
5. Every format-2 code is one token of each shipped tokenizer.
6. A seeded change (one vocabulary entry, one character of the system message
   or of the prefill) fails the gate.

## 20.4 Protected paths

Changes under these paths make the Buildkite `policy-gate` step upload a block
step. The build cannot pass until a member of the maintainers team unblocks it.
The step runs on every build. It reads the patterns from one file,
`tools/repo/protected-paths.yaml` (protected because it is under
`tools/repo/**`), and it also blocks when the TINV-01 inventory diff reports a
removed test. No other file lists these patterns.

- `.buildkite/**`, `.githooks/**`, `tools/repo/**`, `Makefile`
- `.gitattributes`, because marking a path vendored or generated removes it
  from CMT-01 (section 20.5)
- `modules.yaml` fields `target_release`, `release`, `requirements`, `depends_on`, `languages`, `kind`, `sites` (a new
  site widens what the extension can read, [section 6](06-plugin-architecture.md#site-plugins))
- Lint, format and compiler configuration (`.swiftlint.yml`, `eslint.config.*`,
  `tsconfig*.json`, `pyproject.toml` tool sections, Swift settings in `Package.swift`)
- Lock files: `Package.resolved`, `pnpm-lock.yaml`, `uv.lock`, `skills.lock.json`
- Verification skills: the `verification_skills` patterns (SKL-02)
- `licenses.yaml` (license register)
- `perf/budgets.yaml`, `perf/memory-ledger.yaml`, model manifests, mutation and
  property budget files, test inventory baseline
- The sites pin in `pnpm-lock.yaml`, listed with the lock files above: it
  decides which plugin code, which document format and which engine the
  extension ships, and loosening any of them widens what the extension may read
  on a user's pages (SITE-01, SITE-02). The format, the plugins' `plugin.json`
  files and the published documents are protected in the sites repository
  ([section 20.9](#209-the-sites-repository))
- The DecisionKit pin in `Package.resolved`, listed with the lock files above:
  it decides which engine and which model import contract the app ships
  (MODEL-08). The contract, the basal register and the format-2 fixtures are
  protected in the inference repository
  ([section 20.8](#208-the-inference-repository))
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
A comment fails the commit in `pre-commit` and fails the Buildkite build
([task 010a](r1-delivery/tasks/010a-zero-comment-gate.md)). CMT-01 wins over
any instruction that asks for a comment, such as a `ponytail` shortcut marker.

- Checker: the `comments` check of `bajor/buildkite-pipelines` from `v1.5.0`,
  pinned by tag. `make check-fast` runs it from the cached checkout of the tag,
  and Buildkite runs it as a `check: comments` plugin step. It parses Swift,
  TypeScript, JavaScript, Python and shell with the tree-sitter grammars of a
  pinned ast-grep, flags Python docstrings, and reads the staged bytes of each
  file, so `pre-commit` checks exactly what the commit contains. A file the
  grammars cannot read, such as one that is not UTF-8, fails. Comment markers
  inside strings, regular expressions and heredocs are not violations.
- Allowed tool metadata, fixed in the shared check: a shebang with an
  absolute interpreter path that starts a file, and a `// swift-tools-version:`
  first line of `Package.swift` that holds only the version. Legal text stays
  in `LICENSE`, `NOTICE` and vendored third-party files, which a staged
  `.gitattributes` file marks `linguist-vendored` and the check skips, as it
  skips `linguist-generated` files. Attributes from any other source, such as
  `.git/info/attributes`, are ignored.
- Coverage: `tools/repo` fails a first-party file under a module path whose
  language the shared check does not read, so a new language cannot bypass
  CMT-01.
- Gherkin: the `.feature` files of task P08 and of the
  [follow-up cards](r1-delivery/bdd-follow-ups.md) are first-party source.
  **[verified, [README at `v1.5.0`](https://github.com/bajor/buildkite-pipelines/blob/v1.5.0/README.md#comments), read 2026-11-29 UTC]**
  The shared check does not read Gherkin, so task 010a pins a tag whose check
  does, adding Gherkin there first if no tag reads it.
- Second layer: ESLint `noInlineConfig: true` and ruff `--ignore-noqa` make
  suppression comments ineffective even before CMT-01 rejects them.
- Fixtures: the shared repository's `tests/comments.bats` has passing literals
  and failing comments for every supported file type.
- **[verified, executed check, 2026-11-29]** Parse errors do not fail CMT-01.
  The grammars mark valid Swift `for try await` and TypeScript variance
  annotations as errors, yet still report every comment in and around them;
  TYPE-01 checks syntax
  ([bajor/buildkite-pipelines#16](https://github.com/bajor/buildkite-pipelines/pull/16)).

## 20.6 Agent harness hooks

In the product repository (configuration is a protected path):

1. Claude Code `.claude/settings.json`: `PreToolUse` on Bash denies
   `git commit --no-verify`, `git commit -n`, `git push --no-verify`, changes to
   `core.hooksPath`, and force pushes. A `Stop` hook runs `make check-fast` and
   exits 2 with the failure output, so the agent continues until it passes.
2. `CLAUDE.md` contains `@AGENTS.md`, so Claude Code and AGENTS.md-reading
   harnesses get one instruction source.
3. Codex, OpenCode and the Antigravity CLI: configure the equivalent hook through each harness's
   installed hook or extension mechanism in PR [7/8]. **[assumption]** Each
   harness supports a pre-tool and end-of-turn hook; record any gap. Buildkite
   remains the authority when a harness has no hook.

**Acceptance:** for each gate, a seeded violation (a comment, an undeclared
import, a removed test, a raised budget, an edited vendored skill, a lint
disable) fails at the earliest stage listed. A change confined to any one
pattern in `tools/repo/protected-paths.yaml`, and a change that removes one
test, each leave the Buildkite build blocked until a maintainer unblocks it
(one `policy-gate` fixture per pattern).

## 20.7 The training repository

**[design choice]** `et/unpolar/unpolar-training`
([ADR-0036](adr/0036-separate-training-repository.md)) runs the same layers as
this table: harness hooks, `pre-commit`, `pre-push` and a Buildkite build that
is the merge authority, calling its own `make` targets. A row of the gate
catalog carries stage `T` where its mechanism describes work in that
repository: TOOL-01, which runs there and nowhere else; MEAS-01, except its
check of project releases, which runs here; the clustering half of CAT-01,
whose release assertion stays here; MODEL-04's `DerivationRun` type;
the training half of MODEL-08;
PRIV-01's `scrub` fixtures; DATA-01's corpus half; LIC-01 over its own
register; HIST-01 over its own metrics history; BDD-01 over its own
scenarios, on the runner task 066b-bdd qualifies; and OSS-01 over its own
`LICENSE` and locks. Its build runs on every
change to it; no nightly or release pipeline is defined there.

The source-quality and hygiene gates that every repository needs (FMT-01,
LINT-01, TYPE-01, TEST-01, PROP-01, MUT-01, SIZE-01, CMT-01, HYG-01,
SKL-01 and DIAG-01) hold there under the same rules, with its own hooks and build over its
own files; their rows describe this repository and are not restated for it.
MODEL-01, MODEL-04, MODEL-05, TOK-01, DEC-01, DEC-02 and PERF-08 are not
reimplemented there at all: `check` runs the inference repository's
`decisions check` from the pinned tag.

Protected there: `model-import.lock.json`, `product.lock.json`, its pipelines,
hooks, `Makefile`, lock files, license register, the measurement constants
and retention-suite digests (8.9) and the basal tag it calls. The product
repository's gates are unchanged, and no gate here depends on that repository
being present: the app builds, validates and imports without it (OSS-01,
MODEL-03).

## 20.8 The inference repository

**[design choice]** `et/unpolar/unpolar-inference`
([ADR-0037](adr/0037-inference-repository.md)) runs the same layers as this
table: harness hooks, `pre-commit`, `pre-push` and a Buildkite build that is
the merge authority, calling its own `make` targets. A row of the gate catalog
carries stage `I` where its mechanism describes work there: the contract and
tagging half of MODEL-08; DEC-01, with `decisions serve` and the vendored
format-2 fixtures; TOK-01; PERF-08's envelope and build checks; PERF-01's
comparison of the Mac Metal build with its CPU reference; the contract
cases of MODEL-01, MODEL-03, MODEL-04, MODEL-05, MODEL-06, MEAS-02 and DEC-02; PERF-03
over the engine ledger; BUDGET-03 over `contract/profiles.yaml`; LIC-01 over
its own register; HIST-01 over its own metrics history; BDD-01 over its own
scenarios, on the runner task 066c-bdd qualifies; and OSS-01 over its own
`LICENSE` and locks.

The source-quality and hygiene gates that every repository needs (FMT-01,
LINT-01, TYPE-01, PURE-01, TEST-01, PROP-01, MUT-01, SIZE-01, CMT-01, HYG-01,
SKL-01 and DIAG-01) hold there under the same rules, over its own files.
`DecisionContract` and `ModelAdmission` are pure under its PURE-01, which is
what lets the product's `model-management` Domain import them
([section 5.6](05-monorepo.md#56-allowed-dependencies)). No model weights enter
its git history (HYG-01); its fixtures are synthetic, or tiny fixture models in
basal's format.

Its device harness, `bench/`, runs on the device-lab queue of
[section 24.3](24-buildkite-automation.md#243-queues-and-hardware) under the
same per-device locks as the product's device steps, so the two repositories
never use one device at the same time. Its measurement records live in its own
`docs/measurements/`, and every engine value in `contract/profiles.yaml` cites
one (BUDGET-03).

Protected there: `contract/**` and its `VERSION`, the basal register, the
vendored format-2 fixtures, the pinned llama.cpp source and its build flags,
its pipelines, hooks, `Makefile`, lock files and license register. A change to
any of them waits for a maintainer, as POL-01 does here. It depends on neither
the product nor the training repository: it builds, tests and tags without
either.

## 20.9 The sites repository

**[design choice]** `et/unpolar/unpolar-sites`
([ADR-0038](adr/0038-site-plugins-repository.md)) runs the same layers as this
table, with its own hooks, `make` targets and a Buildkite build that is the
merge authority. A row of the gate catalog carries stage `S` where its
mechanism describes work there: the `plugin.json` checks of SITE-01; the
validator, engine and published-document cases of SITE-02; PRIV-01's
no-author-field plugin fixtures; BDD-01 over its own scenarios, on the runner
task 036a-bdd qualifies; and OSS-01 over its own `LICENSE` and locks.
PERF-04's byte caps are measured here, on the built extension that bundles the
pinned plugins.

The source-quality and hygiene gates that every repository needs (FMT-01,
LINT-01, TYPE-01, PURE-01, TEST-01, PROP-01, MUT-01, SIZE-01, CMT-01, HYG-01,
SKL-01 and DIAG-01) hold there under the same rules, over its own files. Its tests run
plugins and the engine over synthetic DOM fixtures without a browser; the
Safari journeys (SMK-01) and the host cases of SITE-01, SITE-02, PERF-04,
PERF-06 and PAIR-01 run here, against the pinned commit. Its fixtures and
published documents hold no real user content and no captured page text.

Protected there: the `SitePlugin` contract and its `VERSION`, the site-document
format with its conformance fixtures, every `plugin.json`, the `documents/`
folder, its pipelines, hooks, `Makefile` and lock files. A change to any of
them waits for a maintainer, as POL-01 does here. It depends on neither the
product nor the inference or training repositories: it builds and tests
without them.
