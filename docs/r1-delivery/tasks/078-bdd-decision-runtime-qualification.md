---
id: "078-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["078"]
verifies: "078"
status: Planned
---
# 078-bdd. Gherkin scenarios for 078: Qualifying tier of the decision-runtime spike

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

Every scenario carries `@task-078`; B2 to B4 also carry `@REQ-EFFICIENCY`,
and B7 `@REQ-RUNTIME-PROMPTS`.

- **B1.** Given a missing fixture file, a short row and a truncated file,
  one per run, when `bench/` runs, then each run fails loudly naming the
  defect.
- **B2.** Given the floor iPhone, iPad and Mac, when the protocol runs
  through `BasalRuntime` inside the harness's Safari extension handler, then
  each case runs in a fresh process with three consecutive completions per
  shape (`@device`).
- **B3.** Given a run, when its dated measurement record is written, then it
  holds the footprint by step, the kernel peak, the per-item latency against
  the number of active filters, state reuse, the tokenizer rows and every
  failure (`@device`).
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
- Write `n_ctx` without a citation: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1, A2 and the deviations above. A required device that stays
unavailable is recorded as unavailable, never as passed.
