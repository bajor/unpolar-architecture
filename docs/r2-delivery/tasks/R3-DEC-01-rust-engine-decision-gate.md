---
type: Issue
id: "R3-DEC-01"
trail: R3-DEC
release: R3
repository: github.com/bajor/unpolar-architecture
depends_on: ["R2-02"]
owner_gate: true
status: Deferred
---
# R3-DEC-01. Owner decision gate: build a Rust engine or optimize `llama.cpp`

**[user requirement, 2027-01-01 UTC; [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
**First card of R3 (`owner_gate: true`).** Based on the owner-approved R2
performance research report ([`R2-02`](R2-02-performance-research-report.md)),
the project owner decides whether R3 builds the project's own Rust engine
(**YES**) or optimizes `llama.cpp` directly, preferring patches suitable for
upstreaming (**NO**).

## Read first

- [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
  (rescinds `ADR-0075`'s pre-committed Rust engine decision and reopens it here)
- [ADR-0075](../../adr/0075-r2-rust-engine.md) and
  [ADR-0074](../../adr/0074-r2-modular-rust-engine-pluggable-backends-and-tokenizer.md)
- Final R2 report from [`R2-02`](R2-02-performance-research-report.md)
- [Section 34.6: Gate G1](../../34-inference-optimization.md#346-gate-g1-open-decision-in-r3-r3-dec-01--rust-engine-vs-patching-llamacpp)

## Deliver

1. Present the `R2-02` evidence summary and both options to the owner without
   choosing on the owner's behalf:
   - **Option YES (build the Rust engine):** keep `ENG-*` and engine
     `FV-01`..`FV-03` cards, refresh their scope/dependencies in `R3-DEC-02`,
     and replace `llama.cpp`'s model layer on existing `ggml` kernels.
   - **Option NO (optimize `llama.cpp`):** withdraw all Rust-only cards, gates,
     and specs in `R3-DEC-02` and optimize `llama.cpp` directly, preferring
     small patches that can be submitted upstream.
2. Record the owner's explicit decision in a new accepted ADR under
   `docs/adr/` (amending `ADR-0101` and resolving `ADR-0075`), citing the exact
   measured `R2-02` report numbers and rationale.

## Acceptance

- New accepted ADR committed in `docs/adr/` recording the owner's **YES** or
  **NO** decision with measured `R2-02` evidence.
- Explicit owner sign-off (`owner_gate: true`).
- Unlocks [`R3-DEC-02`](R3-DEC-02-post-decision-backlog-reconciliation.md).
- `verify_architecture.py all` passes with 0 errors.
