---
type: Specification
status: Withdrawn
---
# 38. Former R3 Catalog Engine Optimization Plan (Superseded by ADR-0101)

**Superseded on 2027-01-01 UTC by
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md).**
Former cards `R3-00a`, `R3-00b`, and `R3-01`..`R3-08` (which assumed a
pre-committed Rust engine in R2 followed by a separate catalog-optimization
release and R4 cross-platform handoff) are marked `Withdrawn`.

The active post-R1 inference optimization program now lives solely in
[section 34](34-inference-optimization.md):
- **R2 (Performance research — reports only):** `O01`–`O04`, `O13`
  (measurement/diagnostic only),
  [`R2-01`](r2-delivery/tasks/R2-01-open-source-inference-engines-review.md)
  (review of `github.com/bajor/open-source-inference-engines` for `pico-t`,
  iOS CPU, and macOS Metal), and owner gate
  [`R2-02`](r2-delivery/tasks/R2-02-performance-research-report.md).
- **R3 (Decision and optimizations):** owner gate
  [`R3-DEC-01`](r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md)
  (Rust engine vs upstreamable `llama.cpp` patches),
  [`R3-DEC-02`](r2-delivery/tasks/R3-DEC-02-post-decision-backlog-reconciliation.md)
  (post-decision backlog reconciliation), and the R2-ranked Apple optimization
  experiments (`O05`–`O15`) followed by BYOM/ANE.

<a id="3811-r3-north-star-ranked-4-pillar-priority-order-and-open-source-inference-engines-filter-playbook"></a>

Historical ADRs ([ADR-0091](adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md),
[ADR-0094](adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md),
[ADR-0095](adr/0095-swap-r3-r4-apple-first-opt-rulesets-and-device-reachability.md))
remain archived unchanged as historical records.
