---
type: Architecture View
status: Proposed
---
# 15. Agent engineering policy and independent verification

**[design choice]** Humans own requirements, consequential decisions and promotion
of verification policy. Agents may implement within approved scope and propose
changes to policy; they cannot authorize their own weaker checks. AGENTS.md guides
behavior. The [mechanical rule matrix](20-enforcement-matrix.md) is the enforcement
specification, and [Buildkite architecture](24-buildkite-automation.md) defines trust.

## Common rules

1. Inspect repository status/remotes and current instructions. Preserve unrelated
   work, configured integrations and privacy. Do not invent CLI flags.
2. Retrieve recorded intent through Entire and structural context through Graph;
   current source/tests establish behavior. Missing history is not invented intent.
3. Define contracts and independent acceptance scenarios before implementations.
   Keep each feature's logic/UI/adapters/tests/fixtures inside its single root.
4. Write pure functions over immutable values in the domain. No hidden or shared
   mutable state. Effects exist only in explicit owned platform adapters; passing
   an effectful callback into the core does not make it pure.
5. Add no first-party source comments or suppressions. Keep architectural reasoning
   in Markdown/contracts. Preserve legal/tool necessities under protected exact
   exceptions; the older generic ponytail/MARK guidance does not apply here.
6. Run applicable build/type/lint/unit/integration/property/mutation and selected
   formal/native/privacy/performance/model checks. No coverage score replaces a
   behavioral oracle or killed critical mutant. Missing capability is not a pass.
7. Use official Apple MCP for supported interactive actions and official CLI for
   unattended verification. Discover approved skills and actual tool capabilities.
8. Record executed commands and authentic evidence. Do not claim a build, journey,
   proof, profile or synchronization passed from configuration or prose alone.
9. Never weaken CI, expected scenarios, properties, mutation scope or baselines to
   satisfy a failing implementation. Escalate a genuine requirement conflict.
10. Preserve transcript/privacy settings. Explicit commit approval and publication
    workflow still apply; no product features or merges are authorized by this
    architecture task.

## Ownership and reusable workflows

| Artifact | Canonical owner | Other repositories may |
|---|---|---|
| Product intent and architecture | unpolar-architecture | Reference immutable decision/requirement IDs |
| Feature implementation and local verification scenarios | The product feature in unpolar | Consume published contracts; never import its private implementation |
| Generic skills | tools-configs | Vendor approved pinned payloads with provenance; no independent edits |
| Shared pipelines/checks and protected verifier policy | buildkite-pipelines plus approved external control plane | Reference immutable modules and supply reviewed local target/scenario configuration |
| Gate promotion/required checks and signing | Independent human/infrastructure identities | Propose reviewed changes; implementation identities cannot promote or bypass |

Generic skills cover reusable engineering workflows. `verify-unpolar`, app
journeys, feature descriptors and target-specific behavior stay in unpolar.
No application repo contains a separately maintained copy of generic pipeline logic.

## Correction-to-enforcement record

| Defect class | Prevention | Deterministic check | Required demonstration |
|---|---|---|---|
| Stale classification/presentation | Versioned semantic identity and generation-bound immutable commands | Properties plus stale-generation mutant | Old result cannot change revealed/recycled content |
| Lost/duplicated capture | Inference-independent atomic transaction and idempotent operation ID | Crash/replay/integration/state-machine checks | Kill after acknowledgement and retry without loss/duplicate |
| Preference treated as rhetoric | Distinct types and independent annotation purpose | Contract/model evaluation and negative fixtures | Minus never supplies detector gold; mismatched criteria cannot apply |
| Hidden mutable state/effects | Restricted pure targets and explicit effects | Compiler/AST purity, alias and denial tests | Introduced clock/global/mutator is rejected |
| Local skill fork/CI bypass | External approved catalog/verifier and protected admission | Digest/discovery/job/evidence checks | Rewritten payload+lock or no-op CI cannot authorize merge |

For recurring defects, inspect why prior gates missed them. Prefer architecture
and types, then deterministic checks and regression properties/mutants, then skill
and feature-map changes. Record defect, cause, prevention, check and observed
rejection evidence. Adapt pstack correct; do not continually add prose as the only
response. A source-comment exception cannot close a mechanical enforcement gap.

**Acceptance:** local instructions remain concise, shared logic has one owner,
all mandatory rule IDs have effective negative tests, and completion claims link
to executed current-revision evidence and independent review. A proposed workflow
or an agent's assurance is never sufficient proof.
