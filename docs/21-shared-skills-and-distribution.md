---
type: Architecture View
status: Proposed
---
# 21. Shared engineering skills and distribution

**[design choice]** Generic skills have one canonical source in the existing
[bajor/tools-configs](https://github.com/bajor/tools-configs) `skills/` subtree.
Reusable pipeline/check implementations live in
[bajor/buildkite-pipelines](https://github.com/bajor/buildkite-pipelines).
Application-specific verification, requirements, scenarios and feature maps stay
in the owning application repository. Do not send application-specific logic
upstream merely to make every repository install it.

The existing tools-configs inventory already contains shared skills. Extend it,
rather than create another generic skills repository. No personal/global agent
configuration or shared global AGENTS policy is changed by this adoption.

## Pinned upstream adoption

**[verified, source inspection]** The requested pstack names exist at
[`4161d4ef5051574e825ffe70e2f43a2e49e4b3db`](https://github.com/backnotprop/pstack/tree/4161d4ef5051574e825ffe70e2f43a2e49e4b3db/skills).
Its [MIT license](https://github.com/backnotprop/pstack/blob/4161d4ef5051574e825ffe70e2f43a2e49e4b3db/LICENSE)
is retained in each copied package. This establishes source/provenance, not a
working CI integration.

| Canonical pstack skill | Adoption/adaptation and prerequisites |
|---|---|
| create-verification-skill | Keep runnable-app discovery and executed launch/doctor/journey/evidence/cleanup; empty repo receives blocked draft only |
| maintain-verification-skill | Keep live verification and verification-only edits; automation scheduling is our addition, not upstream capability |
| create-formal-verification-skill | Keep property/tool selection, code mapping, bounds and deliberately broken-code proof |
| maintain-formal-verification-skill | Preserve drift/bug/blocked outcomes and stale sync point until real revalidation |
| correct | Prefer architecture/types/purity then deterministic gates; no source-comment exceptions or automatic commits |
| no-comments | Guidance only; deterministic syntax-aware gate is authoritative; remove assumed optional skills/subagents |

All six upstream packages explicitly disable implicit model invocation. Retain
those flags; a trusted maintenance job may invoke a selected workflow explicitly.
They are not hosted automation, source analyzers or formal proof tools by
themselves. The optional statechart dependency is not installed by this draft;
a selected TLA+ reporting path blocks until the complete pinned dependency,
TLC/JDK/runtime and executed seeded failure are available. Do not copy only a
launcher and claim its transitive tools exist.

**[verified, source inspection]** Dimillian skills were inspected at
[`05ba982bfeb0d77d3c97d4542b0ee15034d05f84`](https://github.com/Dimillian/Skills/tree/05ba982bfeb0d77d3c97d4542b0ee15034d05f84).
Preserve [MIT, Thomas Ricouard 2026](https://github.com/Dimillian/Skills/blob/05ba982bfeb0d77d3c97d4542b0ee15034d05f84/LICENSE).

| Upstream skill | Decision and reason |
|---|---|
| ios-debugger-agent | Adopt useful simulator/build/launch/UI/log/repair workflow as apple-debug; replace XcodeBuildMCP dependencies with negotiated official capabilities/CLI |
| swiftui-performance-audit | Adopt intake, trace-driven diagnosis and reporting into apple-performance |
| swift-concurrency-expert | Select relevant strict-concurrency/state-ownership triage into apple-debug |
| swiftui-view-refactor | Do not install as mandatory verification; implementation guidance and MARK comments conflict with requested policy |
| swiftui-ui-patterns | Do not install broad implementation cookbook; use application-specific observable UI tests |
| macos-spm-app-packaging | Do not adopt wrappers/scaffolding; selectively adapt release verification checks only |
| macos-menubar-tuist-app | Reject mandatory Tuist/menubar/layer-tree assumptions without a product requirement |

Six cohesive Apple entry points are apple-build-verify, apple-debug,
apple-smoke-test, apple-performance, apple-device-matrix and apple-release-verify.
The draft payloads contain adapted workflow implementations and references,
per-package MIT text and machine-readable provenance, not links alone. The
[official capability map](22-apple-verification.md) defines their runtime behavior.
No XcodeBuildMCP server is introduced to retain old tool names.

## Provenance and approval contract

Every distributed payload records upstream repository/URL/path, full original SHA,
license, original-file digests, copied/adapted files, modifications, supported
platforms, required tools and validation status. An approved common release adds
its own full commit and catalog digest. A source SHA is not an execution pass.
Draft package validation and native validation are separate status fields.

The [machine-readable draft manifest](specs/skill-distribution.example.json) has
an intentionally null approved commit. It is not installable until promotion
supplies a real commit containing the adopted payloads and an independently
approved catalog. The existing base SHA does not contain these new skills.

## Repository-local discovery

**[verified, documentation/source only]** Current Codex, Pi and OpenCode document
`.agents/skills/<name>/SKILL.md`. Claude documents `.claude/skills` and symlinked
folders. Use one canonical local payload and generated relative links from
`.claude/skills/<name>` to `../../.agents/skills/<name>`. No separately authored
workflow copies. Checkout systems that cannot preserve links may materialize
byte-identical generated copies, checked against the same approved digest.
Sources: [Codex](https://learn.chatgpt.com/docs/build-skills),
[Claude](https://code.claude.com/docs/en/skills),
[OpenCode](https://opencode.ai/docs/skills/),
[Pi pinned source](https://github.com/badlogic/pi-mono/blob/c9dd2c530160a2c698959771955a682b2b0c5161/packages/coding-agent/docs/skills.md).

Pin a tested harness compatibility range, then run discovery canaries at root
and nested working directories. Record loaded path/digest and effective MCP
provider. Global same-name skills, Pi extensions overriding MCP, symlink escapes,
missing local references and incompatible metadata block adoption. Metadata
visibility is not proof that the intended workflow or tool was used.

## Synchronization transaction

1. A trusted updater reads approved common release, catalog and repository metadata.
   Derive platform needs from metadata plus actual targets, not repository name.
2. Select generic skills by approved profile. Keep local `verify-unpolar` and its
   scenario sources outside the shared payload allowlist.
3. Read canonical Git/archive bytes at the immutable common commit, without
   checkout line-ending conversion or untracked/ignored payload injection. Reject
   unreadable inventory and duplicate/contradictory manifests. Verify catalog origin/digest and upstream
   licenses. Refuse unexpected paths, symlinks or unsupported versions.
4. Compare installed bytes and previous lock. Reject local edits, missing files or
   source/lock rewrites inconsistent with the independent approved catalog.
5. Stage selected payloads/licenses/provenance, generate discovery links and
   update the lock atomically. Remove a previously shared payload only through
   reviewed ownership changes; never delete repository-specific skills.
6. Run skill metadata/reference/integrity checks, four-harness discovery and the
   applicable canary workflows. Report unsupported upstream changes explicitly.
7. Open one reviewable update PR with source diff, compatibility report and evidence.
   No automatic fleet-wide replacement or baseline promotion.
8. Merge only after ordinary protected verification and independent policy approval.
   Scheduled audits report stale approved pins but do not silently update them.

**[design choice]** The approved external catalog, not a candidate-writable lock,
is the trust root. Editing a vendored skill and its lock together cannot authorize
an independently modified copy. Updates to generic logic happen in the common
repository first. Application-specific configuration supplies targets/scenarios;
it cannot replace the shared skill body or turn a missing required step into N/A.

## Skill categories and correction

Architecture/contract/purity verification, skill creation/maintenance, formal
verification, map maintenance, native build/debug/smoke/performance/device/release,
CI diagnosis, independent review and correction are shared workflow categories.
Application requirements and commands remain local. Add narrowly scoped CI
triage/review skills when their actual workflow exists; do not claim a category
is implemented by an empty placeholder. Reuse the copied pstack workflows and
six Apple workflows for the categories they actually cover.

Recurring defect correction records defect class, cause, missed gate, architectural
or type prevention, regression property/mutant, checker change, affected skill/map
and observed fail-before/pass-after evidence. New prose alone is insufficient.
No local exception comment or agent-edited exclusion can authorize a bypass.

**Acceptance:** a new Apple target receives the full approved profile at bootstrap;
non-Apple repos receive only applicable generic skills; tampered payload+lock,
missing license, old pin, broken link and wrong loaded origin all fail. Application
journeys remain locally owned. Current validation limits are in section 26.
