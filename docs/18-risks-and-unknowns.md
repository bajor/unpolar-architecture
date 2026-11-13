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
| Mac memory limit enforcement | The kernel reports a 1,000 MiB limit for the Mac handler but did not kill at 2,152 MB without memory pressure ([M-2026-11-11](measurements/2026-11-11-extension-model-load/index.md)); the 730 MB cap assumes it can be enforced | Runtime owner: Mac P1 under memory pressure (section 30.9) |
| Neural Engine energy and background use | CPU is the measured iOS default; the Neural Engine worked with the page visible, but energy and hidden or background states are unmeasured; iOS 27 restricts background use | Perf owner: battery sustained run, CPU against Neural Engine (section 30.9) |
| Incomplete device evidence | iPhone P1 and Mac P1 not run; P0 checked only the first output of each Core ML series; inputs were synthetic token IDs; tokenizer not measured | Perf owner: section 30.9 items 1, 2 and 4 under the 29.8 protocol |
| Single non-repeated results | The only completed iPad pico run did not repeat; iPad pico terminations below the limit have no recorded cause | Closed for design: pico is not used on iOS; any future iOS LLM attempt needs 3 consecutive completions (29.8) |
| Encoder quality on Polish and English rhetoric | Unmeasured; Polish technique-level ceilings in research are low (about 0.43 micro-F1) | Benchmark steward: evaluation plan, section 8.9 |
| Weak dimensions | Rage bait, spam and promotion lack established definitions and Polish data | Product owner: decide R1 defaults (section 30.7) |
| Training data licenses | Only inputs legal without anybody's approval are used. No commercially usable Polish labeled dataset or Polish web corpus exists under that rule; FineWeb-2, POLAR, BAN-PL, MIPD, SemEval, the Polish Cyberbullying text, Measuring Hate Speech and Social Bias Frames are excluded ([register](14-licensing-strategy.md#commercial-use-register)) | Closed by the rule; consequence below |
| Polish quality without real Polish text | Polish training labels, distillation and evaluation use synthetic and annotator-written text only; how that transfers to real Polish pages is unmeasured | ML owner: report real-page quality as unmeasured; users' own feedback improves their personal model locally (8.8) |
| Personal data in training text | Civil Comments can mention real people; legitimate interest is assessed by the project itself and texts are scrubbed before any run ([review](research/2026-11-11-commercial-use-legal-review.md#7-decisions-applied-on-2026-11-11)) | ML owner: scrub record in every corpus manifest (LIC-01) |
| What redaction leaves | By the owner's decision only `NSDataDetector` runs: names, handles and ID numbers inside post text stay in stored captures, and Polish phone and address detection is unmeasured. The 1 ms budget is an estimate until measured ([section 31.2](31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)) | Accepted by the product owner on 2026-11-12; mitigated by never extracting author fields and by handling captures as sensitive data (31.1). Privacy owner: PRIV-01 recall per class and PERF-07 measurement in R1 |
| Legal texts without lawyer review | The owner decided on 2026-11-11 not to use a lawyer; the Terms of Use and Privacy Policy are written by the project ([section 31.6](31-privacy-consent-and-legal-notices.md#316-documents-and-store-declarations)) | Product owner: accepted. Each text states only behavior that LEGAL-01 and SEC-01 verify; any behavior change updates the text in the same change (protected path) |
| Admitted devices below the tested floor | Store settings admit iPhone 15 Pro and 16 models, M1 and M2 iPads and M1 to M3 Macs, including 8 GB Macs; none is measured and the lab has none | Accepted by the product owner on 2026-11-12: they install and run untested. Perf owner: caps with a 30% margin, runtime governor, encoder fallback on Mac (29.5); add a required lab row when hardware is available. Release owner: TestFlight install on the floor iPad with the gaming-tier key before the first submission |
| Derived model quality gap | The iOS model learns only from the Mac model's scores (section 8.10); agreement after trimming, pruning and quantization is unmeasured, and head-only derivation of new criteria on a frozen backbone may agree poorly | ML owner: one full derivation from stock pico with agreement per dimension (section 30.9); a dimension or criterion below its gate stays Mac-only on iOS |
| Derivation cost | Scoring 100,000 items with pico takes about 25 to 46 hours on a MacBook Air M4, from measured prefill throughput (about 840 tokens/s) and estimated prompt lengths **[estimate]** | ML owner: measure step 2 throughput; set the corpus size from the agreement curve |
| Handler terminated between messages | On iPad the handler kept the encoder loaded across idle gaps up to 300 s with the page visible; iPhone, Mac, hidden and background states untested | Runtime owner: lifetime tests in section 30.9; recovery in section 30.6 makes correctness independent of lifetime |
| Energy cannot be measured unattended | Power Profiler reads 0 while charging; `xctrace` support for it unqualified | Perf owner: qualify in PR [4/8], else proxies in CI plus human release review |
| Safari automation for the scroll session | XCUITest driving Safari and the extension-enable step are unqualified | Perf owner: working PERF-02 run on one device in PR [4/8] |
| Model export and calibration | A PyTorch student does not prove a Core ML export with matching calibration; pico needs a Swift port of basal's prompt contract and a calibration refit | Runtime owner: exact model, tokenizer, quantization, runtime and calibration tuple validated on device; Swift readouts match `basal-serve` |
| Model quality on the supplied dimensions | No independent benchmark or per-slice threshold | Benchmark steward: rubrics, frozen holdout, slices and thresholds ([section 8](08-ml-architecture.md)) |
| Personal training data sufficiency (R3) | Minus-only capture may lack retain examples | Trainer skips insufficient runs; no fabricated labels or manual annotation |
| Swift property and mutation tooling | SwiftCheck inactive since 2022; `swift-property-based` and `muter` active but unqualified | Test-infrastructure owner: qualification in PRs [3/8] and [8/8]; PROP-01 for Swift blocks until then |
| Harness hook support outside Claude Code | Codex, Pi and OpenCode hook capabilities unconfirmed | Tooling owner: PR [7/8]; Buildkite stays authoritative |
| Registry drift from real imports | DEP-01 depends on per-language import extraction | Tooling owner: seeded undeclared import fails in PR [2/8] |
| Buildkite Entire integration in preview | One aggregate check per pipeline; check name not yet observed | CI owner: `entire trail merge --dry-run` blocked by a failing build before first product merge |
| Site DOM drift and accessibility | No site plugins yet; markup changes without notice | Feature owner: fixtures per site, failure-open extraction, smoke journeys |
| Safari behavior around per-site access | Whether the iOS popup, `permissions.contains`, optional host permissions and persistent registered content scripts work as section 6 assumes is unverified; without optional host permissions Safari may ask for access on sites the user turned off | Web-extension owner: recorded simulator and device check in PR [5/8] ([section 6](06-plugin-architecture.md#activation-on-a-page)) |
| CloudKit scheduling and account change (R2) | Not exercised | Sync owner: account change, offline, quota, crash and replay tests |
| Erasure and exported copies (R2) | Undo is not deletion; exported or trained effects cannot be recalled | Privacy owner: retention and tombstone policy, disclosed limits |
| Artifact signer trust (R2 import) | Hash or signature alone is not trust | Security owner: trust enrollment and archive limits |

**Acceptance:** each row closes only with the named evidence. A document-only
mitigation, missing hardware or an inconclusive measurement leaves it open.
