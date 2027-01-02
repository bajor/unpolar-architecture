---
type: Architecture View
status: Proposed
---
# 9. Data, privacy and explicit state ownership

**[user requirement, 2026-12-21 UTC; amended 2027-01-01 UTC by ADR-0101]**
No release collects or sends user content to the developer, no release syncs
data via iCloud, and no release trains or fine-tunes models
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
In every release (**R1**, **R2**, **R3**) the app stores no browsed or marked
content beyond the memory-only decision cache.
The app persists the agreement, the site switches, the filters,
`DecisionSettings`, `ImportedSiteRevision` (imported site documents and
bundled-default removal tombstones, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)),
`DeviceSiteState` and the preparation stamp from R1, and from post-optimization
**R3** (`BYOM-01`..`BYOM-07`) imported custom dense models and model choices,
all on the device as small atomic revisioned files (no SQLite WAL in the
extension handler, preventing iOS `0xdead10cc` suspension kills under
`NSFileProtectionComplete`;
[ADR-0055](adr/0055-inference-only.md),
[ADR-0064](adr/0064-architecture-review-hardening.md)). The probability
cache is memory-only ([below](#cache-identity-and-lifetime)).

**[design choice]** Persistent state is immutable input/output data for pure domain
transitions. Only named effect adapters persist it. There are no global mutable
stores, shared singleton state or implicit preference/model reads in the core.
The [contract catalog](07-module-catalog-contracts.md) owns API semantics.

| Entity | Single authoritative owner | Required identity/provenance |
|---|---|---|
| Ephemeral content observation | content-filtering | Page/session, native content key or scoped fallback, text revision, selected representation and bounded input digest; never persisted beyond the decision cache |
| FilterObservation | content-filtering | Exact weights/tokenizer/calibration/runtime/profile revisions, item input digest, filter question digest and context revision; answered with probabilities or unavailable ([section 7](07-module-catalog-contracts.md)) |
| ConsentRecord | consent, per device and never synced | Monotonic `consentRevision` (incremented on both `Accept` and `Withdraw`), accepted document version, SHA-256 digests and consent timestamp in `Sensitive/` App Group store (`CompleteFileProtection`, never synced) |
| UserPreferences | filter-settings, per device and never synced | Immutable revision, enable/reveal settings, filtering on/off, the user's explicit on/off per `SiteId` (a site without one is on) ([section 6](06-plugin-architecture.md#choosing-sites)) |
| FilterRevision | filter-settings, per device and never synced | Immutable revision of the user's filters on this device: for each `RegistrableDomain`, at most one filter (displayed using the canonical `RegistrableDomain` as filter name and `QuestionDefinition.question` as question name), with its `FilterId`, its questions (one to three on iPhone and iPad, one to nine on the Mac, in order, [ADR-0066](adr/0066-three-ios-nine-macos-questions.md)), each with 2 to 5 answers (each an `AnswerId` and its text, in order), hiding `AnswerId`s and threshold, and the filter's active flag and origin (written by the user or added from an example); a filter whose domain no site of this app version covers is kept unchanged and inactive ([ADR-0033](adr/0033-user-filters-with-gates.md), [ADR-0042](adr/0042-site-filters-with-answer-choices.md), [ADR-0045](adr/0045-one-filter-per-domain.md), [ADR-0056](adr/0056-filters-stay-on-their-device.md)) |
| DecisionSettings | filter-settings, per device and never synced | `schemaVersion: 2` (lossless `v1 -> v2` migration, preserving non-multiples of `100` for `cacheEntries`): per-post timeout, `lateDecisionAction`, off-screen window, priority lookahead, max visible posts, per-minute uncached-post cap, result cache size, and monotonic `statsResetGeneration`, each within the bounds of [section 29.9.1](29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache) ([ADR-0057](adr/0057-five-seconds-per-post.md), [ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)) |
| InferenceRuntimeStats | content-filtering (sole writer `.appex` on iOS & macOS) / filter-settings (reader & prune), per device and never synced | Aggregate operational performance counters in generation-scoped `Sensitive/inference-stats-g<resetGeneration>.json` (8-bucket latency histogram, timeliness, cache/prefetch/throttle counts; zero wall-clock timestamps, zero browsing text/URLs/domains/filter names; `isExcludedFromBackup` on all platforms, `NSFileProtectionComplete` on iOS/iPadOS, non-printable; best-effort I/O silently ignoring lock error `257`/`ENOSPC`, [section 29.10](29-device-performance.md#2910-field-data-without-telemetry-and-local-tuning-statistics), [ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)) |
| ImportedSiteRevision | filter-settings, per device and never synced | Immutable revision (`Sensitive/imported-sites.v1.json`, `PRIV-03`, R1+, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)) of the site documents the user pasted and bundled-default removal tombstones (`removedBundledSiteIds`): each imported document's exact bytes, `format`, SHA-256 (`SiteId`), name, patterns, each pattern's `RegistrableDomain` and selectors decoded from it; at most 32 documents ([section 6](06-plugin-architecture.md#the-site-document)) |
| DeviceSiteState | filter-settings, per device and never synced | The `SiteId`s the user has seen listed ([section 6](06-plugin-architecture.md#choosing-sites); supersession pairs retired by [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)) |
| ModelArtifact | model-management consumes the release file the user imports (R3 BYOM+) | Starting model, purpose, base lineage (registered basal base for R1 defaults; generalized dense provenance lineage in post-optimization R3 BYOM per [ADR-0090](adr/0090-decouple-from-basal-from-r2-onward.md)), runtime/tokenizer/quantization, calibration file, license manifest, signer and content digests; for a derived artifact, `derived_from`, recipe and derivation record digests; performance record digest ([section 8.7](08-ml-architecture.md#87-model-release-record)) |
| PreparationStamp | model-management, per device and never synced | 5-field stamp (`artifactDigest`, `ArtifactValidation` version, runtime binary digest, tokenizer digest, `n_ubatch`) written atomically in App Group `Sensitive/` so the handler maps read-only GGUF weights from `UnpolarBundledModel.framework`; if R3 selects the Rust engine (`ENG-05b`), `tokenizerDigest` binds `canonical_vocab_sha256` from the mapped `.uvocab` v1 header (`docs/specs/uvocab-v1-format.md`) |
| Device activation | model-management | Device-local generation and validated complete artifact tuple; user authorization and previous tuple |

## Capture and synchronization

Withdrawn permanently across all releases (**R1**, **R2**, **R3**) by
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md) and
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md):
the app captures, stores, exports, and syncs no browsed or marked user content
in any release. The only text read from a post is the bounded input of the
[capture window](#capture-window), held in memory for inference. CloudKit/iCloud
synchronization remains forbidden in every release (`CFG-01`).

## Configuration sync and restorable history

Nothing syncs and there is no configuration history or restore, in any
release (REQ-CONFIG-SYNC,
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)).
Site switches, imported site documents, filters, decision settings and model
choices stay on the device where they were set; CFG-01 enforces it.

## State window

<a id="capture-window"></a>

**[design choice, amended by ADR-0064]** R1 pins a versioned `capture_profile`
in `perf/budgets.yaml` using model-independent Unicode character and UTF-8
byte limits (`storage_char_limit`, `item_text_byte_cap`; historical key names
kept for contract compatibility) instead of a
standalone capture tokenizer (retiring experiment 33.5 and removing the
`docs/09` vs `docs/30` tokenizer conflict). In R1 inference, `DecisionKit`
cuts extracted state text to the profile's character/byte window
(`storage_char_limit: 1200`, `item_text_byte_cap: 2400`; **[user requirement,
2026-12-19 UTC]** the owner confirmed both values unchanged in card `026c`,
citing [M-2026-12-09](measurements/2026-12-09-review-measurements/index.md))
and, only when dense
non-EN/PL Unicode (such as CJK or emoji sequences) exceeds remaining `n_ctx`
room, deterministically caps rendered state tokens to fit the active model's
`n_ctx`. The window bounds what is read for inference only; no release stores
the text ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)). **[user
requirement, 2026-11-20]** Inference uses the window's
text as the format-2 state without cutting EN/PL prose below the state window
for speed (REQ-RUNTIME-PROMPTS, BUDGET-04); each model counts its own tokens only
to check that a prompt fits its context
([section 30.5](30-inference-placement.md#305-filters-at-inference)).
Filter construction enforces an exact token fit check against the device's active tokenizer (`pico-t` / `n_ctx = 1,024` on iOS/iPadOS; `basal-omni-pico` / `n_ctx = 2,048` on macOS) leaving at least
`min_post_token_allowance` (`600` tokens) so no saved filter can crowd out
normal Polish/English posts (DEC-02, FILTER-01).

## Cache identity and lifetime

The inference-cache identity
includes the exact bounded input (the window's text and site), context,
normalization, the filter's question digest (the question and the answer
texts in their order, as rendered), language, and
weights/tokenizer/calibration/runtime/quantization revisions. Its value is the
calibrated probabilities, never a cover decision: hiding answers and
thresholds are applied by policy and are not part of the key, so changing
them needs no inference, while a changed question, answer text, answer count
or answer order is a new key and is asked again
([ADR-0042](adr/0042-site-filters-with-answer-choices.md)). Policy instructions additionally bind
filter/policy/reveal/page generations and are not reused as model results. Changing a model, rollback or context cannot reuse obsolete
classifications. Every decode enters the cache, whether its post is
dimmed or not. Cache is memory-only, bounded by the user's number of
entries and the 2.0 MB of its ledger entry, evicts the least recently used
entry first
([section 29.9.1](29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache)),
and is cleared when its ownership scope ends. No cache dump of raw text or filter text enters CI.

**[design choice, R2]** Prior requests must not leak KV or recurrent state
across items (`EngineSessionIsolation.tla`, `FORM-01`, [FV-03](r2-delivery/tasks/FV-03-uvocab-kani-fuzz-dti-tla-tcb01-and-engine-skill.md));
bit-identical repeated inference (`REQ-DETERMINISTIC-INFERENCE`, `DEC-03`) is
withdrawn ([ADR-0083](adr/0083-withdraw-deterministic-inference.md)).

## Persistence and egress policy

Shared App Group storage requires transaction and crash-recovery evidence from
the app and the native extension. **[design choice, ADR-0064]** Small
immutable revisioned files written atomically via temp-file + POSIX `rename(2)`
(`.completeFileProtection`) replace SQLite WAL in the extension handler so
zero persistent file locks survive between `beginRequest` calls (preventing
iOS `0xdead10cc` crashes on suspend/lock). Because APFS `rename(2)` is atomic
for readers, the extension handler performs lock-free `open`/`read`/`close`
with zero `NSFileCoordinator` XPC calls on the hot read path; containing-app
writes use temp-file + `rename(2)` with `expectedRevision` compare-and-retry
(and if `NSFileCoordinator` is used on a write path, it runs inside
`ProcessInfo.performExpiringActivity`).
Background scheduling is a platform opportunity, not a deadline guarantee.

**[user requirement, 2026-12-21 UTC; amended 2027-01-01 by ADR-0101]**
Across all releases (R1–R3), nothing in this table leaves the device to the
developer or any third party; zero browsing data is stored or exported.

| Data | Device persistence | Leaves the device | Development evidence |
|---|---|---|---|
| Browsing text | No; bounded transient memory/IPC only | No | Synthetic fixtures only |
| Settings/revisions (filtering and site switches) | Yes, per device | No | Synthetic only |
| Filters (each domain's filter, its questions, answers, filter gates and origin) | Yes, on the device that wrote them | No ([ADR-0056](adr/0056-filters-stay-on-their-device.md)) | Synthetic only |
| `DecisionSettings` (timeout, late action, window, lookahead, visible cap, per-minute cap, cache size, `statsResetGeneration`) | Yes, per device (`Sensitive/`) | No | Synthetic only |
| `InferenceRuntimeStats` (`Sensitive/inference-stats-g<N>.json`, aggregate operational counters, zero timestamps/text/domains) | Yes, per device (`Sensitive/`, best-effort coalesced flush) | No | Synthetic only |
| Session reveal LRU (`(siteId, itemId)` opaque keys per tab/origin) | No; bounded ephemeral `browser.storage.session` only (zero text) | No | Synthetic only |
| Imported site documents | Yes | No | Published or synthetic documents only |
| Safari website access, consent record | Safari and the device store, per device | No | Synthetic only |
| Trust keys and replay state ([section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust)) | Bundled keys; replay state in the device store | No | Fixture keys only |
| Model choices, one for Mac and one for iPhone and iPad: release digest, model tuple hash, generation ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rule 6) | Yes | No | Synthetic only |
| Model performance records (device cost only) | Yes, with the model they belong to | No | Synthetic only |
| Measurement records and model cards (numbers and digests, no row text) | Yes, with the release they belong to | No: a record arrives inside its release | Synthetic only |
| Model weights | Local artifact store | No; bundled in R1 or user-imported in R3 BYOM | Approved public/synthetic artifacts only |
| Logs, screenshots, crash dumps, traces | Bounded diagnostic policy | No automatic upload | Private access, redaction and retention policy |

Filters, imported site documents, imported models, measurement records and
the model choices are special-category data by default: protection
`complete`, excluded from backups, and never off the device
(REQ-SENSITIVE-BY-DEFAULT,
[section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)).

Device-local IPC is transmission between processes; it is not off-device egress.
No statement that browsed content is never transmitted should conceal that IPC.
The privacy gate (SEC-01) observes network, filesystem and diagnostics, not
only HTTP code, and finds no transfer of user data and no model download.

## Erasure, retention and undo

Across all releases (R1–R3) there is no collected row or retention policy
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md));
erasure is local reset and removal in Settings.

Local reset (task `041a`) atomically overwrites each `Sensitive/` entity file
(`FilterRevision`, `DecisionSettings` with incremented `statsResetGeneration`,
`UserPreferences`, `ImportedSiteRevision` clearing both `documents` and
`removedBundledSiteIds` per [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md),
`DeviceSiteState`, and unlinks prior `Sensitive/inference-stats-g*.json` files)
with a clean empty default state whose persisted revision counter is
`previousRevision + 1` (removing prior sensitive data via atomic rename while
preserving monotonic revision watermarks across app and extension restarts).
Deleting filters or site configuration in Settings removes the device-local
records.

### Retention policy

Withdrawn across all releases by
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md) and
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md):
the app keeps no collected rows, so nothing is retained or expires.

**Acceptance:** SEC-01 finds no persistence beyond the stores above and the
decision cache, zero developer egress in any release, and no diagnostic
content; PRIV-03 checks the protection class and backup flag of every sensitive
store; local reset leaves every `Sensitive/` entity at its empty default with
a higher revision, and no successful save is returned before the atomic rename.
