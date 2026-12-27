---
type: Issue
id: "R4-06"
trail: R4-BACKENDS
release: R4
repository: github.com/bajor/unpolar-inference
depends_on: ["R4-01"]
status: Deferred
---
# R4-06. macOS Apple Metal backend optimizations: GDN fusions, command-buffer pipelining, and startup shader cache

**[user requirement, 2026-12-27 UTC; Deferred to R4; [ADR-0091](../../adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)]**
Optimize the `macos-decision` Apple Metal backend (shared by macOS Safari XPC
and R3 macOS Chrome & Firefox `unpolar-host`) using the Metal techniques cataloged in
`github.com/bajor/open-source-inference-engines`, reducing 3- and 9-question
latency, cold-start shader jitter, and wired GPU memory delta.

## Read first

- [Task R4-01](R4-01-r4-engine-optimization-catalog-and-profiling-gate.md)
- [Section 38](../../38-r4-engine-optimization.md)
- [Section 30.4 macOS Metal profile](../../30-inference-placement.md#the-metal-build-in-the-safari-handler)
- [Gate catalog (`OPT-01`, `PERF-13`, `MODEL-05`, `MOD-01`, `BUILD-01`)](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. **Metal Gated DeltaNet, `SSM_CONV+SiLU`, and graph-copy reductions:**
   - Benchmark fused/chunked Metal GDN kernels (WY/UT form where beneficial on
     Apple Silicon GPUs), `SSM_CONV` fused with `SiLU`, `simdgroup` norm-gate,
     and redundant copy/transpose elimination (`llama.cpp T46/T53/T58`,
     `MNN T19`, `uzu T5/T22`, `Crane T2`).
2. **Async command buffers, `commitAndContinue` & startup pipeline precompilation:**
   - Evaluate asynchronous command buffers, `commitAndContinue`, concurrent
     dispatches, and eager Metal pipeline precompilation / binary archive
     caching at load (`llama.cpp T50/T51/T52/T56`, `ExecuTorch T41`,
     `LiteRT-LM T5`), measuring `model_load_cold_ms`, `cold_to_warm_ratio`, and
     `wired_memory_delta_mib` on `floor-mac`.
3. **Metal Q8_0 prefill GEMM, Split-K & causal-triangle FlashAttention:**
   - Benchmark Metal `simdgroup` `Q8_0` GEMM, Split-K reduction, and
     FlashAttention skipping the causal upper triangle (`llama.cpp T51`,
     `MNN T17/T18`, `uzu T6/T33`).
4. **FP32 accumulation parity guard vs `macos-cpu-ref`:**
   - Verify every Metal kernel maintains `MODEL-05 <= 0.01` probability parity
     (and `<= 1e-2` centered option-logit parity) against `macos-cpu-ref`,
     applying FP32 accumulation in attention/GDN reductions (`MLC LLM T52`)
     wherever FP16 accumulation eats into the `0.01` budget.
5. **Trial execution (`OPT-GUARD-01` on `floor-mac`) & 3-repo docs:**
   - Execute each Metal `OPT-R4-<nnn>` candidate in an isolated `git worktree`
     (primary crate scope: `crates/backend-ggml-metal`) via `opt-hillclimb` and
     `cargo xtask opt-trial` locally on `floor-mac` under `tools/device-lock`
     (1, 3, and 9 questions, EN and PL, with `MTL0` GPU proof; Linux server
     cannot run Apple Metal), merging verified winners cleanly in `R4-07b`,
     archiving dated rejection records, and documenting every merged winner
     across `unpolar-inference`, `unpolar-architecture`, and
     `unpolar-performance` ([ADR-0094](../../adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)).

## Verification and acceptance

- Every adopted Metal optimization passes `OPT-01`, `PERF-13` on `floor-mac`
  (staying within `730 MiB` XPC cap and `wired_memory_delta_mib` bounds),
  `MODEL-05` vs `macos-cpu-ref`, `MOD-01` (zero Metal symbols leaking into
  `ios-decision` via `BUILD-01`), and `FORM-02`.
- Rejected candidates retain dated measurement records.

## Stop conditions

Do not start before `R4-01` is owner-approved. Never link Metal into
`ios-decision` (`BUILD-01`/`PERF-08`) or exceed the `0.01` `MODEL-05` drift cap.
