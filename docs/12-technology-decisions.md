---
type: Architecture View
status: Proposed
---
# 12. Technology choices and verification prerequisites

**[design choice]** Prefer native compilers and platform tools, small stable
contracts and existing shared infrastructure. All choices below are prospective
unless linked to executed evidence in section 26.

| Concern | Selection | Trade-off and required proof |
|---|---|---|
| Apple application | Swift/SwiftUI with feature-local targets | Strong value types and compiler isolation; strict concurrency and physical lifecycle tests required |
| Browser/site adapters | TypeScript with compiler project/export boundaries | Structural purity needs compiler-resolved AST rules, not readonly annotations alone |
| Self-hosted training | Python with frozen domain values and isolated ML effects | Type/AST rules plus properties; training dependencies excluded from app builds |
| Contracts | One versioned wire-schema source per boundary; generated Swift/TS/Python bindings | Generator choice not finalized; round-trip and mixed-version fixtures required before use |
| Functional style | Pure immutable core; minimal explicit effect adapters | Restricted supported subset; no claim of universal static purity proof |
| Model/runtime | Basal family candidate; evaluate native runtime options | Actual iOS extension/native runtime, calibration and resource budget remain blockers |
| Persistence | Process-safe local store behind feature-owned ports | Storage choice requires crash/concurrency/erasure proof; no duplicated mutable app/extension singleton |
| Sync | Account-partitioned CloudKit private state | Platform scheduling is not continuous execution; local pending and account transitions explicit |
| Model transfer | Explicit file/source import and validated complete tuple | No automatic cross-device weight activation; retain compatible rollback tuple |
| Apple interactive tools | Official `xcrun mcpbridge` | Discover actual installed tool schema and execute capability canaries |
| Apple unattended tools | xcodebuild, simctl, devicectl, xcresulttool, xctrace, LLDB/xcdebug where supported | Pin Xcode/SDK/image, use available help, collect raw evidence |
| Shared skills | Approved generic payloads from existing tools-configs | Pinned vendoring, provenance, integrity and four-harness discovery tests |
| CI/CD | Existing bajor/buildkite-pipelines plugin/modules | Pin full commit; protected worker verifier and exact-revision evidence required |
| Property testing | Language-native generators/state machines | Approved invariants, shrinking/replay, nonempty scenario inventory |
| Mutation testing | StrykerJS/approved Python tool; scoped SwiftSyntax mutation design | Critical seeded survivors block; invalid/timeout mutants are not kills |
| Formal verification | Bounded TLA+/SMT/state-machine tools chosen per invariant | Explicit mapping, assumptions, bounds and seeded counterexamples; no ornamental proofs |

Do not add a redundant general Xcode wrapper, alternate MCP solely to preserve
old skill syntax, speculative microservice, generic provider framework or remote
plugin loader. A missing official capability requires a narrow documented
capability/risk comparison before selecting a third-party alternative.

**Acceptance:** every selected dependency/toolchain has an immutable pin, license,
owner and executed acceptance evidence for its actual use. Unsupported compiler,
parser, runtime or device capabilities block the applicable gate. See
[section 22](22-apple-verification.md) and
[section 27](27-functional-core-verification.md) for version-sensitive commands.
