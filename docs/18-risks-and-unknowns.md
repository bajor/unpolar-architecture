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
| Models not yet loaded in the handler | Probe held 187.1 MB (iPhone Air, iPad Air M3) and at least 2,152 MB (Mac) of dirty memory without an ML runtime; kill reason unconfirmed | Runtime owner: probe v2 and model loads (section 30.9) |
| iOS Neural Engine unavailable to the extension | iOS 27 restricts background Neural Engine access; Apple says Safari extensions run in the background | Runtime owner: measure compute unit used; budget assumes CPU |
| Encoder quality on Polish and English rhetoric | Unmeasured; Polish technique-level ceilings in research are low (about 0.43 micro-F1) | Benchmark steward: evaluation plan, section 8.9 |
| Weak dimensions | Rage bait, spam and promotion lack established definitions and Polish data | Product owner: decide R1 defaults (section 30.7) |
| Training data licenses | No commercially usable Polish labeled rhetoric dataset found; POLAR, BAN-PL, MIPD, SemEval and the Polish Cyberbullying text are excluded; English sets from platforms are conditional ([register](14-licensing-strategy.md#commercial-use-register)) | Product and legal owners: own Polish annotation on register sources; legal approval of conditional sources before commercial training |
| Model and tool terms | pico's training mix lists sources without licenses; Gemma 4 has a separate prohibited-use page | Legal owner: review both before a commercial release |
| Unmeasured low-end devices | Lowest-RAM iPhone, 9th-generation iPad, 8 GB Mac, Intel Mac not measured | Perf owner: add to the device matrix; caps keep a 30% iOS margin meanwhile |
| Derived model quality gap | The iOS model learns only from the Mac model's scores (section 8.10); agreement after trimming, pruning and quantization is unmeasured, and head-only derivation of new criteria on a frozen backbone may agree poorly | ML owner: one full derivation from stock pico with agreement per dimension (section 30.9); a dimension or criterion below its gate stays Mac-only on iOS |
| Derivation cost | Scoring 100,000 items with pico takes about 14 to 42 hours on a MacBook Air M4 **[estimate]** | ML owner: measure step 2 throughput; set the corpus size from the agreement curve |
| Handler terminated between messages | Survived 120 s gaps in the foreground without a model; not tested with a resident model or in the background | Runtime owner: lifetime test with the model loaded |
| Energy cannot be measured unattended | Power Profiler reads 0 while charging; `xctrace` support for it unqualified | Perf owner: qualify in PR [4/8], else proxies in CI plus human release review |
| Safari automation for the scroll session | XCUITest driving Safari and the extension-enable step are unqualified | Perf owner: working PERF-02 run on one device in PR [4/8] |
| Model export and calibration | A PyTorch student does not prove a Core ML export with matching calibration; pico needs a Swift port of basal's prompt contract and a calibration refit | Runtime owner: exact model, tokenizer, quantization, runtime and calibration tuple validated on device; Swift readouts match `basal-serve` |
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
