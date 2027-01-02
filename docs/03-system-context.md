---
type: Architecture View
status: Proposed
---
# 3. System context and trust boundaries

**[design choice; amended 2027-01-01 by ADR-0101]** V1 provides user-controlled,
reversible filtering on supported Apple devices (`iOS/iPadOS` and `macOS`
Safari). Inference stays strictly local. **R1** is inference only with bundled
defaults plus user-pasted imported site documents
([ADR-0055](adr/0055-inference-only.md),
[ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md));
**R2** is performance research (reports only, zero product or engine changes);
**R3** opens with the owner's Rust-vs-`llama.cpp` decision (`R3-DEC-01`),
executes R2-ranked Apple optimizations, and after `O15` adds BYOM custom dense
model import (`BYOM-01`..`BYOM-07`) and optional Core ML ANE (`ANE-01`)
without blocking the June 2027 DSS presentation
([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
No release has paid features, subscriptions, data collection, telemetry,
iCloud sync, model training, or non-Apple product platforms
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

```text
Legend: --> device-local IPC or a file the user moves; [ ] process.
        Zero user-data egress in any release (R1-R3).
IPC means interprocess communication.

Apple device
  [Safari content script]
      --> [background/service worker]
              --> [native Safari app extension: bounded request]
                          |
                  shared App Group storage
                          |
                   [containing Apple app]
                          ^
                          | user imports a file (file picker, AirDrop)
                          |
        compliant external dense model (R3 post-optimization BYOM)
                          |
          BYOM verify/probe --> explicit activation on each device
```

**[verified]** The containing app, the extension's JavaScript and the native
app extension run in separate sandboxes, and a content script reaches native
code only through the background script
([section 6](06-plugin-architecture.md#official-platform-constraints)). This
does not guarantee that the containing iOS app can serve inference while
Safari is running.

**[assumption / R1 release blocker]** The chosen native inference runtime, model
format, request lifecycle, load time and memory budget must work in the actual
supported process on physical iPhone and iPad hardware. No always-running
companion, unbounded background execution or automatic iOS app-to-page push is
assumed. Inference runs in the native extension process with the platform's
prepared profile model; the containing app prepares that model and is never on
the live path ([section 30](30-inference-placement.md)). The process ceiling
and lifetime are measured first, in Phase 0
([section 25.3](25-roadmap.md#253-phase-0-feasibility-measurement)), against
the budgets in [section 29](29-device-performance.md).
Every release (R1–R3) uses strictly local inference and configuration
boundaries with zero developer egress, zero model downloads, zero data
collection, and zero CloudKit/iCloud sync
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

| Boundary | Allowed data | Authority and restrictions |
|---|---|---|
| Page to extension | Bounded selected text and minimal identity/context, only from sites that are on and that Safari allows ([section 6](06-plugin-architecture.md#choosing-sites)) | Treat page content as hostile data; validate origin, size and schema |
| JavaScript to native extension | Typed bounded request with correlation/generation IDs | Validate again; reject stale or malformed inputs; no arbitrary commands |
| Extension to App Group | R1–R3: `ConsentRecord`, `UserPreferences`, `FilterRevision`, `DecisionSettings` (carrying monotonic `statsResetGeneration`), `ImportedSiteRevision` (imported site documents plus bundled-default removal tombstones, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)), `DeviceSiteState`, `PreparationStamp`, `InferenceRuntimeStats` (`Sensitive/inference-stats-g<N>.json`, aggregate operational counters with zero browsing text/domains/timestamps, [ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)), and `RuntimeState/` crash markers; R3 post-optimization BYOM adds imported dense models and model choices; zero browsed or marked content stored in any release | Process-safe lock-free reads in `.appex`, atomic POSIX `rename(2)` writes; one logical write authority |
| User-imported file to device (R3 BYOM) | Non-executable bounded dense model artifact conforming to section 36 | Signature or provenance badge, digest, static + on-device probe checks, decision contract and resource caps; zero network downloads |
| Development to CI/Entire | Synthetic fixtures, source and permitted evidence | No real user content, credentials or automatic public transcripts |

Transient unmarked text may cross device-local IPC for inference. It must not be
logged or sent off-device, and in every release (R1–R3) it is never persisted
beyond the memory-only decision cache. An in-memory bounded cache is transient;
a crash dump or captured log can still disclose content and needs privacy
controls. No release makes any network request for a model.

**Acceptance:** network-observation tests show zero browsing-data egress, zero
model downloads, and zero CloudKit traffic across all releases (`SEC-01`);
app/extension termination is tested; each supported Apple platform has a
demonstrated bridge lifecycle.
