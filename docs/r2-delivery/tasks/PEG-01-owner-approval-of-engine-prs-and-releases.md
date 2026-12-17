---
type: Issue
id: "PEG-01"
trail: PortableEngine
repository: github.com/bajor/unpolar-inference
depends_on: ["PE-02"]
owner_gate: true
status: Deferred
tier: Free
release: R2
---
# PEG-01. Owner approval of every engine PR and every release

**Placeholder [user requirement, 2026-12-16 UTC].** High-level scope only;
PE-01 refines it. A guardrail card: it lands before any engine code (section 37.9).

## Read first

- [ADR-0074](../../adr/0074-owner-approval-of-decisions-engine-changes-and-releases.md)
- [Section 37.9](../../37-portable-inference-engine.md#379-guardrails-for-ai-agents), rules 1 and 13
- [POL-02 and REL-03](../../20-enforcement.md#pol-02-and-rel-03-owner-approval)

## Deliver

1. `engine/**` and `contract/**` added to the repository's protected paths, so every engine PR waits on Environment `protected-paths` (POL-02).
2. The release workflow's publishing job moved onto Environment `release-approval`, so every DecisionKit version waits for the owner (REL-03).
3. The owner configures both environments with themself as the required reviewer; the agent prepares the change and stops.

## Open decisions parked here

**[user requirement, 2026-12-17 UTC]** Still open after the owner's iPad
review of 2026-12-17; the owner asked to park unanswered questions on the
cards they block. The step a question affects does not start before the
owner answers it in the engine's
[open questions](https://github.com/bajor/unpolar-inference/blob/main/docs/engine/decisions.md#open-questions),
where its proposed default stands.

- **Q-A and Q-B** ([ADR-0074](../../adr/0074-owner-approval-of-decisions-engine-changes-and-releases.md)). Does owner approval of decision PRs and of releases start now, in R1, rather than with this card?
- **Q-C** (ADR-0074). A separate GitHub account for agents, so that GitHub itself tells the owner's approval from an agent's?

## Verification and acceptance

An `engine/**` PR and a release run each stay `waiting` until the owner approves that run; a new push waits again; a status-only change passes without one. The owner confirms the environment settings.
