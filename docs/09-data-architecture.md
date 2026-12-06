---
type: Architecture View
status: Proposed
---
# 9. Data, privacy and explicit state ownership

**Partly deferred, 2026-12-06.** R1 stores no collected rows: the capture,
retention, removal, export and sync of this section wait for the release
after the talk. R1 persists the agreement, the site switches, the filters
and the probability cache
([ADR-0055](adr/0055-inference-only-until-dss-2027.md)).

**[design choice]** Persistent state is immutable input/output data for pure domain
transitions. Only named effect adapters persist it. There are no global mutable
stores, shared singleton state or implicit preference/model reads in the core.
The [contract catalog](07-module-catalog-contracts.md) owns API semantics.

| Entity | Single authoritative owner | Required identity/provenance |
|---|---|---|
| Ephemeral content observation | content-filtering | Page/session, native content key or scoped fallback, text revision, selected representation and bounded input digest |
| CapturedContent | feedback-collection | Capture ID, bounded `RedactedText` (cut to the [capture window](#capture-window)) or none (metadata-only), redaction configuration version ([section 31.2](31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)), Unicode/UTF-8 capture profile, source identity, truncation/reason, time, representation hash, kind (marked or OK sample, with its pair), storage window and tokenizer digest; the export's text hash is not stored (section 10) |
| FeedbackEvent | feedback-collection | Event/device/account namespace, capture ref, mark/undo operation, causal predecessor IDs |
| RetentionPolicy | feedback-collection | Revisioned `KeepForever` (default) or `DeleteAfter(days: PositiveDays)`; [expiry authority](#retention-policy) |
| FilterObservation | content-filtering | Exact weights/tokenizer/calibration/runtime/profile revisions, item input digest, filter question digest and context revision; answered with probabilities or unavailable ([section 7](07-module-catalog-contracts.md)) |
| UserPreferences | filter-settings | Immutable revision, enable/reveal settings, filtering on/off, the collection choice (`unanswered`, `on` or `off`, [ADR-0051](adr/0051-collection-is-the-users-choice.md)), the user's explicit on/off per `SiteId` (a site without one is on) ([section 6](06-plugin-architecture.md#choosing-sites)) |
| FilterRevision | filter-settings | Immutable revision of the user's filters: for each `RegistrableDomain`, at most one filter, with its `FilterId`, question, 2 to 5 answers (each an `AnswerId` and its text, in order), hiding `AnswerId`s, threshold, active flag and origin (written by the user, added from an example, added from a suggestion with its release digest); a filter whose domain no site of this app version covers is kept unchanged and inactive ([ADR-0033](adr/0033-user-filters-with-gates.md), [ADR-0042](adr/0042-site-filters-with-answer-choices.md), [ADR-0045](adr/0045-one-filter-per-domain.md)) |
| LocalQuestions | filter-settings, macOS only | The second and third questions of a domain's filter on one Mac, each a question with 2 to 5 answers, hiding `AnswerId`s and threshold, in order; kept in that Mac's App Group, never synced, in the configuration history or exported, and kept when a synced change replaces or removes the domain's filter ([ADR-0045](adr/0045-one-filter-per-domain.md)) |
| ImportedSiteRevision | filter-settings | Immutable revision of the site documents the user pasted: each document's exact bytes, its SHA-256 (which is its `SiteId`), and the name, patterns, each pattern's `RegistrableDomain` and selectors decoded from it, with the time of the import; at most 32 ([section 6](06-plugin-architecture.md#the-site-document)) |
| DeviceSiteState | filter-settings, per device and never synced | The supersession pairs (imported document, bundled plugin) `AdoptCatalog` recorded on this device and the `SiteId`s the user has seen listed ([section 6](06-plugin-architecture.md#choosing-sites)) |
| ConfigurationRevision | filter-settings; device-sync stores the history | Immutable combination of one `UserPreferences`, one `FilterRevision` and one `ImportedSiteRevision`, its parent revision IDs, committing device and display time; ID is the SHA-256 of its canonical encoding ([configuration sync](#configuration-sync-and-restorable-history)) |
| ConfigurationConflict | filter-settings | Merge revision ID, element (`FilterId`, `SiteId` or document digest), both values, both devices and the rule that chose; what a merge could not apply, with its full content |
| Sync state and delivery receipts | device-sync | Account partition, cloud change state, exact acknowledged IDs/digests, retry/consent scope |
| DatasetSnapshot | training-export (R2), from the sync boundary device-sync reports | Exact eligible event IDs/digests, causal projection, schema/profile versions, sync boundary and the complete [batch index](32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol) digest |
| Labelled decisions and filter lists | local-training, outside the product repository ([ADR-0036](adr/0036-separate-training-repository.md)) | Cluster constants, the Mac model tuple digest, the filter revision used, each kept cluster's size and its matched filter or suggestion, dropped-cluster count, the yes and no example IDs, which pairs are test pairs and which pairs are kept out with them ([section 8.8](08-ml-architecture.md#88-personal-training-from-clustered-marks), [8.9](08-ml-architecture.md#89-measurement-against-the-original)) |
| ModelArtifact | model-management consumes trainer output | Starting model, purpose, basal lineage (base and any fused adapter), runtime/tokenizer/quantization, calibration file, trained and suggested filters, dataset/license manifest, signer and content digests; for a derived artifact, `derived_from`, recipe and derivation record digests instead of a training dataset; performance record digest and, for a model the pipeline trained, measurement record digest ([section 8.7](08-ml-architecture.md#87-model-release-record)) |
| Device activation | model-management | Device-local generation and validated complete artifact tuple; user authorization and previous tuple |

## Capture and synchronization

The sequence of steps is in
[section 10](10-critical-data-flows.md#capture-synchronize-and-export). The
data rules it relies on:

1. **Durable receipt.** The capture adapter commits content, event and outbox
   in one transaction, and a saved receipt means durable local persistence.
   Inference is optional independent enrichment. Missing text creates an
   explicit metadata-only mark, never invented labels.
2. **Merge.** Event IDs merge idempotently, and reuse of an ID with a
   different digest is rejected. Causal supersession represents undo; wall
   clocks never choose a winner. Concurrent contradictory heads remain
   unresolved and excluded until an explicit resolution.
3. **Sync boundary.** Sync is partitioned by the user's account. iCloud sync
   is on by default from R1
   ([ADR-0043](adr/0043-icloud-sync-ships-in-r1.md)); the first-use agreement discloses it and the
   user can turn it off in Settings
   ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use))
   **[user requirement, 2026-11-28]**. An event and its content must be
   cloud-confirmed before inclusion in a cross-device export. The R2 export
   reads the cloud-confirmed snapshot, covering every synced device; with
   sync turned off, export falls back to device-local and holds only this
   device's committed rows.
4. **Snapshot.** Export exactly the recorded snapshot across all indexed batches,
   without a whole-snapshot size cap. A partial receipt never authorizes training.
   Offline devices may still hold unsynced marks; the UI cannot call the snapshot
   complete for those devices. iCloud unavailable means local pending, with an explicit
   status and foreground retry.

Shared App Group storage requires transaction and crash-recovery evidence from
the app and the native extension. Background scheduling is a platform
opportunity, not a deadline guarantee.

## Configuration sync and restorable history

**[user requirement, 2026-11-29]** From R1 the user's plugin and filter
settings sync between their devices through iCloud, and an earlier
configuration can be restored from iCloud (REQ-CONFIG-SYNC). The steps and
the acceptance scenarios are in
[section 10](10-critical-data-flows.md#configuration-sync-and-restore). The
rules, all **[design choice]** unless marked:

1. **What the configuration holds.** One `ConfigurationRevision` combines the
   three `filter-settings` revisions of the entity table:
   - `UserPreferences`: the all-filtering switch, the collection choice
     (REQ-COLLECTION-CHOICE), and each `SiteId` the user
     switched with its on/off value, for bundled and imported sites alike (a
     site without one is on,
     [section 6](06-plugin-architecture.md#choosing-sites));
   - `ImportedSiteRevision`: each imported document's exact bytes, so its
     name, patterns and selectors decode again on every device;
   - `FilterRevision`: each domain's filter, and for each filter its
     question, its answers with their `AnswerId`s and texts, its
     hiding answers, threshold, active flag and origin.
2. **What it never holds.** Captured browsing content stays outside the
   configuration and its history: marked captures, OK samples, feedback
   events, statistics, filter-preview results, snapshots and exports. Captures
   sync as their own records ([above](#capture-and-synchronization)); erasing
   a row never touches the configuration, and restoring a configuration never
   brings back a row. Also outside it: Safari's website access, the
   `DeviceSiteState` (supersession pairs and the sites seen in the list, which
   depend on this device's catalog), and the consent record, which each
   device grants and records itself
   ([section 6](06-plugin-architecture.md#choosing-sites) item 4, LEGAL-01);
   the model choices, which sync as their own settings
   ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model))
   and are not restored, so a restore never changes which model runs; and
   endpoint secrets.
3. **Revisions.** Every user command commits a new revision on the device
   first, offline included, and applies there at once; sync never blocks an
   edit. A revision names its parent (two for a merge), the device that
   committed it and a display time. The time is shown to the user only; it
   never orders revisions or chooses a merge. The history stores each filter
   definition and each imported document once, under its SHA-256, and a
   revision lists those digests, so an edit adds one revision record and only
   the definitions it changed.
4. **Merge.** A device that holds two heads computes `ConfigurationMerge`
   over them and their nearest common ancestor
   ([section 7](07-module-catalog-contracts.md#important-boundaries)). The
   function is pure and returns the same revision on every device, whichever
   head arrived first; the merge's ID derives from its content and its sorted
   parents, so two devices merging the same heads write the same record, and
   the second write is an idempotent receipt. More than two heads merge in
   pairs, in ascending revision ID order. Per element, a filter by
   `FilterId`, a site switch by `SiteId` and a document by its digest:
   - a field changed on one side takes that side's value, and the same change
     on both sides is that value. A document imported on both sides is one
     document, because its identity is its bytes;
   - a switch (all filtering, collection, a site or a filter's active
     flag) changed to different values ends off, so unpolar reads, collects
     and covers less until the user turns it back on. The collection choice
     counts as changed from `unanswered` once a device answers it. A site
     switch is compared by its effective value,
     a site without a stored choice counting as on, so one device's default
     and another's explicit on are the same value and merge to on. A stored
     choice for an imported `SiteId` whose document the merged revision does
     not hold is dropped;
   - a filter definition (question, answers, hiding answers and threshold,
     merged as one value so no mix of two edits makes an invalid filter)
     changed differently on both sides keeps the value of the head with the
     lower revision ID, and the other value goes into a
     `ConfigurationConflict`;
   - an edit and a removal of the same filter keep the edited filter and
     record the removal as a conflict; a removed document stays removed;
   - a filter keeps the domain it was added to, because no command moves
     one. A merge never removes a filter because no site covers its domain,
     including after one side removed the imported document that covered
     it: coverage depends on each device's catalog, and the merge must give
     the same revision on every device. Such a filter is kept inactive and
     listed under "No site covers this domain"
     ([ADR-0045](adr/0045-one-filter-per-domain.md)).
5. **The limits after a merge.** A merge never yields two filters for one
   domain, more than 1,024 saved filters or more than 32 imported documents:
   the limits FILTER-01, FILTER-02 and SITE-02 enforce on one device hold for
   every merge, so no device runs two filters on one domain, even for one
   page. After the rules of item 4, a domain that would hold two filters
   keeps the one the head with the lower revision ID holds, and the other
   goes into a conflict that keeps its full definition and names the rule;
   the conflict's action replaces the kept filter with it. Example:
   x.com has no filter; offline, the Mac adds one and the iPhone
   another. The merge keeps the one of the head with the lower revision ID,
   and the other waits in a conflict until the user replaces the kept one
   with it or dismisses it. Additions past the other two limits are not
   saved in the revision either; the conflict keeps their full definitions
   or documents until the user adds them after removing others or
   dismisses them.
6. **Conflicts are shown, never silent.** The filter editor and Settings show
   each conflict until the user dismisses it, with one action that applies
   the other value as a new revision. The merged revision is complete and
   active without an answer, so a conflict never stops filtering.
7. **Restorable history.** The user's private CloudKit database keeps the
   100 most recent revisions in causal order; every device prunes older ones,
   and the definitions and documents no kept revision refers to, by the same
   rule, so pruning converges too. Settings lists the kept revisions with
   their time, device and changes. **Restore** previews how the chosen
   revision differs from the current one, including each site it turns on
   (a site without a stored choice counts as on),
   and after the user confirms commits a new revision with the chosen content
   as a child of the current head. It never rewinds or deletes history, so a
   restore can itself be undone by restoring the revision before it. The
   restored content passes the current construction limits again; a filter
   or document this version rejects is listed and not restored. A restored
   filter whose domain no restored site covers is restored inactive and
   listed as in item 4. A restore keeps the current collection choice, so
   it never starts or stops collection. A restored
   site that is on needs Safari's access on each device and shows
   `NeedsSafariAccess` until the user allows it there; a `SiteId` this
   version does not know stays inactive
   ([section 7](07-module-catalog-contracts.md#common-contract-vocabulary)).
8. **Not a device backup.** Configuration files stay excluded from iCloud
   Backup and computer backups
   ([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)
   item 2). The history exists only in the private CloudKit database, with
   question and answer text, document bytes and site identities as encrypted
   values (31.1 item 1), and only while sync is on: with sync off a device
   keeps its current revision, writes nothing to iCloud and offers no
   restore. Turning sync off leaves the iCloud copy for the user's other
   devices; Settings deletes it separately (erasure below).
9. **Account change.** The configuration is partitioned by account like the
   captures: after the user signs in to another iCloud account, the device
   neither uploads its current configuration into the new account nor applies
   that account's configuration until the user chooses one of the two.

## Capture window

**[design choice]** R1 pins a versioned `capture_profile` in `perf/budgets.yaml`:
the pico tokenizer's digest, `storage_token_limit` and `item_text_byte_cap`, with
measurement citations for both limits. These are collection assets, not a loaded
model or an inference runtime. Redact first, then keep the longest whole-character
prefix within both limits, identically for marks and OK samples on every device.
The handler must qualify standalone capture tokenization within its ledger before
R1; missing tokenization yields metadata-only capture, not deferred over-window text.
**[measured, 2026-11-27]** That qualification now looks affordable rather than
doubtful: loading pico's vocabulary at run time costs 68.1 MB and does not fit,
but the same vocabulary prebuilt and used from a read-only mapping costs
**0.28 to 0.33 MB** beside the loaded engine on the three floor devices, in
an app process, with exact id parity
([M-2026-11-27](measurements/2026-11-27-33-5-mapped-vocabulary/index.md)). It
was measured in an app process, not in the handler, so the ledger entry is not
yet qualified and the metadata-only fallback above still stands.
Rows record the profile and tokenizer digest. Model choice never rewrites rows.
**[user requirement, 2026-11-20]** R1 inference and R2 training use the stored
window's text as the format-2 state, never more and never a shorter cut for
speed (REQ-RUNTIME-PROMPTS, BUDGET-04); each model counts its own tokens only to
check that a prompt fits its context
([section 30.5](30-inference-placement.md#305-filters-at-inference)).
**[design choice, 2026-11-20; pending owner confirmation, section 18]** Because
the stored window is the most of an item any model reads, R1 sets
`storage_token_limit` from collection measurements, and every profile's
`n_ctx` must hold the template, a state at that limit, the longest allowed
filter and the prefill (DEC-02). A model that cannot is not activated; the
window is never shortened to fit a model.

## Cache identity and lifetime

Training dedup identity is distinct from inference-cache identity. The latter
includes the exact bounded input (the stored-window text and site), context,
normalization, the filter's question digest (the question and the answer
texts in their order, as rendered), language, and
weights/tokenizer/calibration/runtime/quantization revisions. Its value is the
calibrated probabilities, never a cover decision: hiding answers and
thresholds are applied by policy and are not part of the key, so changing
them needs no inference, while a changed question, answer text, answer count
or answer order is a new key and is asked again
([ADR-0042](adr/0042-site-filters-with-answer-choices.md)). Policy instructions additionally bind
filter/policy/reveal/page generations and are not reused as model results. Changing a model, rollback or context cannot reuse obsolete
classifications. Cache is memory-only, bounded by an approved profile, and
cleared when its ownership scope ends. No cache dump of raw text or filter text enters CI.

## Persistence and egress policy

| Data | Device persistence | User iCloud | External trainer | Development evidence |
|---|---|---|---|---|
| Unmarked browsing text, except OK samples | No; bounded transient memory/IPC only | No | No | Synthetic fixtures only |
| OK sample (one per minus mark, redacted, linked to its mark) | Yes | Yes when enabled/account available | Explicit authorized snapshot only | Synthetic/redacted reproduction only |
| Marked capture (redacted text only, 31.2) + event | Yes | Yes when enabled/account available | Explicit authorized snapshot only | Synthetic/redacted reproduction only |
| Settings/revisions (filtering, collection and site switches) | Yes | Configuration sync and its 100-revision history (R1) | No | Synthetic only |
| Filters (each domain's filter, its question, answers, filter gate and origin) | Yes | Configuration sync and its history, sensitive fields as encrypted values (R1) | Explicit authorized snapshot only, shown in its preview | Synthetic only |
| A Mac's second and third questions of a filter (`LocalQuestions`) | Yes, on that Mac only | No | No | Synthetic only |
| Imported site documents | Yes | Configuration sync and its history, document bytes as encrypted values (R1) | No | Published or synthetic documents only |
| Safari website access, consent record | Safari and the device store, per device | No | No | Synthetic only |
| Endpoint secrets and trust keys | Platform secure storage | No content-record copying | Protocol-scoped authentication only | Never |
| Model choices, one for Mac and one for iPhone and iPad: release digest, model tuple hash, generation ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rule 6) | Yes | User configuration sync | No | Synthetic only |
| Model performance records (device cost only) and trained and suggested filter lists | Yes, in the model history | With the model choice metadata | Premium keeps the releases it delivered until the user asks for removal ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rule 8) | Synthetic only |
| Measurement records (numbers and digests, no row text) | Yes, with the release they belong to | No: a record travels inside its release | Premium keeps them with the releases it delivered and in the reports of its runs until the user asks for removal (8.10 rule 8) | Synthetic only |
| Model weights | Local artifact store | Metadata only in CloudKit; explicit file transfer separate | Trainer owns authorized input/output | Approved public/synthetic artifacts only |
| Logs, screenshots, crash dumps, traces | Bounded diagnostic policy | No automatic upload | No automatic upload | Private access, redaction and retention policy |

Captures, events, snapshots, filters, imported site documents, the
configuration history, trained and suggested filter lists, measurement
records, personal models and the model choice are special-category data by default: protection `complete`, excluded
from backups, and off the device only by sync or a confirmed transfer
([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)).

Device-local IPC is transmission between processes; it is not off-device egress.
No statement that unmarked content is never transmitted should conceal that IPC.
The privacy gate observes network, filesystem and diagnostics, not only HTTP code.
Transport, consent grants, protected staging and provider retention are owned by
the [secure delivery protocol](32-secure-training-model-delivery.md#322-consent-transport-and-storage).

## Erasure, retention and undo

Undo changes the effective preference; it is not erasure. Removing a row on the
Collected data screen ([section 31.7](31-privacy-consent-and-legal-notices.md#317-collected-data-see-remove-and-count))
erases that row; removing everything erases every row the same way. Store
sensitive captured text separately from the append-only metadata log so an
authorized erasure can
remove the payload and retain a minimal non-content tombstone. Propagate deletion
through device/iCloud and known endpoint receipts, purge local caches/snapshots,
and prevent stale replicas restoring erased content. Account and erasure epochs
participate in projection.

**[design choice, R1]** Configuration has the same split. Removing a filter or
an imported site in the editor is an edit: the earlier revisions keep it, so a
restore brings it back until the 100-revision history prunes it. Erasure is
separate: deleting the filters and sites from Settings, or accepting that
offer in "delete all collected data" or withdrawal
([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)
item 5), removes the current configuration and every kept revision,
definition, document and conflict from the device and the private CloudKit
database, and leaves a non-content tombstone with a new configuration erasure
epoch. A device that was offline then discards its unsynced revisions from
before that epoch, says so, and starts from the empty configuration; no
replica or restore can bring the erased content back. The empty configuration
holds the collection choice `unanswered`, so collection stops until the user
answers again (REQ-COLLECTION-CHOICE).

### Retention policy

**[user requirement, 2026-11-18; design choice for execution]** Automatic removal
is off by default (REQ-DATA-VISIBILITY). `feedback-collection` owns the policy,
expiry decisions and erasure. `device-sync` transports the policy and tombstones
within the same account from R1, while sync is on; with sync off they stay on
the device. No other account's policy
applies, and an unresolved concurrent policy change pauses expiry.

1. Store `KeepForever` or `DeleteAfter(days: PositiveDays)`, not a separate flag
   and nullable duration. Fresh installs and upgrades without a policy use
   `KeepForever`. Reject zero, negative, fractional and overflowing durations.
   Unreadable policy state pauses expiry with an error, never a guessed duration.
   Enabling removal or shortening its duration previews how many existing rows
   are due and requires confirmation against the current policy revision.
2. A day is 24 hours in UTC. The native mark's original commit time anchors its
   whole pair, including a pending or later-filled OK sample. The pair is due
   when `now >= marked_at + days * 24 hours`, using checked arithmetic and an
   injected current time. Retries, sync arrival and sample fill never reset age.
   For example, a mark at 2026-11-01 12:00 UTC with 7 days expires at
   2026-11-08 12:00 UTC, with its sample, not a day after the sample arrives.
3. Run indexed, bounded expiry work on app launch or foreground, protected-data
   availability and native collection operations. No always-running process or
   exact background deadline is assumed. Show due rows as pending removal until
   erased; missing execution, locked storage or offline replicas can delay erasure.
   Never include due rows in a new export, even while physical removal is pending.
4. Recheck policy and erasure generations in the deletion transaction. Remove the
   pair's retained payloads and invalidate pending fills and affected staged
   snapshots through the existing tombstone path. Sync propagates these tombstones;
   old replicas and retries cannot restore content. Disabling retention or extending
   its duration stops newly unauthorized expiry, never restores deleted rows.
5. Expiry remains authorized after agreement withdrawal; erasure controls remain
   reachable without authorizing collection. Record expiry separately from manual
   removal in protected, non-content statistics. Local retention does not change
   completed external copies or Premium retention, or untrain a model. Invalidated
   partial transfers follow [32.3](32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol).

No design can recall an exported copy outside its controlled destination or claim
that deleting examples removes their influence from an already trained model.
Disclose those limits; allow model deletion/rollback and require retraining without
erased data where that is the agreed remedy. Backup and offline-device erasure
latency and endpoint deletion receipts remain acceptance gates,
not verified product behavior.

**Acceptance:** VIEW-01 covers default-off retention, cutoff boundaries, policy
changes, suspended catch-up and expiry races. Properties also cover duplicate,
reordered and undo-before-mark delivery, clock skew, account change, crash after
commit, missing inference, lost endpoint
acknowledgement and erasure replay. Privacy tests detect unintended persistence,
logs and egress. No successful receipt is returned before durable commit.
