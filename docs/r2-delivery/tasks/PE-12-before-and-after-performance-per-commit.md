---
type: Issue
id: "PE-12"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
status: Deferred
tier: Free
release: R2
---
# PE-12. Before-and-after performance for every engine commit

**Placeholder [user requirement, 2026-12-15 UTC; scope: design choice].**
High-level scope only; PE-01 refines it.

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rule 9
- HIST-01, PERF-11 and PERF-12 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)
- The `refresh-limits` skill of `github.com/bajor/unpolar-performance`

## Deliver

1. A verification skill in the inference repository that, for each
   commit merged to `main` that changes the engine, measures M1 to M3 for
   the commit and its parent on the floor devices and writes the delta
   beside the metrics history.
2. Publication of each delta to `github.com/bajor/unpolar-performance`
   through its `refresh-limits` skill, after the merge only.

## Verification and acceptance

A merged engine change produces one published delta row with both
commits named. A measurement that did not run is published as not
measured, never as a number. The performance site's `make check` passes,
and no unmerged commit is pinned there.
