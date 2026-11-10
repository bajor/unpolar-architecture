---
type: Architecture View
status: Proposed
---
# 1. Executive summary

**[design choice]** Build a user-controlled, reversible filter for polarizing,
radicalizing, propagandistic and manipulative content. The user defines their
preferences; the authors do not impose a universal censor. Stock and openly
licensed dataset-tuned starting models are independent of optional personal
training. Minus/undo capture examples, the system labels them against confirmed
criteria, and unreliable or insufficient data cannot train. Inference remains
local; premium cloud training is excluded from V1.

All product implementation is intended to be agent-generated. Humans approve
requirements/decisions and inspect independent executed evidence. This blueprint
therefore specifies constraints that compilers, deterministic analysis, tests,
protected CI and runtime observations can enforce. AGENTS.md and LLM review alone
are insufficient.

| Decision | Verification-first result |
|---|---|
| Repository boundaries | One future product monorepo plus existing architecture, generic skills and shared pipeline homes; independently released packages |
| Feature organization | Every feature has exactly one owning directory including logic/UI/adapters/contracts/tests/fixtures; compiler/AST/build graphs enforce it |
| Functional style | Pure immutable domain transitions and typed effects; no hidden shared state; narrow explicit platform owners |
| Contracts | Validated domain types/sum types, explicit failures, cancellation/retry/idempotency, state authority and mixed-version compatibility |
| Test quality | Meaningful unit/integration/property tests and critical mutation kills, with bounded formal verification for consequential state machines |
| Apple tooling | Official Xcode MCP for supported interactive work; Apple CLI for deterministic unattended native verification and profiling |
| Skills | Pinned copied/adapted pstack and selected Dimillian workflows in tools-configs; app-specific skill/maps remain in the product repo |
| CI/CD | Reusable modular Buildkite pipelines/checks in buildkite-pipelines; product repos contain pinned references/configuration |
| Trust | Independently promoted verifier/policy, actual expected-job/scenario inventory and exact-source evidence; candidate cannot weaken its own gates |
| Future propagation | Metadata plus actual-target bootstrap and scheduled audit install/verify applicable skills, tooling and gates automatically |
| ML assurance | Independent definitions/evaluation/splits/viewpoint/language/ambiguity checks; no benchmark or hardware claim without measurements |
| Provenance | Entire links requirement, contract, implementation, map/skill, executed checks, artifacts, review and decision; provenance is not proof |

The original draft's largest weaknesses were unforced repository fragmentation,
global technical-layer feature scattering, incomplete contracts, obsolete-result
races, unsupported iOS host assumptions, inference-dependent capture, unspecified
sync/erasure, insufficient model assurance and unprotected green merge states.
The [audit](26-audit-and-evidence.md) records concrete scenarios and residual risks.

**Actual status:** documentation and three independent infrastructure drafts are
prepared locally. The Buildkite dispatcher is exercised by orchestration tests;
the protected verifier/service is not provisioned. No product features, native
build/profile, formal model or model-quality benchmark is claimed. No PR is merged.

**Acceptance:** the [rule matrix](20-enforcement-matrix.md) covers every mandatory
constraint; [roadmap/bootstrap](25-infrastructure-roadmap.md) orders reviewable
infrastructure PRs and requires meaningful allowed/denied evidence before product
work. [Section 18](18-risks-and-unknowns.md) keeps unverified capabilities explicit.
