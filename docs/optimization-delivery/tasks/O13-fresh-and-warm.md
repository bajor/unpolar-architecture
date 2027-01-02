---
id: "O13"
trail: O
repository: github.com/bajor/unpolar-inference
depends_on: ["O01"]
status: Deferred
week: "T19, 2027-04-12"
release: R2
---
# O13. Diagnose fresh vs warm handler cost (R2 measurement only)

**[user requirement, 2027-01-01 UTC; [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]** R2 diagnostic measurement only — **zero product or engine code changes** (any warmup/prefetch implementation runs in R3 under `O12d` or an R3 experiment after `R3-DEC-02`).

**Question.** Does a fresh Safari extension handler process run slower than a warm one (testing the **[assumption]** ~14% gap extrapolated from earlier app-process runs in `M-2026-11-27`), and if so, how much of the measured difference comes from major page faults (`ru_majflt`) on the first item vs runtime/BLAS initialization, and how long does the handler keep the model resident across idle gaps (33.9)?

## Read first

- [Section 34.5](../../34-inference-optimization.md#345-leads) lead 6
- [Experiment 33.9](../../33-r1-experiments.md#339-handler-lifetime-with-the-model-resident): handler lifetime with the model resident

## Where we test (`homelab` vs Apple device)

- **`homelab` (`linux-opt-host`, `x86_64`):** log-parsing and `cold_to_warm_ratio` / `ru_majflt` analysis scripts only (Linux page-cache timings are not valid for iOS/iPadOS Safari).
- **Apple device (`floor-mobile` / `floor-mac`):** authoritative diagnostic measurement of first vs second item latency, `ru_majflt`, and handler resident lifetime (33.9) on R1 stock engine — **zero product or engine code changes in R2**.

## Predict

State before running whether you expect a measurable fresh-vs-warm gap in the real Safari handler (relative to the `~14%` **[assumption]** from app-process runs) and what share you predict comes from `ru_majflt` page-ins on mapped weights vs runtime/BLAS initialization.

## Deliver

1. On the unmodified R1 stock engine (`B0-078` / `B0-R1-065a`), measure the first and second item across three fresh handler processes on `floor-mobile` (and `floor-mac`), recording `cold_to_warm_ratio` and `ru_majflt` / page-in counts.
2. Measure handler resident lifetime across idle gaps on `floor-mobile` (33.9).
3. Feed the measured decomposition into [`R2-02`](../../r2-delivery/tasks/R2-02-performance-research-report.md) so R3 decides whether warmup/prefetch (`O12d` or a `llama.cpp` experiment) is worth implementing.

## Acceptance

A dated diagnostic record with the cold-vs-warm decomposition, `ru_majflt` counts, and handler lifetime, with zero product or engine code changes.
