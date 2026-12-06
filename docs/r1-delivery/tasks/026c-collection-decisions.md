---
id: "026c"
trail: D
repository: et/unpolar/unpolar
depends_on: ["026a-bdd"]
status: Planned
---
# 026c. Decide the redaction budget, the fail-closed timeout and the storage window

**[design choice]** Three measured collection numbers wait on the owner; record
the decisions before any collection code encodes a placeholder.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Redaction contract](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)
- [Capture window](../../09-data-architecture.md#capture-window)
- [Prompt fit](../../33-r1-experiments.md#337-prompt-fit-for-the-storage-window-and-the-filter-limits)
  and [the measured run](../../33-r1-experiments.md#3319-the-run-of-2026-11-26)
- [PRIV-01, PERF-07, BUDGET-04 and DEC-02](../../20-enforcement.md#203-gate-catalog)

## Deliver

**[2026-12-06]** Steps 1 and 2 wait with redaction ([ADR-0055](../../adr/0055-inference-only-until-dss-2027.md)); in R1 this card
delivers step 3, where the storage window is the state window that
`DecisionKit` cuts with the active model's own tokenizer, so
`storage_token_limit` is counted in that model's tokens
([section 30.5](../../30-inference-placement.md#305-filters-at-inference) item 2).

1. Record the owner's redaction p95 budget in section 31.2 step 3, replacing
   the failed 1 ms: the measured p95 per 2,000-character item is 8.24 ms on
   the floor iPhone the budget names, 2.3 to 10.4 ms on the floor iPad and
   2.0 to 9.1 ms on the floor Mac, with a 22.75 ms worst single call
   **[measured, M-2026-11-26, M-2026-11-27]**. Those runs timed the data
   detector alone, so decide on the 33.18 re-run that adds the handle pattern
   and the name tagger ([ADR-0046](../../adr/0046-redact-handles-and-names.md)).
   **[user requirement, 2026-12-06]** The owner chose to move redaction off
   the tap path: a background queue redacts and only redacted text is
   written (ADR-0046, amendment of 2026-12-06), so record the queue's bound
   instead of a tap budget.
   Set the `redactor` ledger entry with it: its 1 MB was sized for the data
   detector, and a floor Mac probe process grew by 1.5 to 2.1 MB with the
   name tagger **[measured outside the handler, M-2026-11-29; not a ledger
   value]**. Update PRIV-01's budget value and the PERF-07 fixtures to the
   decision.
2. Give the fail-closed timeout of section 31.2 step 4 an authoritative value,
   decided together with the budget. Today only the measurement harness's
   20 ms exists, and the 22.75 ms worst first call exceeds it, so a cold
   first tap can store a mark without text.
3. Record the owner's `storage_token_limit` and the question and answer
   character limits for the capture profile within the measured bound for
   Polish, the more costly of the two languages R1 targets: 192 pico tokens
   at ten answers per filter, and the larger pair the 33.7 re-run at five
   answers measures (33.7,
   [30.5](../../30-inference-placement.md#305-filters-at-inference) item 9).
   The counting rule is decided: characters of the English and Polish filter
   character set ([ADR-0053](../../adr/0053-english-and-polish-filters.md)).
   The chosen window must keep DEC-02 satisfiable.

## Verification and evidence

Every recorded value carries its measurement citation and its gate update in
the same change. Run all architecture documentation checks. Record the owner's
decision identity and date on the change.

## Stop conditions

Do not invent a number, run a new measurement or raise a cap to make a value
fit. A value the owner has not decided stays undecided and blocks task 027.
Until the 33.18 re-run with all three finders exists, the redaction budget,
the timeout and the `redactor` entry stay undecided.

## Acceptance

Section 31.2 names the background queue's bound, a timeout and a
`redactor` entry that the floor devices meet with all three finders; the capture profile's storage-token
limit and counting rule are recorded and DEC-02 can accept them; tasks 027 and
029 implement decided values, not placeholders.
