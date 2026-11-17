---
id: "015"
trail: B
repository: et/unpolar/unpolar
depends_on: ["014"]
status: Planned
---
# 015. Establish minimal skills and harness safeguards

**[design choice]** Qualify the configured harnesses without duplicating instructions.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Skill distribution](../../21-skills.md)
- [Harness hooks](../../20-enforcement.md#206-agent-harness-hooks)

## Deliver

1. Select only the approved generic skills currently needed; verify their catalog,
   notices and exact source revisions. Implement locked sync and drift detection.
2. Discover actual installed harness schemas and generate supported discovery links.
   Add local R1 verification guidance only for existing commands; later features
   extend it. Full-model performance skill drafts are not R1 prerequisites.
3. Qualify pre-tool/end-of-turn safeguards for each harness actually in use,
   preserving personal MCP, auth, capture, upload and model-spend settings.

## Verification and evidence

Show a vendored edit fails SKL-01, fresh sessions discover the selected skills,
and supported hooks reject validation bypasses and failing stop checks. Record
capability gaps explicitly; CI remains authoritative without a fabricated hook.

## Stop conditions

Missing generic Apple skills need canonical upstream PRs, not hand-edited copies.
Do not install integrations or widen agent permissions merely to finish the task.

## Acceptance

The small pinned skill set is discoverable and immutable, and every claimed
harness safeguard has an observed result or an explicit unresolved limitation.
