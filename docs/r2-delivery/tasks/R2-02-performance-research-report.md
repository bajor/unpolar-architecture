---
type: Issue
id: "R2-02"
trail: R2-RES
release: R2
repository: github.com/bajor/unpolar-architecture
depends_on: ["O01", "O02", "O03", "O04", "O13", "R2-01", "R2-03"]
owner_gate: true
status: Deferred
---
# R2-02. Final R2 performance research report: ranked optimization areas and Rust engine recommendation

**[user requirement, 2027-01-01 UTC; [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
Final deliverable and exit gate of **R2 (Performance research)**. Reports only
— **zero changes to product or engine code**. Synthesizes the physical Apple
measurements from `O01`–`O04` and `O13` with the `open-source-inference-engines`
audit from `R2-01` into one decision-grade report that ranks optimization areas
and delivers an evidence-backed recommendation on whether to build a Rust
engine or optimize `llama.cpp` in R3.

## Read first

- [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
- [Section 34: Inference optimization program](../../34-inference-optimization.md)
- Measurement records from [`O01`](../../optimization-delivery/tasks/O01-baseline-and-cost-model.md),
  [`O02`](../../optimization-delivery/tasks/O02-time-profile.md),
  [`O03`](../../optimization-delivery/tasks/O03-bound-analysis.md),
  [`O04`](../../optimization-delivery/tasks/O04-memory-by-step.md), and
  [`O13`](../../optimization-delivery/tasks/O13-fresh-and-warm.md)
- Review report from [`R2-01`](R2-01-open-source-inference-engines-review.md)
- Standalone `plimsoll` library documentation, `optimizations/` folder +
  metrics catalog, and pre-push verification skills from
  [`R2-03`](R2-03-plimsoll-library-docs-and-verification-skills.md)
  (`OPT-METRICS-01`, `DOCS-OPT-01`, `DOCS-SYNC-01`, `DOCS-VISUAL-01`)

## Where we test (`homelab` vs Apple device)

- **`homelab` (`linux-opt-host`, AMD Ryzen 5 2600X `x86_64` `AVX2`/`FMA` + RTX
  2060):** data aggregation, Amdahl calculations, and document checks. Any
  `homelab` timing cited is explicitly tagged as a hypothesis, never an Apple
  result.
- **Apple device (`floor-mobile` / `floor-mac`):** all baseline, profile,
  memory-map, and cold-vs-warm numbers cited in this report must come from
  physical Apple records (`O01`–`O04`, `O13`, `065a`).

## Deliver

Write the dated R2 final report under `docs/research/` (and link it from
`docs/34-inference-optimization.md` and `unpolar-performance`):

1. **Measured bottleneck synthesis:** exact post-R1 baseline (`B0-078` /
   `B0-R1-065a`), operation-group time shares (`O02` M6), compute vs memory vs
   overhead bounds (`O03`), step-by-step `SafariWebExtensionHandler` memory map
   (`O04`), and fresh-vs-warm decomposition (`O13`), testing the initial
   `M-2026-12-09` hypothesis (`967 ms` prefill = `~63%` of `1,545 ms` for 3
   questions; `2x` faster prefill -> `~1,060 ms`, `-31%` **[computed]**).
2. **Ranked optimization areas:** rank every candidate optimization area (mapped
   to R3 `O*` experiments and `R2-01` catalog techniques) by:
   - expected latency gain via Amdahl's law (`Σ share × (1 − 1 / speedup)`
     multiplied by baseline item latency in M1 ms, explicitly distinguishing
     **[measured]** inputs from **[computed]** estimates and **[assumption]**
     speedups);
   - separate expected M2 peak-footprint change in MiB derived from `O04`'s
     phase-by-phase allocation and lifetime map (accounting for overlapping
     allocations and whether freeing one buffer shifts the peak to another
     phase — never estimated with Amdahl's latency formula);
   - engineering cost (time before the June 2027 DSS talk);
   - risk (breaching `124 MiB` / `< 115 MiB` `078p`, exceeding `MODEL-05 <=
     0.01` drift, or breaking App Review / Safari handler stability);
   - **`homelab` testability:** what `homelab` (`x86_64` Ryzen 5 2600X) can
     verify vs what strictly requires physical Apple hardware (ARM
     `dotprod`/`i8mm`/`sme`, Accelerate/AMX, Metal, iOS Jetsam).
3. **Explicit recommendation on the Rust engine (for `R3-DEC-01`):**
   - Compare **Option YES (build the modular Rust engine on `ggml` kernels)**
     against **Option NO (optimize `llama.cpp`, preferring upstreamable
     patches)** using the measured overhead share above kernels (`O02`/`O03`),
     the measured `llama_vocab` / BLAS scratch memory breakdown (`O04`), the
     time budget before June 2027 DSS, and the primitives guiding principle
     (where performance wins on conflict).
   - State a single clear recommendation with concrete evidence and the
     conditions that would flip it.

## Acceptance (R2 exit gate)

- Final R2 report committed under `docs/research/` with every number tagged
  **[measured]**, **[computed]**, or **[assumption]**.
- Zero changes to product or engine runtime code across all of R2 (only
  measurement records, reports, `plimsoll` library documentation, and
  doc/optimization verification skills under `R2-03`).
- `R2-03` (`plimsoll` deep-dive visual library docs, `optimizations/<NN>-<id>/`
  folder + metrics catalog + 5 monochrome global SVG charts,
  `verify-optimization-metrics` / `OPT-METRICS-01`, `verify-optimization-docs`
  / `DOCS-OPT-01`, `verify-docs-code-sync` / `DOCS-SYNC-01`, and
  `verify-docs-visual-and-clarity` / `DOCS-VISUAL-01`) is `Done`.
- **Owner explicitly approves `R2-02`** (`owner_gate: true`), closing R2 and
  unlocking R3 (`R3-DEC-01`).
- `verify_architecture.py all` passes with 0 errors.
