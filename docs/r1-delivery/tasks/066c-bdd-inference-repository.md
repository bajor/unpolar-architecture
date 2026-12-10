---
id: "066c-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: []
verifies: "066c"
status: Merged
merged_into: "066c"
---
# 066c-bdd. Gherkin scenarios for 066c: Inference repository and its pipeline

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `066c` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `066c`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [066c](066c-inference-repository.md) created an inference
repository whose gates hold from the first merge, which depends on neither
the product nor the training repository, and which can tag a contract
version on its own, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md), especially
  [where scenarios live](../bdd-follow-ups.md#where-scenarios-live-and-which-runner-runs-them)
- [Task 066c](066c-inference-repository.md) and the sources its Read first
  lists

## Runner

This is the first follow-up in `et/unpolar/unpolar-inference`. Before writing
scenarios, qualify a maintained Gherkin runner for this repository the way
task P08 step 1 did: record its license and the maintainer's dependency
approval, and add `make check-scenarios`, with P08's failure rules, to this
repository's hooks and build. The product checks this repository's `@task-`
tags at the revision it pins (BDD-01). Later follow-ups in this repository
reuse it.

## Behavior scenarios

Every scenario carries `@task-066c`.

- **B1.** Given a staged comment and a 1,001-line file, when the pre-commit
  hook runs, then CMT-01 and SIZE-01 refuse the commit naming each file.
- **B2.** Given a `Date()` call added to `DecisionContract`, and in a
  separate fixture to `ModelAdmission`, when `make check-fast` runs, then
  PURE-01 fails naming the file and the call.
- **B3.** Given a committed model weight file, when the hygiene check runs,
  then HYG-01 fails naming the file.
- **B4.** Given the package at the commit under test, when it is built, then it
  provides the `DecisionContract`, `ModelAdmission`, `BasalRuntime` and
  `ModelPreparation` targets and the `decisions` executable.
- **B5.** Given a fixture history in which a merge to `main` raises
  `contract/VERSION`, when the pipeline's tagging step runs on it, then it
  tags a MAJOR version with no step that waits for an app release; given a
  docs-only merge that touches no shipped path, then it tags nothing
  (reconciled with task 078b's MINOR release on shipped-path merges,
  [ADR-0064](../../adr/0064-architecture-review-hardening.md)).

## Architecture scenarios

- **A1.** Given the package manifest and its lock file, when the
  dependencies are listed, then neither the product nor the training
  repository is among them
  ([ADR-0037](../../adr/0037-inference-repository.md)).
- **A2.** Given a violation of each stage-I gate and each gate section 20.8
  says holds there, existing at the commit under test, when the pre-commit
  hook and `make check` run on it, then each fails naming the gate and file
  in the hook or target that runs it.
- **A3.** Given the repository root, when OSS-01 and LIC-01 run over it,
  then `LICENSE` is Apache-2.0 and the register they read is this
  repository's own `licenses.yaml` (REQ-OPEN-SOURCE).
- **A4.** Given a device-lab step of this repository and a product device
  step that target the same floor device, when both start at once, then the
  second waits until the first releases that device's lock (`@device`).

## Seeded deviations

On disposable branches:

- Remove `DecisionContract` from PURE-01's scope: B2 fails.
- Tag on every merge to `main`: B5 fails.
- Add a dependency on `et/unpolar/unpolar` to the package manifest: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A4 and the deviations above, and the runner's qualification is
recorded with its license and approval.
