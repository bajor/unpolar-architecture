---
type: Architecture View
status: Proposed
---
# 7. Contract-first component specification

**[design choice]** These are normative language-neutral contracts for subsequent
schema and binding PRs, not implemented APIs. Each feature owns its contracts
under `features/<id>/`; messages that cross languages live in `shared/contracts`.
Each message has a versioned schema and golden JSON fixtures. Swift and
TypeScript types are written by hand and must decode and re-encode every fixture
(CON-01 in [section 20](20-enforcement.md)). Code generation is added only if the
fixture approach fails in practice; it is one more tool to pin and qualify.
Invariants are enforced at construction in every language.

The [secure delivery protocol](31-secure-training-model-delivery.md) owns export
wire schemas, provider authentication, signed release trust and installation.

The design uses domain-specific types, validated construction and separation of
pure decisions from effect interpretation, consistent with suitable ideas in
[Alexander Granin's functional design materials](https://github.com/graninas/Functional-Design-and-Architecture).
This is a scoped design choice, not adoption of a free-monad framework or a claim
that advanced type machinery is required in Swift, TypeScript or Python.

## Common contract vocabulary

- IDs are distinct opaque types, never interchangeable strings. Revisions and
  cryptographic digests identify immutable inputs. Timestamps are UTC observations,
  not conflict-resolution authority.
- `Probability` is a finite value in [0,1]; `Intensity` is one of 0,1,2,3.
  Bounded text has a declared Unicode rule, UTF-8 byte cap and profile revision.
  Full formatted inference requests also have a tokenizer-specific token limit.
- `Outcome<T,E> = Success(T) | Rejected(E) | Canceled(reason)`. Absence of evidence
  is `Unavailable(reason)`, never a zero score or successful empty result.
- Each effectful request carries `requestId`, `deadline`, cancellation identity,
  account/destination scope where applicable, and the expected state generation.
  The clock and generated IDs enter the pure core as explicit values.
- Errors are typed: invalid input, unsupported capability/version, stale generation,
  unauthorized, transient unavailable, resource limit, conflict and integrity error.
  A transient error supplies retry eligibility and bounded backoff metadata;
  authorization/integrity failures never retry as success or silently fall back.
- `SiteId` names one bundled site plugin. It is constructed only from an entry
  of the generated site catalog ([section 6](06-plugin-architecture.md#site-plugins)).
  A site ID in stored or synced preferences that this app version does not
  know, for example one written by a newer version on another device, is kept
  unchanged and is inactive here.

## Important boundaries

| Contract and owner | Typed input and output | Preconditions and postconditions |
|---|---|---|
| `SitePlugin`, content-filtering | `PageSession + CapabilitySet -> ContentObservation[]`; generation-bound `PresentationCommand -> Applied | Stale | Unsupported` | Runs only while its site's state is `on` ([section 6](06-plugin-architecture.md#activation-on-a-page)); match approved origin; bounded extraction; preserve content/accessibility; no persistence, inference or settings logic in site code |
| `InferencePort`, content-filtering | `InferenceRequest(inputDigest, profile, artifactSet, contextRevision, tokenBudget) -> ClassificationObservation` | Validate model/profile compatibility; scores identify exact inputs; no user text in diagnostics; resource failure leaves content revealable |
| `EvaluatePresentation`, content-filtering | Immutable observation + preferences + optional category membership + page/generation/reveal state -> instruction | Pure; missing/untrusted evidence cannot dim; reveal/disable and current generation take precedence |
| `Capture`, feedback-collection | `CaptureRequest(eventId, RedactedText or metadata-only, source identity, criteriaRevision?, observationStatus) -> DurableReceipt | CaptureError` | Only the redactor constructs `RedactedText` (31.2); inference-independent; receipt only after atomic content/event/outbox commit; replay of same ID and digest returns same receipt |
| `FeedbackTransition`, feedback-collection | Immutable causal event set + `MarkUnwanted | Revoke(observedHeads) -> projection + declared effects` | Minus is preference only; undo is not positive feedback; unresolved conflicts/revoked marks excluded from training |
| `CollectionStatistics`, feedback-collection | Event log + capture statuses + export receipts -> counts by status and rows collected per week | Pure and on device only; the same log gives the same result ([section 31.7](31-privacy-consent-and-legal-notices.md#317-collected-data-see-remove-and-count)) |
| `PreferencesTransition`, filter-settings | Confirmed criteria/policy command, `SetFiltering(on | off)` or `SetSiteFiltering(SiteId, on | off)` + current revision + site catalog -> new immutable revision or conflict | Never mutate detector meanings; personal predictions require matching confirmed criteria; a catalog site without a stored choice is off; unknown site IDs are preserved; conflicts are explicit |
| `SiteStatus`, filter-settings | Preferences revision + site catalog + agreement accepted + per-site Safari access (`granted`, `notGranted` or `unknown`) + current page's plugin health -> one `SiteStatus` per catalog site | Pure; `Paused(agreementMissing | filteringOff)`, `Off`, `NeedsSafariAccess`, `Degraded(reason)` or `On`, decided in that order ([section 6](06-plugin-architecture.md#choosing-sites)); `unknown` access never yields `NeedsSafariAccess` by itself |
| `SyncPort`, device-sync | Account-scoped pending records + persisted change state -> receipts/change batch | Idempotent IDs; acknowledge content and its event consistently; account switch pauses old queue; no permanent background-process promise |
| `ExportPreview`, device-sync | `DatasetSnapshot` + destination -> rendered rows and fields + snapshot digest | Renders exactly the snapshot bytes; removing a row erases it and yields a new snapshot; only a confirmed preview's digest can be exported (31.7) |
| `TrainingExportSink`, device-sync | Consented immutable `DatasetSnapshot` -> durable ingest receipt or error | Snapshot pins exact event set and projection; cloud-first export uses cloud-confirmed records; recheck destination consent |
| `ModelArtifactSource`, model-management | User-selected source + bounded fetch budget -> untrusted candidate bytes/metadata | Download is not activation; enforce archive/tensor limits, non-executable formats and explicit trust enrollment |
| `ArtifactValidation`, model-management | Candidate + signer trust + runtime/device profile -> `ValidatedArtifact | ValidationError` | Validate base, tokenizer, prompt/schema, quantization/runtime, criteria, fitted calibration, derived lineage (`derived_from`) when the model is a student, all hashes and signing authority; reject a release without a passing `local-training check` report bound to its digest |
| `ActivationTransition`, model-management | Current active generation + validated tuple + user command -> staged/active generation or error | Atomic activation; preserve previous validated tuple; rollback includes weights, calibration and profile; the Mac model and the iPhone and iPad model are chosen, activated and rolled back separately; on Mac a screen and fallback encoder is used only if its agreement report names the active Mac model, otherwise the Mac model runs unscreened ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rules 5 and 6); no sync-forced activation |
| `TrainingRun`, local-training | Snapshot + confirmed criteria/taxonomy + recipe + split policy -> calibrated primary (`macos-decision`) artifact/report or skipped/failed | Reliable system labels only; separate train/calibration/final holdout; only primary artifacts are trained; failure leaves active device model unchanged |
| `PromotionDecision`, local-training | Candidate performance record + current model's record on the same evaluation + steward metric and tolerance -> per platform `offer`, `keep` or `notCompared` | Pure; a candidate that fails a hard check is never offered; Mac and iPhone and iPad are decided separately ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rule 8) |
| `DerivationRun`, local-training | Primary artifact + unlabeled corpus manifest + derivation recipe + optional frozen backbone -> derived (`ios-encoder`) artifact + agreement report, or failed | The input type has no label field; scores come from the shipped primary tuple; output records `derived_from`; failed gates publish nothing ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model)) |

`ClassificationObservation` is a sum: `Scored(RhetoricScores, provenance)` or
`Abstained(reason, provenance)` or `Unavailable(reason)`. Personal preference is
separately `Predicted(limitOrRetain, criteriaRevision, criterionIds, provenance)`
or `Unavailable(reason)`. It is not a rhetoric score and cannot overwrite one.
A score with invalid calibration cannot be constructed as actionable evidence.

`CategoryMembership` identifies content/input digest, category-definition revision,
producer and confidence/abstention. User-created topic groups are organizational
until a verified membership producer exists. Merge/split creates new definitions
and invalidates membership; policy cannot infer topic membership from rhetoric.

`PresentationCommand` binds page session, content identity/revision, DOM binding,
policy revision, model generation and request generation. The adapter compares
all relevant generations before applying. A newer reveal/disable makes an older
dim command stale even if the content text is unchanged.

## State machines and side-effect authority

```text
Legend: --> pure transition; effect execution happens only in the shell

Model: absent --> fetched --> validated --> staged --> active(generation)
                     |           |                       |
                  rejected    discarded          rollback validated tuple

Capture: pending --> committed --> cloud-confirmed --> exported --> delivered
            |           |                 |
         rejected    local pending      consent withdrawn: stop delivery

Site on a page: inert --> active(preferences revision) --> inert: reveal all
```

| Boundary | State owner / cancellation | Retry and idempotency | Security and privacy |
|---|---|---|---|
| Extraction/inference/presentation | Page session owner; cancel on stale generation, deadline, navigation or disable | Bounded read retries; dedup by full semantic key; late result cannot apply | Validate hostile page messages; no raw text in logs; no network capability in pure core |
| Capture/local storage | Transaction owner in App Group adapter; cancellation before commit rejects, after commit reports committed receipt | Same event ID + same digest returns committed receipt; same ID + different digest is integrity error | Bounded capture; safe concurrent app/extension transactions; no inference prerequisite |
| Sync/export/delivery | Device-sync owner per account; withdrawal stops unsent transfer; acknowledged transfer remains disclosed | At least once; dedup by namespace + event ID; response loss retries identical payload; bounded backoff | Never upload old account data to new account; secrets outside content records; consent revalidated at execution |
| Fetch/validation/activation | Device-local model owner; canceled download/stage cannot activate | Reuse verified immutable blobs; activation compare-and-swap on expected generation | Registered trusted signer or explicit user self-hosted trust; archive traversal/expansion/tensor limits; reject executable payloads |
| Training | Run owner on user hardware; cancellation records incomplete output and prevents publication | Stable run inputs/seed; never silently resume with changed data; deterministic metadata where feasible | Least-privilege local files; no required premium endpoint; independent evaluation and license checks |

Cancellation cannot erase an already committed effect. A response states whether
an operation committed before cancellation. Effect execution rechecks authority,
account and generation; declaring an effect in a pure transition is not permission
to execute it indefinitely after consent changes.

## Compatibility and substitution

1. Version schema, semantic contract, normalization and model-input revisions. SemVer labels describe a change; they do not establish compatibility.
2. Check old producer/new consumer and new producer/old consumer fixtures, strict
   decoding, unknown fields/enum values, defaults, numeric limits and migrations.
3. Keep golden fixtures from every supported released app version. Persisted
   data and CloudKit records are read by older versions still installed on a
   user's other devices.
4. Reject a breaking change labeled minor. New enum cases and stricter validation
   may be breaking even when an added field looks optional.
5. Expand, migrate, observe and then contract in a later release. One monorepo
   PR is atomic in source, not in deployment: devices update at different times.
6. Replace an implementation only after the same conformance/state-machine/property
   suite passes, including cancellation, retry, privacy and resource failures.

**Acceptance:** Swift and TypeScript round-trip every golden fixture; malformed values fail at construction; cancellation/commit races are
observable; mixed-version consumers pass or reject explicitly; seeded stale-cache,
recycled-DOM, lost-receipt and mismatched-calibration defects fail mandatory gates.
See [sections 20](20-enforcement.md) and
[27](27-functional-core-verification.md) for execution and evidence contracts.
