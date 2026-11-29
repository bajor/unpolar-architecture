---
id: "026a"
trail: C
repository: et/unpolar/unpolar
depends_on: ["026-bdd"]
status: Planned
---
# 026a. Qualify R1 pre-publication performance comparisons

**[design choice]** Extend the first-app measurements into repeatable collection checks.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Pre-publication procedure](../../29-device-performance.md#2981-r1-pre-publication-regression-check)
- [Required devices](../../29-device-performance.md#295-device-coverage)
- [PERF-09](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Extend tasks 018/026's native commands and task P09's history to compare
   pinned main/candidate builds across the required physical rows. Qualify only
   delivered launch/idle, inert extension and synthetic bridge/workload cases now;
   each later feature adds its real cases before its own publication.
2. Measure noise/repeatability and protect applicable absolute/regression budgets.
   Keep synthetic fixtures, workload, OS/tool, power and build/source identities
   explicit. Initial new-workload baselines do not substitute for existing comparisons.
3. Extend the PERF-09 runs that tasks P14 and P15 already make from the pre-push
   hook and the Buildkite device step.
   Validate outcome, required rows, comparison identities and exploratory evidence;
   reject app-affecting missing/inconclusive inputs. No custom evidence service.
4. Exercise an indirect-risk scenario beyond a named timing benchmark, such as
   repeated lifecycle transitions causing retained memory or extra messages.
   Use real measured observations, not a claim to detect every unknown regression.

## Verification and evidence

Run baseline/candidate comparisons on every required device under section 29.8.1.
Seed a slowdown, stale baseline, omitted device and missing exploratory record;
each makes the maintained command nonpassing. Demonstrate that being under a hard
cap does not excuse a reproduced relative regression. Validate generated CI YAML
officially. Record all missing measurements as blocked, never zero-cost results.

## Stop conditions

Do not widen tolerances to pass, substitute simulators, reset baseline to candidate,
or add model workloads. Missing hardware/access stays an explicit owner blocker.

## Acceptance

The existing native runner enforces PERF-09 locally before publication and in CI,
with comparable physical evidence and reproducible failures on the named defects.
