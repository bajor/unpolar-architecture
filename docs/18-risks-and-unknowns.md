---
type: Architecture View
status: Proposed
---
# 18. Risks, unresolved decisions and release blockers

**[design choice]** Unknown thresholds or unavailable checks block the applicable
admission/release promise. They do not become green by omission. No benchmark,
proof, native runtime capability or host-protection result is invented here.

| Risk or unresolved choice | Current evidence/status | Required owner and acceptance |
|---|---|---|
| iOS inference process/lifecycle | Prior containing-app assumption contradicted by Apple messaging; actual native-extension feasibility unverified | Apple/runtime owner proves model/runtime/requests with containing app stopped, process termination and physical resource limits |
| Native model portability | Upstream Python/MLX/GGUF availability does not establish a Swift/iOS extension port or equivalent calibration | Runtime owner validates exact base/adapter/tokenizer/quantization/runtime/calibration tuple |
| Device support and performance budgets | No selected supported device floor, measured latency/energy/RAM or approved thresholds | Product owner approves supported matrix after physical experiments; undefined budgets block release |
| Target-domain/model quality | No independent benchmark or acceptable per-slice FP/FN/calibration threshold | Independent benchmark steward approves rubrics, splits, language/viewpoint/ambiguity slices and uncertainty policy |
| Personal training sufficiency | Minus-only capture may lack retain examples and reliable holdout | Trainer skips insufficient runs without fabricated labels or manual product annotation |
| Artifact signer trust/resource safety | Signature/hash shape alone is insufficient | Security owner specifies trust enrollment, archive/tensor limits and activation/crash recovery properties |
| CloudKit scheduling/account boundaries | Actual app/extension transaction and sync scheduling not exercised | Sync owner tests account change, offline, quota, crash/replay, cloud-confirmed export and erasure propagation |
| Erasure and external copies | Undo is not deletion; exported/trained effects cannot be recalled universally | Privacy owner defines retention/tombstone/backup/endpoint receipts and discloses limits |
| Contract generation and mixed-version support | Schema generator and actual Swift/TS/Python conformance not selected/executed | Contract owner qualifies pins and old/new consumer fixtures before implementation |
| Restricted purity analysis | General purity is undecidable for unrestricted code; dynamic dispatch/macros/native calls create coverage gaps | Verifier owner qualifies a restricted subset, unresolved-call denial and alias/effect fixtures |
| Swift properties/mutation | Swift property runner compatibility and scoped SwiftSyntax mutation runner unqualified | Test-infrastructure owner demonstrates compatible runner plus meaningful critical-mutant kills |
| Comment grammar coverage/legal metadata | Cross-language deterministic checker not implemented; tool directives need exact exceptions | Verifier owner qualifies all admitted source grammars and controlled legal/tool patterns |
| Skill metadata/discovery | Apple metadata checks pass; raw pstack validator rejects preserved disable-model-invocation key; four-harness effective loading untested | Skills owner resolves validator/harness compatibility without silently dropping invocation policy; execute canaries |
| Shared skill/pipeline promotion | Drafts are uncommitted; no approved catalog/source commit contains them yet | Independent maintainer reviews/splits/promotes immutable releases; do not pin absent payloads |
| Buildkite worker/admission trust | Dispatcher only; real protected verifier/service/identity and pools unprovisioned | CI owner proves missing/no-op/forged/wrong-revision denial and credential isolation |
| Entire preview integration | Guides disagree on identifiers/missing results; observed architecture gates disabled/no CI | Host admin proves real selector and stale/pre-install/canceled/missing-result denial; exact-revision admission or explicit blocker |
| Evidence retention and privacy | Storage plan, access and retention not provisioned | Evidence owner establishes private retention receipts and deletion/redaction controls |
| Site drift/accessibility | No real site adapters yet; markup and permissions change | Feature owner validates synthetic fixtures plus actual observable Safari journeys and failure-open behavior |
| Review completeness | Independent design reviews and one local CI/skills code review completed; two additional reviewers hit usage limits; published-revision Claude review remains outstanding | Complete independent exact-published-revision review before readiness; local tests are not that review |
| Architecture review size | Comprehensive draft exceeds one 15-minute review | Publish coherent review units per roadmap; do not disguise a large PR as several commits |

Source and rationale are in [the research snapshot](research/0001-verification-tooling.md),
[executed evidence](26-audit-and-evidence.md) and the specific contract/CI/Apple/ML
sections. V1 remains independent from future premium cloud training.

**Acceptance:** each blocker has a concrete experiment/check and an accountable
role; only observed evidence can close it. Maintain unresolved status after a
document-only mitigation, missing hardware, inconclusive measurement or failed
review session. No safeguard is declared operational solely by this blueprint.
