---
id: "001-bdd"
trail: A
repository: et/unpolar/unpolar
depends_on: ["001"]
verifies: "001"
status: Planned
---
# 001-bdd. Gherkin scenarios for 001: R1 delivery contract

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [001](001-r1-delivery-contract.md) left one R1 contract in which
every obligation has an owner, an acceptance case, a gate and a task, and
which lets no partial build count as R1, under the
[follow-up protocol](../bdd-follow-ups.md). The task changed documents only,
so every scenario reads `docs/architecture/` at the commit under test.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 001](001-r1-delivery-contract.md) and the sources its Read first lists

## Behavior scenarios

Every scenario carries `@task-001`.

- **B1.** Given the R1 portions of the release matrix in section 25.4, when
  each is looked up in the contract, then it names an owning module, an
  observable acceptance case, a catalog gate and a task card that exists.
- **B2.** Given the contract, when its REQ IDs are compared with the docs/02
  table, then each is defined there and none is defined again in the
  contract.
- **B3.** Given the contract's list of bootstrap checks, when each is looked
  up, then it states whether it needs a real target or a physical canary, and
  the card that introduces it precedes, through `depends_on`, every card that
  consumes it.
- **B4.** Given an export or training portion, when it is looked up in the
  contract, then it maps to no R1 task and no R1 gate case.
- **B5.** Given the obligations of group I, when they are looked up, then
  they are listed apart from the collection obligations and name only the
  scheduled prebuilt defaults and validated imports as model assets.
- **B6.** Given a sync portion, when it is looked up in the contract, then
  it maps to the `device-sync` scope of group K and its gate cases, and no
  export case of PAIR-01, VIEW-01, PRIV-03 or SEC-01 is mapped to R1
  ([ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)).

## Architecture scenarios

- **A1.** Given the commit under test, when `make check-fast` runs its
  documentation checks, then no link, anchor or REQ reference is broken.
- **A2.** Given each gate the contract names, when it is looked up in the
  catalog of section 20.3, then it exists there with a command and a stage.

## Seeded deviations

On disposable branches:

- Remove the gate from one R1 portion: B1 fails.
- Map an export portion to an R1 task: B4 fails.
- Map the configuration history to `training-export`: B6 fails.
- Name a gate the catalog lacks: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1, A2 and the deviations above. Parts of the contract no step can read
mechanically, such as the reasoning behind a decision, are listed in the
handoff as having no observation point.
