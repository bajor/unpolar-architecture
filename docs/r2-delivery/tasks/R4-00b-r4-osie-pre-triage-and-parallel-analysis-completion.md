---
type: Issue
id: "R4-00b"
trail: R4-CORE
release: R4
repository: github.com/bajor/open-source-inference-engines
depends_on: ["R4-00a"]
owner_gate: false
status: Deferred
---
# R4-00b. Pre-triage and parallel completion of all relevant remaining `open-source-inference-engines` analyses (`N = 4` tracks on Linux)

**[user requirement, 2026-12-27 UTC; Deferred to R4; [ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)]**
Before freezing R4's candidate optimization queue in `R4-01`, complete the
analysis queue of [`github.com/bajor/open-source-inference-engines`](https://github.com/bajor/open-source-inference-engines)
on `linux-opt-host` using `next-ticket-r4` in **`N = 4` parallel analysis
tracks**: first run a structured pre-triage over the `88` unchecked entries in
`analyses/README.md` (at `origin/main` `8f4d729`+) to exclude pure wrappers and
out-of-scope browser-only targets, then analyze every remaining relevant engine
in parallel and record all verified techniques in `analyses/unpolar.toml`.

## Read first

- [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)
  and [ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)
- [Task R4-00a](R4-00a-r4-linux-multitrack-supervisor-and-host-provisioning.md)
- [Section 38: R4 Engine Optimization Program](../../38-r4-engine-optimization.md)
- `github.com/bajor/open-source-inference-engines`: `analyses/README.md`,
  `analyses/unpolar.toml`, and its `inference-engine-analysis` skill

## Deliver

1. **Deterministic pre-triage of all unchecked entries (`88` at `8f4d729`):**
   - Inspect every unchecked (`[ ]`) repository in `analyses/README.md` and
     commit a dated pre-triage ledger (`analyses/pre-triage-r4.md` or
     equivalent repo convention) assigning each entry one explicit disposition
     with a one-line factual rationale:
     - **`analyze`:** real inference runtimes or engines implementing custom
       CPU/ARM64/x86_64/Metal/Vulkan/Android kernels, quantization formats,
       graph/memory/arena/KV allocators, threadpools, or Gated DeltaNet /
       attention / prefix optimizations (including queued high-signal engines
       such as `PowerServe`, `InferLLM`, `quant.cpp`, `TinyChatEngine`,
       `mistral.rs`, `MLX Swift LM`, `ANEMLL`, `SIE`, `FastLLM`, `torchchat`,
       `PMetal`, `Z-Ant`, `Tengine`, `MACE`, `Paddle Lite`, `OnnxStream`,
       `xInfer`, `Jlama`, `Inferflow`, `PicoLM`, `CosmoEdge`, `dabnn`, etc.).
     - **`skip-irrelevant`:** (a) excluded pure browser JS/WASM/WebGPU engines
       (`BrowserAI`, `Paddle.js`, `TensorFlow.js`, `Transformers.js`,
       `Web-RWKV`, `WebDNN`, `WebLLM`, `wllama`), and (b) thin HTTP/API/UI/FFI
       wrappers or bindings that delegate inference unchanged to `llama.cpp`,
       `MLX`, `ExecuTorch`, or `LiteRT` with zero original engine optimization
       commits (verified via repo inspection, never guessed by name alone).
2. **Parallel `N = 4` completion of all `analyze` engines via `next-ticket-r4`:**
   - Run `next-ticket-r4 --phase osie-analysis --tracks 4` on `linux-opt-host`
     using `open-source-inference-engines`'s `inference-engine-analysis` skill
     inside `4` isolated `git worktree`s.
   - For each engine, generate `<owner>--<repo>.md` (with diagrams and verified
     40-character upstream commit SHAs), rate every applicable optimization
     technique in `analyses/unpolar.toml` (`high` / `partial` fit with exact
     heading and rationale), mark it `[x]` in `analyses/README.md`, run
     `make check`, and merge sequentially to `main` under `git-merge-lock = 1`.
3. **Catalog readiness handoff to `R4-01`:**
   - Verify `0` remaining `analyze`-classified entries unchecked, verify
     `make build && make check` passes in `open-source-inference-engines`, push
     `main`, and record the final pinned `origin/main` SHA and total technique
     counts (`high` / `partial`) as the input snapshot for `R4-01`.

## Verification and acceptance

- Every previously unchecked entry in `analyses/README.md` is either fully
  analyzed (`[x]` with report + verified 40-char SHAs + `analyses/unpolar.toml`
  ratings) or explicitly documented with factual evidence in the committed
  pre-triage ledger.
- `open-source-inference-engines` passes its own `make build && make check` on
  `main` with zero broken links, zero schema errors, and all commit SHAs
  verified.

## Stop conditions

Do not start before `R4-00a` is `Done`. Never fabricate commit SHAs or skip an
engine without inspecting its repository to confirm it has no original engine
optimizations.
