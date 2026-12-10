---
id: "005-bdd"
trail: A
repository: et/unpolar/unpolar
depends_on: []
verifies: "005"
status: Merged
merged_into: "005"
---
# 005-bdd. Gherkin scenarios for 005: Capture contract and architecture approval

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `005` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `005`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [005](005-capture-contract-approval.md) left an R1 capture
contract with no conflicting rules, no capture-time hashing and a clear line
between decided behavior and measurements still due, under the
[follow-up protocol](../bdd-follow-ups.md). The task changed documents only,
so every scenario reads `docs/architecture/` at the commit under test.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 005](005-capture-contract-approval.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-005`.

- **B1.** Given the capture contract, when its replay-integrity comparison is
  read, then it names a permitted comparison method, and no capture-time step
  computes a content hash under any name.
- **B2.** Given the capture steps, when their order is read, then extraction
  bounds, redaction, token cutting and durable encoding come in that order,
  each with one owner.
- **B3.** Given the capture profile, when its identity is read, then it names
  no model, so a model change leaves the profile identity unchanged.
- **B4.** Given each capture value the contract names, when it is looked up,
  then it is either a decided value with its measurement citation or marked
  as a measurement still due from task 023 or tasks 027 to 029.
- **B5.** Given the R1 statuses and notices, when they are compared with the
  release matrix of section 25.4, then none claims a capability the matrix
  does not give R1.

## Architecture scenarios

- **A1.** Given each capture rule, when it is looked up, then one section
  states it and the others link to that section.
- **A2.** Given the commit under test, when `make check-fast` runs its
  documentation checks, then no link, anchor or REQ reference is broken.

## Seeded deviations

On disposable branches:

- Add a capture-time digest of the item text to the contract: B1 fails.
- Put token cutting before redaction: B2 fails.
- Record a task 029 value as decided without its citation: B4 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1, A2 and the deviations above. The owner's architecture approval is
recorded on the change, not in the repository, so the handoff links it
instead of a scenario. Whether every remaining semantic conflict was
reported is judgment, listed in the handoff as having no observation point.
