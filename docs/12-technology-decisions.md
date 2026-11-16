---
type: Architecture View
status: Proposed
---
# 12. Technology choices and verification prerequisites

**[design choice]** Prefer native compilers and platform tools, small stable
contracts and existing shared infrastructure. Every choice is prospective until
a bootstrap PR in [section 25](25-roadmap.md) qualifies it.

| Concern | Selection | Trade-off and required proof |
|---|---|---|
| Apple application | Swift 6 and SwiftUI, feature-local SwiftPM targets, complete strict concurrency, warnings as errors | Strong value types and compiler isolation; physical lifecycle tests still required |
| Browser extension and site plugins | TypeScript `strict` with `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`; ESLint `typescript-eslint` strict-type-checked, `eslint-plugin-functional` in pure code, `noInlineConfig` | Kept thin: extraction, presentation, messaging; no domain decisions |
| Self-hosted training | Python with uv, pyright strict, ruff | Training dependencies excluded from app builds by DEP-01 |
| Contracts | Versioned schemas and golden JSON fixtures in `shared/contracts`; hand-written Swift and TypeScript types | CON-01 round-trip; code generation only if fixtures prove insufficient |
| Repository tooling | `tools/repo` (stdlib Python), `Makefile`, plain git hooks in `.githooks` | No hook framework dependency; one implementation shared by hooks and CI |
| Comment checker | Pinned tree-sitter grammars for Swift, TypeScript and Python | One checker for three languages; fixtures per grammar (CMT-01) |
| Functional style | Pure immutable core; minimal explicit effect adapters | Restricted subset enforced by target deps and lint; no universal purity proof |
| iOS model and runtime | Trimmed multilingual-e5-small encoder derived from the Mac model (section 8.10), int8 with 4-bit embeddings, Core ML `cpuOnly` by default, never GPU compute units; Core AI once the deployment target is 27 | Caps 32 MB artifact, 130 MB peak; measured 29.5 MB and 11.7 MB ([M-2026-11-11](measurements/2026-11-11-extension-model-load/index.md)) ([section 29.3](29-device-performance.md#293-budgets-and-hard-caps)); profiles in [section 30](30-inference-placement.md) |
| iOS tokenizer | **[candidate, unmeasured]** swift-transformers `Tokenizers` (Apache-2.0; BPE, WordPiece and Unigram) loading the trimmed `tokenizer.json` from the App Group container | Its target depends on `Hub` and `swift-jinja`: dependency tree, no-network test, footprint and token parity with Python must pass first ([section 30.11.5](30-inference-placement.md#30115-ios-tokenizer-measurement-r1-independent-of-wasm)) |
| WebAssembly for ML | Not adopted in R1. Tokenization and inference stay native; WASM-01 keeps `.wasm` files and `wasm-unsafe-eval` out of the extension. Candidate if the spike passes: ONNX Runtime Web, `wasm` provider, minimal build, ORT format, iOS encoder only | Weights cannot be mapped, the extension process has no measured limit, and policy needs the native handler anyway ([section 30.11](30-inference-placement.md#3011-webassembly-evaluated-not-adopted-in-r1), [ADR-0032](adr/0032-wasm-candidate-backend.md)) |
| Mac model and runtime | basal-omni-pico Q8_0 GGUF on llama.cpp `b12110` XCFramework, CPU backend, mapped weights, repacking off; Metal only after measurement; embeddings mode with last-token pooling and a native category head, no prompt code in the app ([ADR-0031](adr/0031-baked-classifier-no-prompt.md)) | Caps 900 MB artifact, 730 MB peak; measured peak 414 MB with 8 sequences; encoder fallback |
| Cluster naming LLM | basal-omni-1.1-max (Gemma 4 12B, Apache-2.0) run locally on user-controlled or Premium hardware ([section 8.8](08-ml-architecture.md#88-personal-training-from-llm-named-clusters)) | Never shipped in the app; register inputs only ([section 14](14-licensing-strategy.md#commercial-use-register)); basal-2.0 is excluded by Bielik's terms |
| Derivation | `local-training derive`: PyTorch distillation and pruning, `coremltools` quantization and export; corpus scores from the shipped primary GGUF on the pinned llama.cpp | One training (ADR-0025); student-to-primary agreement and MODEL-04 lineage gate |
| Persistence | Process-safe local store in the App Group behind feature-owned ports | Crash, concurrency and erasure tests required |
| Sync (R2) | Account-partitioned CloudKit private database | Scheduling is opportunistic; local pending state explicit |
| Apple interactive tools | Official `xcrun mcpbridge` | Discover the installed tool schema before use |
| Apple scripted tools | `xcodebuild`, `simctl`, `devicectl`, `xcresulttool`, `xctrace` | Pin Xcode in the CI image; read installed help |
| Performance | XCTest metrics, Instruments Power Profiler, `xctrace` | Physical devices only; see section 29 |
| Shared skills | Copies from `github.com/bajor/skills` pinned in `skills.lock.json` | SKL-01 drift check; harness discovery qualified per harness ([section 21](21-skills.md)) |
| CI/CD | Buildkite; generated `steps.yml` with `if_changed`; generic checks from `bajor/buildkite-pipelines` by tag | Agent 3.117 or later; same `make` targets as git hooks ([section 24](24-buildkite-automation.md)) |
| Property testing | fast-check (TypeScript), Hypothesis (Python), `swift-property-based` candidate (Swift) | Swift library is small and young: qualify in PR [3/8] |
| Mutation testing | StrykerJS incremental, mutmut, `muter` for Swift (to qualify) | Replaces the earlier custom SwiftSyntax runner plan |
| Formal verification | TLA+ through the `statechart` skill, for model activation and capture/sync only | Bounded models mapped to real transitions ([section 23](23-feature-maps-and-formal-verification.md)) |

**[verified, GitHub API, 2026-11-10]** `typelift/SwiftCheck` last received a push
on 2022-04-03, so it is not selected. `muter-mutation-testing/muter` was pushed
on 2026-10-23 and `x-sheep/swift-property-based` on 2026-11-10. Activity is not
compatibility: both still need qualification against the pinned Xcode.

Do not add a redundant Xcode wrapper, an alternate MCP server, a speculative
service, a generic provider framework or a remote plugin loader. A missing
official capability needs a short written comparison before a third-party tool
is selected.

**Acceptance:** every selected tool has an exact pin, a license record, an owner
and a passing qualification run in its bootstrap PR. An unqualified tool blocks
the gate that depends on it; it is never silently skipped.
