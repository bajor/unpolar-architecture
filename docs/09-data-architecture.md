---
type: Architecture View
status: Proposed
---
# 9. Data, privacy and explicit state ownership

**[design choice]** Persistent state is immutable input/output data for pure domain
transitions. Only named effect adapters persist it. There are no global mutable
stores, shared singleton state or implicit preference/model reads in the core.
The [contract catalog](07-module-catalog-contracts.md) owns API semantics.

| Entity | Single authoritative owner | Required identity/provenance |
|---|---|---|
| Ephemeral content observation | content-filtering | Page/session, native content key or scoped fallback, text revision, selected representation and bounded input digest |
| CapturedContent | feedback-collection | Capture ID, bounded `RedactedText` (cut to the [capture window](#capture-window)) or none (metadata-only), detector configuration version ([section 31.2](31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)), Unicode/UTF-8 capture profile, source identity, truncation/reason, time, representation hash, kind (marked or OK sample, with its pair), storage window and tokenizer digest; the export's text hash is not stored (section 10) |
| FeedbackEvent | feedback-collection | Event/device/account namespace, capture ref, mark/undo operation, causal predecessor IDs |
| ClassificationObservation | content-filtering | Exact model/base/adapter/category-head/category-list/runtime/tokenizer/wrapper/profile/input/context revisions; answered or unavailable |
| UserPreferences | filter-settings | Immutable revision, enable/reveal settings, filtering on/off and on/off per `SiteId` ([section 6](06-plugin-architecture.md#choosing-sites)) |
| Sync state and delivery receipts | device-sync | Account partition, cloud change state, exact acknowledged IDs/digests, retry/consent scope |
| DatasetSnapshot | device-sync | Exact eligible event IDs/digests, causal projection, schema/profile versions, sync boundary and the complete [batch index](32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol) digest |
| Category list and example manifest | local-training | Cluster constants, naming LLM and prompt digests, each category's name, description and cluster size, dropped-cluster count, and the yes and no example IDs ([section 8.8](08-ml-architecture.md#88-personal-training-from-llm-named-clusters)) |
| ModelArtifact | model-management consumes trainer output | Starting model, purpose, runtime/tokenizer/quantization, category list, dataset/license manifest, signer and content digests; for a derived artifact, `derived_from`, recipe and derivation record digests instead of a training dataset; performance record digest ([section 8.7](08-ml-architecture.md#87-model-release-record)) |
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
3. **Sync boundary.** Sync is partitioned by the user's account. An event and
   its content must be cloud-confirmed before inclusion in a cross-device
   export. With sync off, export is device-local and holds only this device's
   committed rows.
4. **Snapshot.** Export exactly the recorded snapshot across all indexed batches,
   without a whole-snapshot size cap; a partial receipt never authorizes training.
   Offline devices may
   still hold unsynced marks; the UI cannot call the snapshot complete for
   those devices. iCloud unavailable means local pending, with an explicit
   status and foreground retry.

Shared App Group storage requires transaction and crash-recovery evidence from
the app and the native extension. Background scheduling is a platform
opportunity, not a deadline guarantee.

## Capture window

**[design choice]** R1 pins a versioned `capture_profile` in `perf/budgets.yaml`:
the pico tokenizer's digest, `storage_token_limit` and `item_text_byte_cap`, with
measurement citations for both limits. These are collection assets, not a loaded
model or an inference runtime. Redact first, then keep the longest whole-character
prefix within both limits, identically for marks and OK samples on every device.
The handler must qualify standalone capture tokenization within its ledger before
R1; missing tokenization yields metadata-only capture, not deferred over-window text.
Rows record the profile and tokenizer digest. Model choice never rewrites rows.
R2 inference and R3 training may read a smaller prefix, never more than the stored
window; their own budgets are measured separately (BUDGET-04).

## Cache identity and lifetime

Training dedup identity is distinct from inference-cache identity. The latter
includes exact bounded input/context, normalization, tokenizer, wrapper,
category head, post and request token limits, and
base/adapter/category-list/runtime/quantization revisions. Policy instructions
additionally bind policy/reveal/page generations and are not reused as model
results. Changing a model, rollback or context cannot reuse obsolete
classifications. Cache is memory-only, bounded by an approved profile, and
cleared when its ownership scope ends. No cache dump of raw text enters CI.

## Persistence and egress policy

| Data | Device persistence | User iCloud | External trainer | Development evidence |
|---|---|---|---|---|
| Unmarked browsing text, except OK samples | No; bounded transient memory/IPC only | No | No | Synthetic fixtures only |
| OK sample (one per minus mark, redacted, linked to its mark) | Yes | Yes when enabled/account available | Explicit authorized snapshot only | Synthetic/redacted reproduction only |
| Marked capture (redacted text only, 31.2) + event | Yes | Yes when enabled/account available | Explicit authorized snapshot only | Synthetic/redacted reproduction only |
| Settings/revisions | Yes | User configuration sync | No | Synthetic only |
| Endpoint secrets and trust keys | Platform secure storage | No content-record copying | Protocol-scoped authentication only | Never |
| Model choices, one for Mac and one for iPhone and iPad: release digest, model tuple hash, generation ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rule 6) | Yes | User configuration sync | No | Synthetic only |
| Model performance records (device cost only) and category lists | Yes, in the model history | With the model choice metadata | Premium keeps the releases it produced until the user asks for removal ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rule 8) | Synthetic only |
| Model weights | Local artifact store | Metadata only in CloudKit; explicit file transfer separate | Trainer owns authorized input/output | Approved public/synthetic artifacts only |
| Logs, screenshots, crash dumps, traces | Bounded diagnostic policy | No automatic upload | No automatic upload | Private access, redaction and retention policy |

Captures, events, snapshots, category lists, personal adapters and the model
choice are special-category data by default: protection `complete`, excluded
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

**Retention [user requirement, 2026-11-14].** Nothing removes collected rows
automatically: they stay until the user removes them, one row at a time or all
at once. Premium keeps the data a user uploaded until that user asks from the
app for its removal (REQ-DATA-VISIBILITY, REQ-PREMIUM-SAME-TOOLS).

No design can recall an exported copy outside its controlled destination or claim
that deleting examples removes their influence from an already trained model.
Disclose those limits; allow model deletion/rollback and require retraining without
erased data where that is the agreed remedy. Backup and offline-device erasure
latency and endpoint deletion receipts remain acceptance gates,
not verified product behavior.

**Acceptance:** properties cover duplicate/reordered/undo-before-mark delivery,
clock skew, account change, crash after commit, missing inference, lost endpoint
acknowledgement and erasure replay. Privacy tests detect unintended persistence,
logs and egress. No successful receipt is returned before durable commit.
