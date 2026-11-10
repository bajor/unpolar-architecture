---
type: Architecture View
status: Proposed
---
# 18. Risks, unresolved decisions and release blockers

**[design choice]** An unknown threshold or an unavailable check blocks the
release that depends on it. It never becomes green by omission. Ordered by the
damage if wrong.

| Risk or open decision | Current evidence | Owner and closing evidence |
|---|---|---|
| Inference does not fit in the iOS Safari extension process | Unverified; forum reports of an 80 MB extension limit (iOS 15.1); no official current figure | Runtime owner: Phase 0 measurements on the floor iPhone and iPad ([section 25.3](25-roadmap.md#253-phase-0-feasibility-measurement)) |
| Device floor is irreversible after first release | App Store rejects stricter `UIRequiredDeviceCapabilities` in updates (ITMS-90109) | Product owner: ADR-0021 accepted with measured floor before the first external build |
| Energy cannot be measured unattended | Power Profiler reads 0 while charging; `xctrace` support for it unqualified | Perf owner: qualify in PR [4/8], else proxies in CI plus human release review |
| Safari automation for the scroll session | XCUITest driving Safari and the extension-enable step are unqualified | Perf owner: working PERF-02 run on one device in PR [4/8] |
| Native model portability | Upstream Python, MLX or GGUF releases do not prove a Swift or Core ML port with matching calibration | Runtime owner: exact base, adapter, tokenizer, quantization, runtime and calibration tuple validated on device |
| Model quality on the supplied dimensions | No independent benchmark or per-slice threshold | Benchmark steward: rubrics, frozen holdout, slices and thresholds ([section 8](08-ml-architecture.md)) |
| Personal training data sufficiency (R3) | Minus-only capture may lack retain examples | Trainer skips insufficient runs; no fabricated labels or manual annotation |
| Swift property and mutation tooling | SwiftCheck inactive since 2022; `swift-property-based` and `muter` active but unqualified | Test-infrastructure owner: qualification in PRs [3/8] and [8/8]; PROP-01 for Swift blocks until then |
| Harness hook support outside Claude Code | Codex, Pi and OpenCode hook capabilities unconfirmed | Tooling owner: PR [7/8]; Buildkite stays authoritative |
| Registry drift from real imports | DEP-01 depends on per-language import extraction | Tooling owner: seeded undeclared import fails in PR [2/8] |
| Buildkite Entire integration in preview | One aggregate check per pipeline; check name not yet observed | CI owner: `entire trail merge --dry-run` blocked by a failing build before first product merge |
| Site DOM drift and accessibility | No site adapters yet; markup changes without notice | Feature owner: fixtures per site, failure-open extraction, smoke journeys |
| CloudKit scheduling and account change (R2) | Not exercised | Sync owner: account change, offline, quota, crash and replay tests |
| Erasure and exported copies (R2) | Undo is not deletion; exported or trained effects cannot be recalled | Privacy owner: retention and tombstone policy, disclosed limits |
| Artifact signer trust (R2 import) | Hash or signature alone is not trust | Security owner: trust enrollment and archive limits |

**Acceptance:** each row closes only with the named evidence. A document-only
mitigation, missing hardware or an inconclusive measurement leaves it open.
