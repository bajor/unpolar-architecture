---
type: Architecture View
status: Proposed
---
# 10. Critical flows and failure behavior

**[design choice]** Actors execute effects; domain functions only return immutable
state transitions and effect descriptions. All flows use the typed outcomes in
[section 7](07-module-catalog-contracts.md). There is no product implementation yet.
**[design choice]** These are the complete V1 flows: R1 captures locally, infers
and imports prebuilt artifacts directly at step 4 of the model
flow, without training; R3 adds sync/export and training steps 1 to 3
([release scope](25-roadmap.md#254-releases-after-bootstrap)).

```text
Legend: --> device-local flow; ==> authorized external transfer

[user's filters] ----------------------------------+
                                                   v
[site observation] --> [bounded bridge] --> [local inference + pure policy]
                                                   |
                                      [generation-checked dim/reveal]

[minus/undo] --> [atomic local capture + outbox] ==> [private CloudKit]
                                                       |
                                           [confirmed snapshot + consent]
                                                       |
                                                       v
                                              [self-hosted training]
                                                       |
                                    trained Mac artifact + derived iOS artifact
                                                       |
                                    [validate --> stage --> user activation]
```

## Extract, classify and present

1. A site plugin acts only while its site is on
   ([section 6](06-plugin-architecture.md#activation-on-a-page)). It identifies
   the page/content revision and bounded representation.
   Content script relays to background code, then the native extension. Validate
   origin, schema, size, deadline and correlation at each boundary.
2. Classification orchestration computes the full semantic cache identity for
   each active filter. A hit is valid only for the exact input, filter question,
   model tuple, profile and context revisions; it holds probabilities, not a
   cover decision.
3. For a miss, the background script batches visible items into one native
   message; the extension handler runs the platform's prepared profile model
   ([section 30](30-inference-placement.md)). For each item the runtime reads
   the state (the item text cut only to the storage window) once where state
   reuse is exact, and asks every active filter in the user's order, one
   format-2 prompt each; the item
   is covered as soon as one filter gate fires
   ([section 30.5](30-inference-placement.md#305-filters-at-inference)).
   Cancellation or insufficient evidence returns a typed unavailable result.
   Only an item without readable text skips inference; it is not dimmed.
4. Pure policy combines the current filter revision, preferences and valid
   observations: it dims when some active filter's hiding probability is above
   its threshold (8.3) and names that filter. A threshold change re-applies the
   cached probabilities without inference. Missing evidence never implies safe
   content or permission to dim.
5. The presentation adapter checks page, content and policy/model/reveal generations
   immediately before applying. Navigation, recycling, editing, reveal or disable
   invalidates older commands. Content remains accessible and revealable.

**Acceptance:** tests reproduce late inference after navigation/reveal/model change,
after a filter is changed, switched off or removed, and after the site or all
filtering is turned off, and show no stale dimming.
Timeouts, process termination and invalid inputs fail open with an observable
degraded status, not a fabricated classification.

## Capture, synchronize and export

1. The user marks minus or undo. The adapter snapshots bounded content, adds
   one OK sample picked at random from the items scrolled past
   ([section 6](06-plugin-architecture.md#siteplugin-contract)), and sends one
   stable operation ID; undo removes the mark and its OK sample; the redactor
   removes personal data in memory before the commit (section 31.2). Capture
   never waits for inference or model loading.
2. The persistence adapter validates then commits capture, causal event and outbox
   transactionally. Only then return saved-locally. A lost response retries the
   same ID; different bytes under an existing ID are rejected.
3. Device-sync resumes during supported lifecycle opportunities. Cloud receipt
   confirms both content and event. Account change suspends the old partition.
4. Other devices fetch and merge deterministically. Reordering/duplicates/clock
   skew cannot change the projection. Unresolved causal conflicts and undone marks
   are excluded from effective training input.
5. The user exports a snapshot:
   - **Which rows.** Exclude pairs due under the [retention policy](09-data-architecture.md#retention-policy).
     Expiry invalidates any affected confirmed snapshot before another batch is
     sent; rebuild and confirm again rather than silently shrinking the set.
     With iCloud sync on (the default), the snapshot is cloud-confirmed,
     with exact membership and sync boundary. Unsynced offline devices are
     disclosed, and unavailable iCloud keeps that export pending. With sync
     turned off by the user, the export falls back to device-local: a
     snapshot of the rows committed on this device only.
     **[user requirement, 2026-11-14]** Before
     a device-local export the app warns that sync is off and the export
     holds only data collected on this device (accepted risk, section 18).
     The app never switches between the two silently.
   - **OK-sample check [user requirement, 2026-11-14].** An item taken as an
     OK sample may later be marked by the user, so every export, and only the
     export, removes such OK samples before anything else. Every row is
     already cut to the one storage window
     ([capture window](09-data-architecture.md#capture-window)), so equal
     items have equal text. The export computes SHA-256 over each row's site ID and
     stored text, removes every OK sample whose hash equals any marked row's
     hash, including marks synced from other devices, and keeps none of these
     hashes afterwards. Nothing is hashed or removed at capture. Rows whose
     redaction differs, because they were captured under another detector
     version, do not match **[assumption: rare]**. A pair that loses its OK
     sample this way is not used for training (8.8).
   - **Filters.** The snapshot carries the current filter revision, because
     personal training asks the user's own questions (8.8). The preview shows
     every filter it sends, and the user can leave filters out.
   - **Preview.** The export preview shows exactly the rows, filters and
     fields that will be sent; the user can remove rows, and only the confirmed
     preview's snapshot is exported (section 31.7).
   - **Large snapshots.** Apply the OK-sample check globally, then stream the
     complete indexed batch set ([32.3](32-secure-training-model-delivery.md#323-version-1-dataset-and-provider-protocol)).
     Confirmation binds the index digest. Retry identical missing batches, never
     truncate history or train on a partial set. File export uses the same set.
6. Before file/user-endpoint delivery, recheck consent, destination and generation.
   At-least-once transfer deduplicates event IDs and validates compressed and
   decompressed limits. A receipt means durable ingest, not completed training.
   [Section 32](32-secure-training-model-delivery.md) defines the encrypted
   provider protocol, signed release format and recoverable device installation.

Manual export is the V1 baseline; an automatic endpoint queue is not part of
V1. Nothing guarantees immediate delivery while every Apple process is
suspended.

**Acceptance:** crash after acknowledgement loses no committed mark; overlapping
two-device exports do not duplicate supervision; withdrawing consent stops unsent
transfer; cloud/account failure does not upload to a different account or endpoint.

## Train, validate, activate and roll back

1. The framework verifies snapshot lineage, then clusters the marked rows,
   drops small clusters, matches the rest to the user's filters or turns them
   into suggested filters by basal decisions
   ([section 8.8](08-ml-architecture.md#88-personal-training-from-clustered-marks)).
   Too few rows means no release, never a request to annotate.
2. It trains a LoRA adapter for the Mac (primary) model on the yes and no
   decisions with `basal-finetune`, which also writes the merged weights,
   exports them to a Q8_0 GGUF with `basal-export-gguf`, and refits the
   temperatures with `basal-calibrate` against that GGUF on the held-out
   quarter, with no evaluation.
3. Produce a bounded non-executable artifact, its trained and suggested
   filters, compatibility manifest, model card, signatures and all provenance
   digests as one tuple.
   The iPhone and iPad artifact is then derived from the primary
   ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model))
   and records the primary's digest. A release holds the models that pass the
   device checks; if the derivation fails, a self-hosted run writes a release
   with only the Mac model and iPhone and iPad keep theirs (8.10 rules 4 to 6).
4. Import treats the artifact as hostile until signer trust, size/format limits,
   weights/tokenizer/calibration/runtime/quantization, basal contract and
   lineage pass.
   A valid signature from an unknown key is not trusted provenance.
5. Stage inactive. User activation atomically swaps a complete validated tuple
   against the expected device-local generation. Newer inference work uses it;
   older results are stale. Keep the previous valid tuple recoverable.
6. Rollback is an explicit local transition that restores the earlier compatible
   weights, calibration file and profile together. Revalidate current compatibility;
   an earlier validation is not perpetual authorization after a runtime change.

**Acceptance:** interruption at every stage leaves a usable previous tuple or an
explicit unavailable state; a bad base, contract, calibration file or lineage cannot activate; a failed
project derivation publishes nothing and leaves the previous release active;
changing or rolling back the Mac model leaves the iPhone and iPad model unchanged,
and the reverse; rollback invalidates caches. Another device's sync event never
forces local activation.

## Settings, erasure and additional sites

1. Filters change only by the user: adding, editing, reordering, switching or
   removing one commits a new filter revision, and results for a changed
   question are stale. A personal model's trained filters change only when the
   framework trains again; activating the new release invalidates older
   probabilities. A suggested filter becomes active only when the user adds it.
2. Undo changes preference projection. Erasure separately removes captured payloads
   and propagates tombstones through known stores/receipts. Report uncontrolled
   exported-copy and trained-model limitations from section 9.
3. A new bundled site is one PR inside content-filtering and starts off for
   every user. The user adds a site themselves by pasting a site document into
   the app, which validates it and saves it off; nothing is downloaded at run
   time and no plugin repository exists
   ([section 6](06-plugin-architecture.md#importing-a-site)). Removing an
   imported site reveals what it dimmed and leaves its collected rows for the
   Collected data screen to remove.
4. Turning a site off, or all filtering off, commits a new preferences
   revision; each plugin reveals what it dimmed and stops, and older results
   are stale. Turning a site on starts a new page session; no earlier result
   is applied again. How the switch reaches open pages, from the popup and
   from the app: [section 6](06-plugin-architecture.md#activation-on-a-page).

Premium does not participate in these V1 flows. Its future consent, retention and
provider contracts must pass the same external-transfer and artifact gates.
