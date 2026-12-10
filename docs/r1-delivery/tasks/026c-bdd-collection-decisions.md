---
id: "026c-bdd"
trail: D
repository: et/unpolar/unpolar
depends_on: []
verifies: "026c"
status: Merged
merged_into: "026c"
---
# 026c-bdd. Gherkin scenarios for 026c: Redaction budget, timeout and storage window

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `026c` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `026c`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [026c](026c-collection-decisions.md) recorded the redaction
budget, the fail-closed timeout, the `redactor` ledger entry and the storage
window as owner decisions that cite their measurements and agree in every
file that uses them, under
the [follow-up protocol](../bdd-follow-ups.md). The task changed documents
and gate values only, so every scenario reads the repository at the commit
under test.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 026c](026c-collection-decisions.md) and the sources its Read first
  lists
- [Redaction contract](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)
  and [ADR-0046](../../adr/0046-redact-handles-and-names.md)
- [Prompt fit](../../33-r1-experiments.md#337-prompt-fit-for-the-storage-window-and-the-filter-limits)

## Behavior scenarios

Every scenario carries `@task-026c`. They only read documents and gate
values, so they carry no REQ tag.

- **B1.** Given section 31.2 step 3, when the redaction budget is read, then
  it is either one value that cites an existing measurement record or the
  statement that redaction leaves the tap path.
- **B2.** Given the budget is a value, when the records it cites are read
  for the floor iPhone, iPad and Mac, then each record ran the data
  detector, the handle pattern and the name tagger together in the handler,
  and each device's recorded p95 per item is within the budget.
- **B3.** Given section 31.2 step 4, when the fail-closed timeout is read,
  then it has one authoritative value, decided with the budget, that each
  floor device's recorded worst single call with all three finders is
  within, or the section moves redaction off the tap path.
- **B4.** Given the capture profile, when `storage_token_limit` and the
  question and answer character limits are read, then all three are
  recorded, and the longest Polish filter of the ADR-0053 character set with
  a state at that limit is within the bound the 33.7 re-run measured, Polish
  being the more costly of the two languages R1 targets.
- **B5.** Given a value the owner has not decided, when it is read, then it
  is marked undecided and carries no placeholder number.
- **B6.** Given the `redactor` entry in `perf/memory-ledger.yaml`, when it
  is read, then it is either marked undecided or a value decided with the
  budget that cites a 33.18 record with all three finders in the handler,
  and its value never comes from the M-2026-11-29 probe, which ran outside
  the handler.

## Architecture scenarios

- **A1.** Given the commit under test, when `make check-fast` runs its
  documentation checks, then no link, anchor or REQ reference is broken.
- **A2.** Given each value the change records, when its citation is
  followed, then it resolves to a record under
  `docs/architecture/measurements/`.
- **A3.** Given each of the three decisions, when the files that use it are
  read (section 31.2, PRIV-01's `redaction_p95_ms_per_item` in
  `perf/budgets.yaml`, the PERF-07 fixtures and the capture profile), then
  they hold the same value, and every other document links to its home
  instead of stating it.

## Seeded deviations

On disposable branches:

- Replace the budget's citation with an uncited number: B1 fails.
- Cite a 33.18 record that timed the data detector alone: B2 fails.
- Set the `redactor` entry from the M-2026-11-29 probe: B6 fails.
- Change the budget in `perf/budgets.yaml` only: A3 fails.
- Set `storage_token_limit` above the bound of section 33.7: B4 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above. The owner's decision identity and
date are recorded on the change, which no step reads; the handoff lists them
as having no observation point in the repository.
