---
type: Research
status: Snapshot
timestamp: 2026-11-09T20:48:00Z
---
# Verification tooling and original architecture audit

## Question and method

Which existing repositories, upstream skills, Apple capabilities and CI controls
can support independently verifiable agent-generated software? Inspect recorded
intent first, then current documents/source, installed CLI help and primary
upstream documentation. All 19 original architecture sections, agent templates,
current worktree and seven open trail findings were read. Entire search returned
three commits and no checkpoint transcript; historical intent beyond the Trail
and user clarification is not inferred as recorded fact.

This is a dated source snapshot, with later execution status in
[section 26](../26-audit-and-evidence.md). Source inspections can verify identifiers,
license bytes and documented interfaces. Single-vendor capability claims remain
single-source evidence with low confidence for unexecuted runtime suitability.
[COI: Apple, Buildkite, Entire, OpenAI, Anthropic and harness/tool authors] applies
to their own capability descriptions. No vendor benchmark number is a product
acceptance result. No independent performance/quality corroboration exists.

## Findings and confidence

| Finding | Evidence and confidence | Design consequence |
|---|---|---|
| Only architecture exists in unpolar project | Entire repository-list result and current origin; direct snapshot, bounded to that project | One future product monorepo, no migration of nonexistent product repositories |
| Existing shared repositories are suitable | GitHub metadata and local source for tools-configs/buildkite-pipelines; direct inspection | Reuse generic skills source and selected modular CI plugin |
| pstack requested names all exist | Full source pin 4161d4ef5051574e825ffe70e2f43a2e49e4b3db and MIT license; direct source fact | Adapt real workflows; none is itself CI automation or deterministic comment enforcement |
| Dimillian debugging depends on XcodeBuildMCP | Pinned source 05ba982bfeb0d77d3c97d4542b0ee15034d05f84; direct source fact | Copy/adapt useful workflows and legal provenance; do not introduce old provider solely for syntax |
| Apple official MCP exposes versioned capabilities | Official external-agent/CLI/testing/release docs; single-vendor, runtime unverified | Negotiate installed schema, demonstrate canaries and use CLI unattended |
| Pi/OpenCode syntax changed | Installed Pi 1.5.0/OpenCode 2.2.0 help plus pinned Pi source; syntax verified, connection unverified | Built-in MCP/config schema must be version-qualified, not copied from old examples |
| Safari native messaging reaches native extension | Apple messaging and lifecycle docs; documented platform behavior | Reject always-running iOS containing-app inference assumption; actual lifecycle/resource experiment required |
| Current Trail can appear mergeable without proof | Direct Trail snapshot: no CI and gates disabled | Protected check/expected-job/evidence/host denial must be demonstrated |
| Native Buildkite/Entire integration is preview | Both vendors' guides; operational setup unverified | Use native integration, qualify actual selectors/missing-result behavior before admission |
| Signed YAML is not complete trust | Buildkite signing/enforcement docs; single-vendor capability boundary | Protect verifier/script/image/environment/requirements and signing identity independently |
| Pure functional core reduces hidden state | Explicit design inference, informed by Granin/typed functional design and compiler limits | Immutable contracts, explicit effects and restricted subset checks, not a universal purity claim |

## Original weaknesses and concrete failure scenarios

- Five/six product repos were defended with an unsupported assertion that a monorepo
  forces one release. Global technical folders provide no complete feature ownership.
- Illustrative contracts omit authority, error/cancel/retry/idempotency invariants.
- Hash(text+platform) caches reuse old model/criteria outputs. Commands identified
  only by ContentId can dim a recycled node or override a later reveal.
- Feedback requires a model result, so missing inference can lose a valid minus.
- Last-writer/append-order prose does not specify sync convergence, undo-before-mark,
  clock skew or concurrent conflicts. Append-only captured text lacks erasure.
- Category filtering has no membership evidence; incompatible calibration can
  activate; unknown signing keys are treated as if signature meant trusted.
- Teacher-only evaluation reproduces teacher errors; task calibration and Stage-0
  false negatives are not certified by upstream accuracy.
- Prose rules/LLM reviews do not prevent a no-op pipeline, rewritten test oracle,
  empty selector, locally rewritten skill+lock, or forged old screenshot/result.

The active critique/remedies and residual risks are tracked in sections 18, 20,
24, 26 and 27. New design decisions are proposed ADR-0013 through ADR-0018;
implementation ordering is [section 25](../25-infrastructure-roadmap.md).

## Contradictions and fetch limitations

Entire and Buildkite guides differ on required-check identifier spelling and
missing-result defaults. Do not guess a universal selector; use a controlled run
and denial tests. Xcode release documentation describes newer UI/debug operations,
so older blanket claims that official MCP cannot do those operations are stale.
The exact installed schema and live Mac behavior remain unverified.

Apple pages sometimes present a JavaScript-only shell; primary Markdown content
was retrieved where available. Some web-reader fetches for Entire guides failed;
retained primary-source snapshots were used and runtime claims remain unverified.
No Mac toolchain was available. Raw skill metadata validator rejects the retained
pstack disable-model-invocation field; this is an explicit compatibility issue,
not permission to remove invocation semantics. A later Claude memory-doc check
supports native AGENTS loading conditionally; fallback imports are only needed
when effective native loading is unavailable.

# References

All links are primary sources, accessed 2026-11-09 or checked again 2026-11-10 UTC.
The following grouped bibliography is authoritative for this snapshot.

1. BACKNOTPROP/PSTACK. [Pinned source and skills](https://github.com/backnotprop/pstack/tree/4161d4ef5051574e825ffe70e2f43a2e49e4b3db); [MIT license](https://github.com/backnotprop/pstack/blob/4161d4ef5051574e825ffe70e2f43a2e49e4b3db/LICENSE). Source/workflow provenance.
2. RICOUARD, Thomas. [Dimillian Skills pinned source](https://github.com/Dimillian/Skills/tree/05ba982bfeb0d77d3c97d4542b0ee15034d05f84); [MIT license](https://github.com/Dimillian/Skills/blob/05ba982bfeb0d77d3c97d4542b0ee15034d05f84/LICENSE). Apple workflow adoption.
3. APPLE. [External Xcode agents](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode); [CLI reference](https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference); [testing](https://developer.apple.com/documentation/xcode/testing); [Xcode 27 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes). [COI: Apple].
4. APPLE. [Safari messaging](https://developer.apple.com/documentation/safariservices/messaging-between-the-app-and-javascript-in-a-safari-web-extension); [lifecycle](https://developer.apple.com/documentation/safariservices/optimizing-your-web-extension-for-safari); [XCTest metrics](https://developer.apple.com/documentation/xctest/performance-tests); [simulator limitations](https://developer.apple.com/documentation/metal/developing-metal-apps-that-run-in-simulator). [COI: Apple].
5. BUILDKITE. [Entire provider](https://buildkite.com/docs/pipelines/source-control/entire); [signed pipelines](https://buildkite.com/docs/agent/self-hosted/security/signed-pipelines); [enforcement](https://buildkite.com/docs/platform/security/enforcing-security-controls); [dynamic pipelines](https://buildkite.com/docs/pipelines/configure/dynamic-pipelines). [COI: Buildkite].
6. ENTIRE. [Check requirements](https://docs.entire.com/guides/ci/checks); [gates](https://docs.entire.com/guides/trails/gates); [CLI source](https://github.com/entireio/cli). Installed agent-help was authoritative for actual commands. [COI: Entire].
7. OPENAI. [Skills](https://learn.chatgpt.com/docs/build-skills); [MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli). [COI: OpenAI].
8. ANTHROPIC. [Skills](https://code.claude.com/docs/en/skills); [instruction loading/imports](https://code.claude.com/docs/en/memory). [COI: Anthropic].
9. BADLOGIC. [Pi MCP](https://github.com/badlogic/pi-mono/blob/c9dd2c530160a2c698959771955a682b2b0c5161/packages/coding-agent/docs/mcp.md); [Pi skills](https://github.com/badlogic/pi-mono/blob/c9dd2c530160a2c698959771955a682b2b0c5161/packages/coding-agent/docs/skills.md). [COI: harness author].
10. OPENCODE. [MCP](https://opencode.ai/docs/mcp-servers/); [skills](https://opencode.ai/docs/skills/). [COI: harness author].
11. KINAS, Remigiusz. [Basal fine-tuning](https://github.com/rkinas/basal/blob/38b7a954bbc46750e76df0546b2aa056fa48086a/docs/FINETUNE.md); [NOTICE](https://github.com/rkinas/basal/blob/38b7a954bbc46750e76df0546b2aa056fa48086a/NOTICE). [COI: model author].
12. GRANIN, Alexander. [Functional Design and Architecture materials](https://github.com/graninas/Functional-Design-and-Architecture). Selected design ideas; no framework adopted.
13. SWIFT PROJECT; MICROSOFT; PYTHON SOFTWARE FOUNDATION. [SwiftSyntax](https://github.com/swiftlang/swift-syntax); [TypeScript compiler API](https://github.com/microsoft/TypeScript/wiki/Using-the-Compiler-API); [tokenize](https://docs.python.org/3/library/tokenize.html). Parser capabilities, not an implemented purity/comment gate.
14. TEST TOOL AUTHORS. [fast-check](https://fast-check.dev/docs/introduction/); [Hypothesis](https://hypothesis.readthedocs.io/en/latest/); [SwiftCheck](https://github.com/typelift/SwiftCheck); [StrykerJS](https://stryker-mutator.io/docs/stryker-js/usage/); [mutmut](https://mutmut.readthedocs.io/en/latest/). Qualification prerequisites in section 27. [COI: tool authors].
15. BAJOR. [tools-configs](https://github.com/bajor/tools-configs); [buildkite-pipelines](https://github.com/bajor/buildkite-pipelines). Existing shared ownership and source inspection.
