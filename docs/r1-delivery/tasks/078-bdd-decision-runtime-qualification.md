---
id: "078-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: []
verifies: "078"
status: Merged
merged_into: "078"
---
# 078-bdd. Gherkin scenarios for 078: Qualifying tier of the decision-runtime spike

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `078` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `078`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [078](078-decision-runtime-qualification.md) qualifies engine
values only from the production runtime in a real extension handler process
on the required devices, and that every value it wrote into the contract
cites its record, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 078](078-decision-runtime-qualification.md) and the sources its
  Read first lists

## Behavior scenarios

Every scenario carries `@task-078`; B2 to B4, B8 and B9 also carry
`@REQ-EFFICIENCY`, and B7 `@REQ-RUNTIME-PROMPTS`.

- **B1.** Given a missing fixture file, a short row and a truncated file,
  one per run, when `bench/` runs, then each run fails loudly naming the
  defect.
- **B2.** Given the required floor devices (`floor-mobile` — floor iPad or
  floor iPhone, [ADR-0065](../../adr/0065-single-mobile-floor-device.md) — plus
  `floor-mac`), when the protocol runs
  through `BasalRuntime` inside the harness's Safari extension handler, then
  each case runs in a fresh process with three consecutive completions per
  shape, on the Mac once on the Metal build and once on the CPU reference
  (`@device`).
- **B3.** Given a run, when its dated measurement record is written, then it
  holds the footprint by step, the kernel peak, the per-item latency with no filter, with one question and, on the Mac, with
  three, state reuse, the tokenizer rows and every
  failure, and for the Mac the wired pages and every option probability of
  both builds (`@device`).
- **B4.** Given a locked device, a missing kernel record, a watchdog
  timeout, a kill or a cap breach in a configuration, when the run meets it,
  then that configuration stops and is recorded as failed, with no retry
  (`@device`).
- **B5.** Given a record from an app process instead of an extension
  handler process, when the qualification reads it, then it qualifies no
  configuration.
- **B6.** Given a tuple whose tokenizer bytes differ from its manifest
  digest, when the production runtime in the harness's extension handler
  loads it on each floor device, then the load is refused, as task 068
  requires on the device (`@device`).
- **B7.** Given each floor device, when the production runtime in the
  harness's extension handler decides a fixture item from a reused state and
  again from each prompt's first token, then each filter's probabilities
  differ by at most 0.01, as MODEL-05 and task 072 require (`@device`).
- **B8.** Given the floor Mac, when each item's placement is read from task
  069's `cb_eval` probe in cases of their own and the handler's GPU time
  from the other cases, then on the Metal build every weight matrix
  multiplication runs in an `MTL0` buffer and the GPU time rises during each
  item and not while idle, on the CPU reference neither signal appears, and
  no latency, footprint or agreement row comes from a probe case (`@device`).
- **B9.** Given fixture Mac records with a missing GPU-execution signal, a
  Metal p95 with the one filter not lower than the CPU reference's, and a
  probability more than 0.01 from the reference's, one per record, when the
  qualification reads each, then it stops the Mac release for the owner's
  choice, and `contract/profiles.yaml` still names the Metal build.

## Architecture scenarios

- **A1.** Given each value the task wrote into `contract/profiles.yaml`,
  when BUDGET-03 runs, then it cites an existing measurement record, and a
  value without one fails.
- **A2.** Given `contract/profiles.yaml` before and after the task, when the
  caps are compared, then none was raised.

## Seeded deviations

On disposable branches:

- Let a truncated fixture file pass: B1 fails.
- Count an app-process record as qualifying: B5 fails.
- Take the Mac latency rows from the probe cases: B8 fails.
- Qualify a Mac record whose Metal p95 equals the reference's: B9 fails.
- Write `n_ctx` without a citation: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B9, A1, A2 and the deviations above. A required device that stays
unavailable is recorded as unavailable, never as passed.
