---
id: "026b"
trail: C
repository: et/unpolar/unpolar
depends_on: ["026a"]
status: Planned
---
# 026b. Create and qualify the product-local R1 performance verification skill

**[design choice]** Make pre-publication measurement and indirect-risk review repeatable.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Local skill ownership](../../21-skills.md#215-application-specific-skills-monorepo-only)
- [Authoritative procedure](../../29-device-performance.md#2981-r1-pre-publication-regression-check)
- [Qualified comparison runner](026a-prepublication-performance-comparison.md)

## Deliver

1. In `et/unpolar/unpolar`, the repository containing the iOS/iPadOS/macOS apps,
   create/adapt `.agents/skills/perf-check/SKILL.md` using the approved generic
   verification-skill workflow. Keep the name and local ownership; do not edit
   pinned generic skills or create a competing performance skill in this repository.
   Verify the approved `create-verification-skill` version is present; if absent,
   sync it through the existing protected lock/update workflow before use. A needed
   maintainer unblock is an explicit prerequisite, not permission to edit a copy.
2. Trigger before every R1 trail/change publication or update, including indirect
   dependency/resource changes. Link to section 29.8.1 instead of copying its
   budgets/device list. Run maintained native commands and actual app access paths;
   remove R2/R3 model prerequisites and the draft's option to defer devices to CI.
3. Guide a diff-based indirect-risk review: identify what could slow or grow outside
   the obvious path, define a bounded exploratory scenario/expected result, run it
   on real devices and turn confirmed defects into maintained regressions.
4. Report scope, source/build identities, per-device comparisons, anomalies and
   pass/fail/blocked/not-applicable outcomes. Missing measurements never become pass.
   State the limit: this process cannot prove absence of every unforeseen regression.

## Verification and evidence

Qualify in fresh agent sessions using representative requests to publish an app
change, an indirect shared-dependency change and a docs-only change. Include seeded
slowdown and unavailable-device cases. Inspect actual tool/native result evidence,
not only the agent's final claims. Compare against the authoritative procedure;
record trigger misses, false passes and corrections. Demonstrate a real physical
comparison and scoped exploratory run across the required rows before acceptance.

## Stop conditions

A written skill, screenshot or transcript alone does not qualify it. Do not change
permissions/provider settings, invent results, raise budgets or publish a blocked
candidate. Keep user text and private device/signing identifiers out of evidence.

## Acceptance

The app repository contains one discoverable, exercised R1 `perf-check` skill that
uses PERF-09 and reports supported outcomes truthfully before trail publication.
