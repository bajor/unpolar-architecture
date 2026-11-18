---
id: "020a"
trail: C
repository: et/unpolar/unpolar
depends_on: ["020"]
status: Planned
---
# 020a. Qualify isolated Safari fixture access

**[design choice]** Make real browser canaries possible without widening production hosts.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Safari verification](../../22-apple-verification.md#223-debugging-and-observable-smoke-verification)
- [Site scope](../../06-plugin-architecture.md#site-plugins)
- [SITE-01 and REL-01](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Qualify a signed test configuration with a controlled isolated-network fixture
   host, test catalog/manifest and synthetic pages. Reuse native build tooling;
   keep fixture declarations owned as test inputs, not live plugin/site entries.
2. Demonstrate an inert test content script on that host using the task-019 bundle.
   Native bridge/capture behavior comes later. Do not invent production consent,
   real-site permissions, a personal-account dependency or a general proxy service.
3. Implement SITE-01/REL-01 checks that reject fixture hosts, test routing and
   resources in Release. Task 037 later qualifies the site generator against this
   established route, rather than replacing it with a second production host list.
4. Record how tasks 021-023, 042-044, 049, 053 and 059 use the fixture route.
   Assign release-compatible route qualification to the actual X/YouTube journeys
   in tasks 049/053 and performance task 059, before release tasks 063/064 consume
   their evidence. A test build cannot prove sealed-payload behavior.

## Verification and evidence

Run the actual signed extension on the fixture page on supported destinations.
Seed a leaked fixture permission/resource in a Release candidate; the check fails.
Verify the real production catalog remains empty until task 045 and that fixture
traffic contains only synthetic content. Record actual permissions and teardown.

## Stop conditions

Unsupported Safari routing, unavailable signing or unqualified release access is
a blocker, not permission for `<all_urls>`, fake native evidence or host spoofing.

## Acceptance

Real Safari can reach the isolated fixture through a reproducible qualified route,
while production scope and release evidence remain separate and truthful.
