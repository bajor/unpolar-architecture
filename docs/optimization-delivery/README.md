# Optimization backlog: R2 Research and R3 Experiments

**[user requirement, 2027-01-01 UTC; [ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
The experiment cards of the
[inference optimization program](../34-inference-optimization.md), split cleanly
across **R2 (Performance research — reports only)** and **R3 (Decision and
optimizations)** toward the June 2027 Data Science Summit (DSS) talk (*"A
decision model inside a Safari extension on iPad, within the 124 MiB limit,
with every optimization measured"*):

- **R2 (Performance research — zero product or engine code changes):** reuses
  `O01`–`O04` and `O13` (diagnostic measurement only) alongside
  [`R2-01`](../r2-delivery/tasks/R2-01-open-source-inference-engines-review.md)
  (review of `github.com/bajor/open-source-inference-engines`) and owner gate
  [`R2-02`](../r2-delivery/tasks/R2-02-performance-research-report.md) (final
  ranked report and Rust engine recommendation).
- **R3 (Decision and optimizations):** opens with owner gate
  [`R3-DEC-01`](../r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md)
  (reopening the Rust engine vs `llama.cpp` decision rescinded from `ADR-0075`
  by `ADR-0101`) and
  [`R3-DEC-02`](../r2-delivery/tasks/R3-DEC-02-post-decision-backlog-reconciliation.md)
  (reconciling the backlog for the chosen branch). Former card `O09` is
  **Withdrawn** (superseded by `R2-02` + `R3-DEC-01`). Remaining experiments
  (`O05`–`O08`, `O10`, `O11`, conditional Rust `O12a`–`O12d`/`O12`, `O14`,
  `O15`) run strictly after `R3-DEC-02`.

Section 34 owns the limits, metrics `M1`–`M6`, baselines `B0-078` /
`B0-R1-065a`, `homelab` vs Apple testing rules, and experiment discipline; a
card names its question, prediction, `homelab` vs Apple split, what to change
(R3 only), and what to measure. A card is done when its dated measurement
record exists.

## How to execute

1. Read [section 34](../34-inference-optimization.md), then the card.
   `depends_on` is the order; a card starts when its prerequisites are `Done`.
2. **Where we test (`homelab` vs Apple):** use `homelab` (`linux-opt-host`,
   AMD Ryzen 5 2600X `x86_64` `AVX2`/`FMA` + RTX 2060) by default for
   correctness, output parity, allocations, and CPU microbenchmarks. Treat any
   `homelab` timing or memory number strictly as a **hypothesis** about iPad,
   never a result (`homelab` cannot test ARM `dotprod`/`i8mm`/`sme`, Apple
   Accelerate/AMX, or Apple Metal). Measure baselines, winning variants, and
   Apple-only paths on physical `floor-mobile` (`iPhone Air` first, `iPad Air
   M3` fallback per [ADR-0099](../adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md))
   and `floor-mac`. **Adopt an optimization only after physical Apple
   measurement.**
3. Write the pre-run prediction (`M1`, `M2`, `M3`) into the record before
   measuring (34.4 rule 2), and preserve `MODEL-05` (`M3 <= 0.01`).
4. The owner adopts or rejects each R3 change in its record (34.4 rule 4).
   An adopted change merges with its record; a rejected change keeps its record
   and its branch is closed.
5. Publish updates on <https://bajor.github.io/unpolar-performance/plan.html>
   and <https://bajor.github.io/unpolar-performance/postep.html>.

## Order

```text
Legend: --> must complete before.

R2 (Performance research -- reports only, zero code changes):
[078a] + [065a] --> [O01 B0] --+--> [O02 profile] --> [O03 bounds] --+
                               +--> [O04 memory] --------------------+
                               +--> [O13 cold vs warm (diag only)] --+
[065a] --> [R2-01 OSIE review] --------------------------------------+
                                                                     v
                                                        [R2-02 final report]
                                                           (owner gate)
                                                                |
R3 (Decision and optimizations):                                v
                                                        [R3-DEC-01 Rust?]
                                                           (owner gate)
                                                                |
                                                                v
                                                        [R3-DEC-02 reconcile]
                                                                |
   +--> [O05 threads]   (after O02)                             |
   +--> [O06 ARM]       (after O03) --> [O07 int8] (after O04) --> [O10 margin]
   +--> [O08 GDN path]  (after O02)                             |
   +--> [O11 precision] (after O04)                             |
   +--> [If YES: ENG-01..ENG-05b + FV-01..03 -> O12a..O12d -> O12]
        [If NO:  withdraw ENG/FV/O12*; patch llama.cpp upstreamably]
                                                                |
                                                                v
                                         [O14 user view] --> [O15 final run]
                                                                |
                                                                v
                                         [BYOM-01..07, 077, ANE-01 (post-talk)]
Withdrawn: [O09] (superseded by R2-02 + R3-DEC-01).
```

## Cards

### R2 — Performance research (reports only)

| Card | Question | Release |
|---|---|---|
| [O01](tasks/O01-baseline-and-cost-model.md) | What does one item cost on `floor-mobile`, and how does it split into state and question? | R2 |
| [O02](tasks/O02-time-profile.md) | Where does the time of one item go? | R2 |
| [O03](tasks/O03-bound-analysis.md) | Is each part bound by compute, by memory traffic or by overhead? | R2 |
| [O04](tasks/O04-memory-by-step.md) | Where do the `107.89 MiB` (iPad handler) go, step by step? | R2 |
| [O13](tasks/O13-fresh-and-warm.md) | Why is the first item in a fresh handler ~14% slower (`ru_majflt`, handler lifetime; measurement only)? | R2 |
| [R2-01](../r2-delivery/tasks/R2-01-open-source-inference-engines-review.md) | Which techniques in `open-source-inference-engines` fit `pico-t`, iOS CPU, and macOS Metal? | R2 |
| [R2-02](../r2-delivery/tasks/R2-02-performance-research-report.md) | Final R2 report: ranked optimization areas and recommendation on building a Rust engine (owner gate) | R2 |

### R3 — Experiments and final DSS run

| Card | Question | Release |
|---|---|---|
| [O05](tasks/O05-threads-and-pool.md) | How many threads, and does a persistent pool help? | R3 |
| [O06](tasks/O06-arm-target.md) | Which ARM instructions can the build use on every admitted Apple device? | R3 |
| [O07](tasks/O07-int8-matmul.md) | Is an int8 product faster and lighter than dequantize-and-SGEMM? | R3 |
| [O08](tasks/O08-gated-deltanet-path.md) | Which Gated DeltaNet prefill path is faster on Apple CPU? | R3 |
| [O10](tasks/O10-spend-the-margin.md) | What should freed memory buy: a larger micro-batch or a longer state? | R3 |
| [O11](tasks/O11-state-precision.md) | Can a smaller state or cache stay inside the `0.01` drift budget? | R3 |
| [O12a](tasks/O12a-arm-isa-and-blas-scratch-elimination.md) | ARM ISA (`O06`), `25.6 MiB` `ggml-blas` scratch elimination (`O07`), and `n_ubatch = 128` (`O10`) on the Rust engine (conditional on `R3-DEC-01 = YES`) | R3 |
| [O12b](tasks/O12b-bucketed-graph-cache-provider.md) | Data-driven `BucketedGraphCacheProvider` on `ENG-04b`'s `GraphProvider` (conditional on `R3-DEC-01 = YES`) | R3 |
| [O12c](tasks/O12c-macos-system-prefix-3slot.md) | 37-token `SystemPrefix3Slot` reuse on `macos-decision` only (conditional on `R3-DEC-01 = YES`) | R3 |
| [O12d](tasks/O12d-rust-cold-start-warmup-and-prefetch.md) | Rust cold-start warmup & bounded prefetch (`O13` carryover; conditional on `R3-DEC-01 = YES`) | R3 |
| [O12](tasks/O12-branch-work.md) | Consolidated Rust-engine optimization integration (`O12a`–`O12d`; conditional on `R3-DEC-01 = YES`) | R3 |
| [O14](tasks/O14-user-view.md) | What does the user see: arrival rate, 5 s latency budget, energy, and the Mac? | R3 |
| [O15](tasks/O15-final-run.md) | Final Apple device comparison against `B0-R1-065a` and measured evidence for the June 2027 DSS talk | R3 |

### Withdrawn

- Withdrawn by [ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md):
  [O09](tasks/O09-gate-g1.md) (superseded by `R2-02` + `R3-DEC-01`).
