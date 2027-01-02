---
type: Architecture View
status: Proposed
---
# 10. Critical flows and failure behavior

**[design choice]** Actors execute effects; domain functions only return immutable
state transitions and effect descriptions. All flows use the typed outcomes in
[section 7](07-module-catalog-contracts.md). There is no product implementation yet.
**[user requirement, 2026-12-21 UTC; amended 2027-01-01 by ADR-0101]**
**R1** infers and presents local filtering on Safari (iOS/iPadOS and macOS)
with bundled defaults and user-pasted imported site documents. **R2** is
performance research (reports only, zero product or engine code changes).
**R3** opens with the Rust-vs-`llama.cpp` decision (`R3-DEC-01`), runs Apple
optimizations, and after `O15` adds compliant custom dense model import (BYOM)
and optional Core ML ANE without blocking the June 2027 DSS presentation.
No release has paid features, subscriptions, data collection, telemetry,
iCloud sync, or model training, and no release makes any network request for a
model or user data
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

```text
Legend: --> device-local flow; ..> a file the user moves (import)
        { } where it runs

{device}
[user's filters] ----------------------------------+
                                                   v
[site observation] --> [bounded bridge] --> [local inference + pure policy]
                                                   |
                                      [generation-checked dim/reveal]

[sites, imported documents, filters] --> [device-local configuration]

{device, R3 post-optimization BYOM}
[external dense model] ..> [import: verify, probe]
                                   |
                         [stage --> activate / roll back]
```

## Extract, classify and present

1. A site plugin acts only while its site is on
   ([section 6](06-plugin-architecture.md#activation-on-a-page)). It identifies
   the page/content revision and bounded representation.
   Content script relays to background code, then the native extension. Validate
   origin, schema, size, deadline and correlation at each boundary.
2. Classification orchestration computes the full semantic cache identity for
   the active filter of the page's domain. A hit is valid only for the exact input, filter question,
   model tuple, profile and context revisions; it holds probabilities, not a
   cover decision.
3. For a miss, the background script sends eligible items in the order of
   [section 29.9.1](29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache): visible items first, in bounded native batches,
   then the posts below the viewport one at a time; the runtime executes the
   platform's prepared profile model behind `InferencePort` (in-process inside
   `SafariWebExtensionHandler` on iOS/iPadOS; inside the persistent macOS XPC
   service `app.unpolar.macos.inference-xpc` hosting `BasalRuntime` + Metal on
   macOS so `.appex` recycling avoids Metal/KV cold starts,
   [ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md),
   [section 30](30-inference-placement.md)). For each item the runtime reads
   the state (the item text cut to the model-independent storage window) once
   using sequence-copy state reuse (`llama_memory_seq_cp`, within `MODEL-05`'s
   `0.01` tolerance, [ADR-0064](adr/0064-architecture-review-hardening.md)),
   and asks the active filter of the page's canonical domain sequentially (one
   format-2 prompt per question, up to three on iOS/iPadOS and nine on macOS,
   stopping early on the first match via `DecisionEngine`'s prefix session,
   [ADR-0066](adr/0066-three-ios-nine-macos-questions.md)); the item is covered
   when its filter gate fires
   ([section 30.5](30-inference-placement.md#305-filters-at-inference)).
   Cancellation or insufficient evidence returns a typed unavailable result.
   Only an item without readable text skips inference; it is not dimmed.
4. Pure policy combines the current filter revision, preferences and valid
   observations: it dims when, for any question the device asks of the domain's active filter
   (up to three on iPhone and iPad, up to nine on the Mac, [ADR-0066](adr/0066-three-ios-nine-macos-questions.md)), the hiding probability is
   above that question's threshold (8.3), and names the filter and the question. A threshold or hiding-answer
   change re-applies the cached probabilities without inference. Missing evidence never implies safe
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

Withdrawn across all releases by
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md) and
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md):
no release captures, syncs, exports, or uploads what the user browses or marks.
CloudKit/iCloud synchronization stays forbidden in every release (`CFG-01`).

## Import, validate, activate and roll back (R3 post-optimization BYOM)

<a id="train-validate-activate-and-roll-back"></a>
Model training and fine-tuning are permanently withdrawn across all releases
([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
In R3 (post-optimization BYOM, after `O15` and `BYOM-01`):

1. **(The device.)** The user imports a dense model file through the file
   picker, AirDrop or the iCloud Drive file picker (card `077`, `BYOM-04`);
   the app downloads nothing. Import treats the artifact as hostile until
   size/format limits, weights/tokenizer/calibration/runtime/quantization,
   declarative decision contract, dense-only check (`ADR-0082`), and on-device
   qualification probe pass
   ([section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust),
   [section 36](36-custom-model-verification-and-import.md)).
2. Stage inactive. User activation atomically swaps a complete validated tuple
   against the expected device-local generation. Newer inference work uses it;
   older results are stale. Keep the previous valid tuple recoverable.
3. Rollback is an explicit local transition that restores the earlier compatible
   weights, calibration file and profile together. Revalidate current compatibility;
   an earlier validation is not perpetual authorization after a runtime change.

**Acceptance:** interruption at every stage leaves a usable previous tuple or an
explicit unavailable state; a bad base, MoE model, contract, or calibration
file cannot activate; the app makes no network request for a model; changing or
rolling back the Mac model leaves the iPhone and iPad model unchanged, and the
reverse; rollback invalidates caches. Activations are local to the device.

## Settings, erasure and additional sites

1. Filters change only by the user: adding, editing, reordering, switching or
   removing one commits a new filter revision, and results for a changed
   question are stale. Activating another model invalidates older
   probabilities.
2. Erasure is local reset or removal in Settings
   ([section 9](09-data-architecture.md#erasure-retention-and-undo)); no
   collected row exists in any release.
3. In R1 a bundled site is authored in `github.com/bajor/unpolar-sites`,
   published as an immutable release, and pinned in `github.com/bajor/unpolar`
   (`ADR-0038`, [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md)),
   starting on for every user who has not turned that site off or removed it,
   reading nothing until Safari allows it
   ([section 6](06-plugin-architecture.md#choosing-sites)). Also from R1
   ([ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)),
   the user adds any site themselves by pasting a declarative JSON site
   document into the app, which validates it and saves it on; nothing is
   downloaded at run time
   ([section 6](06-plugin-architecture.md#importing-a-site)). Removing any site
   reveals what it dimmed without deleting its domain filter.
4. Turning a site off, or all filtering off, commits a new preferences
   revision; each plugin reveals what it dimmed and stops, and older results
   are stale. Turning a site on starts a new page session; no earlier result
   is applied again. How the switch reaches open pages, from the popup and
   from the app: [section 6](06-plugin-architecture.md#activation-on-a-page).

## Configuration sync and restore

Withdrawn: nothing syncs in any release, and every setting stays on its
device (REQ-CONFIG-SYNC,
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)).
