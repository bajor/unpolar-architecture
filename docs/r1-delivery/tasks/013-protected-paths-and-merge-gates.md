---
id: "013"
trail: B
repository: et/unpolar/unpolar
depends_on: ["012"]
status: Planned
---
# 013. Establish protected-path and merge safeguards

**[design choice]** Use host gates and human approval, not a custom trust service.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Protected paths](../../20-enforcement.md#204-protected-paths)
- [Policy block](../../24-buildkite-automation.md#244-protected-path-block)
- [Entire integration](../../24-buildkite-automation.md#247-entire-integration)

## Deliver

1. Implement one authoritative protected-path policy, including release/requirement
   scope and test-removal protection. Generate the maintainer block from it.
2. Arrange the authorized pipeline/repository connection and required check using
   its actual observed identity; keep secrets and settings out of source.
3. Verify the installed Entire merge dry-run operation against failed, blocked and
   missing checks, without performing a merge or granting agent approval powers.

## Verification and evidence

Use isolated candidate changes for protected paths and removed tests. Record the
exact-head build URL and dry-run results; demonstrate that the agent cannot unblock
the maintainer step. Reconcile configured permissions with the documented policy.

## Stop conditions

Missing owner access or an unsupported host gate blocks readiness. Do not change
credentials/permissions, force a merge or construct an alternative approval server.

## Acceptance

Required current checks and protected changes cannot be approved or bypassed by
the implementation agent, and their behavior is observed on the actual host.
