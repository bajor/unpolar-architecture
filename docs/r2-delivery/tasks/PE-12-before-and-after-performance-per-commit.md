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
# PE-12. A performance entry for every merge

**Placeholder [user requirement, 2026-12-15 and 2026-12-16 UTC; scope:
design choice].** High-level scope only; PE-01 refines it. A guardrail
card: it lands before any engine code, because PEG-10 and every later
card compare against its baseline.

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rules 9 and 12
- HIST-01, PERF-11 and PERF-12 in the
  [gate catalog](../../20-enforcement.md#203-gate-catalog)
- The `refresh-limits` skill of `github.com/bajor/unpolar-performance`

## Deliver

1. A verification skill in the inference repository that runs after every
   merge to `main`. When the merge changes `engine/**`, `contract/**`, the
   llama.cpp pin or the build flags, it measures M1 to M3 and the peak for
   the commit and its parent on each required configuration and writes
   the delta beside the metrics history. Otherwise it writes an entry that
   names the commit and states that no engine path changed, with no
   number.
2. Publication of every entry to `github.com/bajor/unpolar-performance`
   through its `refresh-limits` skill, after the merge only: every merge
   leaves one entry there.
3. The run-to-run noise band of each metric on each floor device, from
   repeated runs of one commit, as the input of PEG-10 (Q12).

## Open decisions parked here

**[user requirement, 2026-12-17 UTC]** Still open after the owner's iPad
review of 2026-12-17; the owner asked to park unanswered questions on the
cards they block. The step a question affects does not start before the
owner answers it in the engine's
[open questions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions),
where its proposed default stands.

- **Q12.** How wide is each required configuration's noise band for ENG-03? No number until this card measures the spread.

## Verification and acceptance

Every merge produces exactly one published entry naming its commit; an
engine merge's entry names both commits and holds measured numbers only.
A measurement that did not run is published as not measured, never as a
number. The performance site's `make check` passes, and no unmerged commit
is pinned there.
