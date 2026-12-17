---
type: Issue
id: "PEG-09"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PEG-02", "PEG-03", "PEG-04", "PEG-05", "PEG-06", "PEG-07", "PEG-08", "PE-17"]
status: Deferred
tier: Free
release: R2
---
# PEG-09. Guardrail diff check skill, run before every push

**Placeholder [user requirement, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code. It checks that agents do not weaken the guardrails of PEG-02 to PEG-08 to get a green build.

## Read first

- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rules 10 and 11
- [ENG-02](../../20-enforcement.md#eng-02-guardrail-diff-check-r2)

## Deliver

1. The `verify-engine-guardrails` skill under `.agents/skills/`: it diffs a change against its merge base and fails on every pattern of ENG-02.
2. `make check-engine-guardrails`, run by the `pre-push` hook and the merge workflow.
3. A handoff check: a check that could not run is named in the handoff, never reported as passing (rule 10).

## Verification and acceptance

One seeded diff per ENG-02 pattern fails in `pre-push` and in the merge workflow; a clean diff passes. The skill is listed in the repository's `AGENTS.md` as mandatory before every push.
