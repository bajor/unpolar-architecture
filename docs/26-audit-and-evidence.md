---
type: Reference
status: Draft evidence record
---
# 26. Audit, prepared changes and executed evidence

This is the human-readable execution record for the verification-first draft.
Source research began 2026-11-09 UTC; completion checks continued 2026-11-10 UTC.
The [research snapshot](research/0001-verification-tooling.md) owns external sources.
The [risk register](18-risks-and-unknowns.md) owns unresolved acceptance gates.
Nothing here claims a product implementation or operational protected CI service.

## Original weaknesses and architectural corrections

| Original weakness / failure scenario | Draft correction and remaining limit |
|---|---|
| Five/six repos defended as necessary for independent releases | One product monorepo with feature/package boundaries; architecture and existing skills/CI homes retained; no product repo created |
| Feature logic spread among global services/stores/UI/test folders | One complete owning feature root, compiler/AST/build inventory and registration/cycle gates specified |
| Illustrative contracts with boolean/optional invalid combinations | Validated domain types, explicit result/state variants, ownership/error/cancel/retry/idempotency and compatibility obligations |
| Hash-only cache returns old model/criteria predictions | Full semantic cache identity, transient bounds and generation checks |
| Late command dims recycled/revealed content | Page/content/policy/model/reveal-bound commands; stale results rejected |
| A valid minus requires inference provenance | Inference-independent atomic capture and optional observation enrichment |
| Sync convergence asserted through last-writer ordering | Causal idempotent operations, explicit conflict/undo, deterministic projections, crash/replay properties/formal scope |
| Category policy lacks membership evidence | Separate versioned membership contract; organization-only until a verified producer exists |
| Adapter imported without fitted calibration or signer authority | Complete compatible model/calibration/profile tuple, trust enrollment and bounded non-executable parsing |
| Containing iOS app treated as always-running native host | Actual content/background/native-extension path; physical lifecycle/runtime feasibility remains blocked |
| Append-only raw content without erasure | Payload separation, tombstones, account/erasure epochs and honest external-copy/model limitations |
| Upstream accuracy/calibration substitutes for product quality | Independent definitions/splits/slices, actual target calibration and whole-pipeline/device evidence required |
| AGENTS/LLM review substitutes for enforcement | 33 mandatory rule IDs with concrete gate/evidence/failure contracts |
| Green native CI can hide missing/stale jobs/results | Protected expected inventory, external policy/collector, exact attempt/source/base and hostile-green denial design |

The six original review findings and collection proposal were read. This draft
addresses their architectural interactions, but no existing Trail finding is
resolved: the design is revised but native feasibility and protected enforcement
experiments remain unperformed. Preserve the existing user-intent/ADR-0012 clarification, including
minus-only collection and no mandatory manual annotation, over older proposals
that mentioned plus or explicit user label corrections.

## Prepared artifacts and ownership

| Artifact | Prepared result |
|---|---|
| Architecture | Updated 19 original views/agent templates, 33-rule matrix, native/shared-skill/map/Buildkite/bootstrap/functional/comment specifications and machine-readable design examples |
| Decisions | Historical ADRs preserved; six new proposed decisions explicitly qualify/supersede earlier choices after review |
| Generic pstack skills | Six complete useful copied/adapted packages under tools-configs, with full MIT licenses and per-file upstream/installed provenance |
| Generic Apple skills | Six local canonical payloads with adapted debugging/performance/concurrency references, full MIT text and per-file provenance |
| Shared CI | Existing buildkite-pipelines plugin extended with a verification template, fixed worker adapter and focused Bats tests; existing Python ML behavior retained |
| Application-specific verification | Exact bootstrap/local ownership specification only; unpolar application repository does not exist |
| AGENTS policy | Root architecture entry and five policy/scope templates updated; no global/personal settings or unrelated app policies changed |

Selection/adaptation reasons are in section 21. Debugging, smoke, profiling and
physical-device rules are in section 22. The copied iOS Debugger Agent workflow
negotiates official MCP capabilities and falls back to native CLI/XCUITest, not renamed
XcodeBuildMCP calls. Unsupported actions are explicit blockers.

## Executed checks and limits

**[verified, local execution]** The original shared Buildkite baseline passed
ShellCheck and 40 Bats tests. The first adapter passed 49; that historical output
remains in the prepublication snapshot. Independent review found that its
candidate-checkout/receipt handling could not establish authority. The revised
request-only adapter passed ShellCheck and 48 tests: expected revision/policy/
job arguments, missing capability/identity, invalid pins, backend failure, child
environment clearing and preserved plugin pins. It does not claim source,
receipt or isolation verification. The real adapter returns nonzero without its
absent worker backend. No Buildkite service or Mac worker was configured here.

The reusable skill byte auditor passed five tests covering changed/missing/extra
payloads, license integrity, malformed metadata and symlinks. Its committed
command is recorded in package provenance and PR #88. All twelve adopted skills
passed inventory/digest/license/link/shell and deliberate-tamper checks. Hashes in
the same editable manifest detect accidental drift, not authenticity. External
approved whole-tree pins, synchronizer and protected promotion remain future work.

All six pstack packages retain upstream disable-model-invocation=true. The
Codex bundled raw metadata validator rejects that field. It also rejects the Apple
skills' standard top-level compatibility field. Both incompatibilities remain
recorded. Temporary projections omit only the named unsupported field to check
remaining metadata. Neither the validator nor distributed field was weakened.
Field presence does not prove invocation control or four-harness discovery.

The separate shared phone-scanner fix passed three regression tests executing
its actual workflow step. They reproduce the old SHA-256 false positive and
retain recognized phone formats, including a number on the same line as a hash.
Existing shared scanner CI continues to block affected skill PRs until the fix
is separately approved, deployed and the exact heads rerun. No exception or
fabricated green check was added to those PRs.

[The evidence index](evidence/index.md) distinguishes historical worktree results
from current commands, package audits, publication identities and hosted states.
These are bounded unsigned local records, not production attestations. Native
MCP/build/test/debug/smoke, physical profiling, formal proofs, product property/
mutation suites, model quality and automatic fleet propagation were not executed.

Diagram rendering was attempted with a temporary pinned Mermaid CLI install,
which failed with ENOSPC before rendering. Only task-created files were removed.
Link/frontmatter/fence/width/source checks ran; graphical rendering remains
unverified. No application tests were invented for this documentation repository.

## Independent review and concrete corrections

Independent architecture, Apple and CI/verification agents reviewed the original
design. A later source pass caught partial feature-map coverage; complete required
inventory and explicit blocked journeys replaced that shortcut. Fresh Claude
sessions then reviewed exact published architecture, skill and CI heads.

| Concrete failure found | Correction / remaining evidence |
|---|---|
| Generic skills impose Unpolar purity/comment/layout rules on unrelated consumers | Generic workflows read consumer policy; Unpolar's explicit strict rules stay in its templates/gates |
| Comment cleanup could delete semantic directives/legal notices or continue without a checker | Stop before unsupported deletion; preserve required bytes and block unresolved approval; no invented exception |
| Skill paths assumed without actual harness registration | Resolve existing canonical paths; unavailable discovery remains blocked; never change global settings implicitly |
| Incomplete feature examples / ambiguous observation authority | Metadata examples and complete inventory; independent requirements or authorized changes determine expectations |
| Apple release skill never archives/exports | Actual archive/export recipe, final artifact identity and nested entitlement/package verification |
| Dirty repair attributed only to HEAD | Clean release snapshot; local diagnostic evidence identifies HEAD plus patch/untracked digests |
| Attach trace presented as startup/final signed-artifact performance | Separate XCTest launch scenario; record profile-signing differences and representativeness limits |
| Created simulator never booted or cleaned | Help-qualified boot/readiness before install; cleanup only run-created resources |
| Candidate Git/config/environment/receipt upload treated as a trust boundary | Request-only adapter; private source materialization, isolated execution and protected evidence/admission belong to the future backend |
| Foundation lacks complete invariants, allowed edges or authoritative commands | Stable requirement IDs, explicit core/adapter ownership, protected verifier interface, policy applicability and failing canaries |
| Broad skill PRs exceed review scope | Application/formal/correction and Apple build/debug/performance split into independent draft units |
| Hash substrings treated as phone data | Separate reviewed token-boundary fix with failing-old/passing-new workflow fixtures |

The user explicitly requires absolute first-party zero comments. A generic global
shortcut-comment convention cannot override that request. Valid constraints move
to Markdown/types/checks; required legal/tool bytes retain protection. Third-party
upstream API-doc exemptions were intentionally not adopted as Unpolar exceptions.
Review suggestions based on unavailable native runtime remain hypotheses, not
observed platform failures. Exact heads, repeat review and CI outcomes are in
[the publication manifest](evidence/publications.json). Review is not admission.

The final independent source reviewer found no new material issue at the recorded
skill, auditor and launcher heads. It reran five auditor tests, all twelve payload
audits, 26 local references, six shell recipes, ShellCheck and 48 Bats tests.
Final Claude repeats and new split-unit reviews were attempted but hit the
five-hour account limit, resetting 2026-11-10 13:20 UTC. No account/model/settings
workaround was attempted. Earlier-head Claude findings and their corrections do
not constitute final-head approval. The foundation repeat and scanner Claude
review remain unavailable under that limit.

Hosted GitHub checks at the recorded heads pass for the Buildkite adapter,
package auditor security scan and separate phone-scanner fix. All six skill PRs
still fail the current shared phone scan; the separate fix was not merged. The
package auditor's behavior tests were local, not a claimed hosted unit-test job.

## Remaining acceptance work and publication

Negative fixtures still required for operational gates include alias/cycle/symlink
imports, hidden state/effects, actual comments beside strings, skill+lock rewrites,
omitted maps/features, weakened requirements, empty suites, surviving valid
mutants, proof-bound changes, baseline replacement, wrong destinations, empty
traces, stale screenshots/results, removed jobs, wrong source/base/attempt and
forged evidence. Only tests actually named in retained outputs are demonstrated.

After user confirmation the infrastructure changes and bounded foundation were
committed/published. The large existing architecture change is reference material,
not one merge-ready review. Later A2/A3 depend on prerequisite acceptance/merge
and remain specifications because this task forbids merges. No original finding
was resolved, no product repository/feature was created and no PR was merged.
The existing [reference change](https://entire.com/et/unpolar/-/trails/1/changes/unpolar-architecture/1)
preserves the original product-description text in its Trail history.

Outstanding decisions require real Mac capabilities, native-extension lifecycle
experiments, approved device/model budgets, selected mutation/formal qualification,
bootstrap/discovery/synchronization, protected worker/collector provisioning and
real host exact-revision non-bypass admission. Passing local audits do not satisfy
those operational prerequisites. The dependency-ordered roadmap owns their
reproducible acceptance criteria and deliberate failure tests.
