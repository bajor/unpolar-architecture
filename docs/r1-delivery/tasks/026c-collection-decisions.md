---
id: "026c"
trail: A
repository: et/unpolar/unpolar-architecture
depends_on: ["005"]
status: Planned
---
# 026c. Confirm R1 storage bounds and EN/PL starter filter defaults

**[design choice; amended 2026-12-10 by ADR-0067]** Confirm or tune the
locked R1 character/byte storage bounds (`storage_char_limit: 1200`,
`item_text_byte_cap: 2400`) and the EN/PL starter filter templates
([section 30.7](../../30-inference-placement.md#307-fitness-for-the-task)) in
`et/unpolar/unpolar-architecture` before `008` syncs `architecture.lock.json`
into the product repository. Redaction budget and fail-closed timeout are
deferred to R2+ Premium collection.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Redaction contract](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)
- [Capture window](../../09-data-architecture.md#capture-window)
- [Prompt fit](../../33-r1-experiments.md#337-prompt-fit-for-the-storage-window-and-the-filter-limits)
  and [the measured run](../../33-r1-experiments.md#3319-the-run-of-2026-11-26)
- [PRIV-01, PERF-07, BUDGET-04 and DEC-02](../../20-enforcement.md#203-gate-catalog)

## Deliver

**[2026-12-06, amended 2026-12-09 by ADR-0064 and 2026-12-10 by ADR-0067]**
Steps 1 and 2 belong strictly to R2+ Premium redaction
([ADR-0055](../../adr/0055-inference-only-until-dss-2027.md),
[ADR-0058](../../adr/0058-premium-collection-and-training.md)); in R1 this
card confirms or tunes the locked model-independent state/storage window
(`storage_char_limit: 1200`, `item_text_byte_cap: 2400`) and filter/starter
library defaults against [M-2026-12-09](../../measurements/2026-12-09-review-measurements/index.md),
paired with `PromptFitPort` validation at filter save
([section 30.5](../../30-inference-placement.md#305-filters-at-inference) item 2).

1. Confirm or tune the locked `docs/specs/budgets.example.yaml` bounds
   (`storage_char_limit: 1200` Unicode scalar characters with
   `item_text_byte_cap: 2400` UTF-8 bytes at scalar boundaries, citing
   `M-2026-12-09`: 901/1,024 `pico-t` tokens on the worst-case 5-answer
   Polish filter) and question/answer character limits from the corrected
   `33.7` real Polish diacritics run, keeping `PromptFitPort` exact
   validation at filter save and sustained latency headroom under `5,000 ms`.
2. Confirm or tune the three editable EN/PL starter filter templates in
   [section 30.7](../../30-inference-placement.md#307-fitness-for-the-task)
   so card `074` receives canonical wording, answer choices, default dim
   switches, and initial `0.80` thresholds directly from
   `architecture.lock.json` (synced by task `008`).

## Verification and evidence

Run `verify-unpolar-architecture` (`links`, `specs`, `dag`, `r1-walls`). Every
recorded value carries its measurement citation and owner approval in
`et/unpolar/unpolar-architecture`.

## Stop conditions

Do not invent a number, run a new device measurement, or raise a cap without
measurement evidence (`M-2026-12-09`). Redaction queue bounds and fail-closed
timeouts belong to R2 (`027` / `33.18`) and never block R1.

## Acceptance

For R1, `docs/specs/budgets.example.yaml`, `docs/specs/secure-delivery.schema.json`,
[section 09](../../09-data-architecture.md#capture-window), and
[section 30.7](../../30-inference-placement.md#307-fitness-for-the-task) carry
locked, coherent `storage_char_limit: 1200`, `item_text_byte_cap: 2400`, filter
character limits, and EN/PL starter library templates ready for `008` to sync
via `architecture.lock.json`.
