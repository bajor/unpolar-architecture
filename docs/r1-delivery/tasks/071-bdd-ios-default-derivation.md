---
id: "071-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: []
verifies: "071"
status: Merged
merged_into: "071"
---
# 071-bdd. Gherkin scenarios for 071: iOS default and its divergence

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `071` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `071`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [071](071-ios-default-derivation.md) derives `pico-t`
reproducibly from published weights with a derivation record, and ships
both MODEL-05 numbers with it without presenting the corpus divergence as
within tolerance, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 071](071-ios-default-derivation.md) and the sources its Read first
  lists

## Behavior scenarios

Every scenario carries `@task-071`; B1 to B3 also carry `@REQ-ONE-TRAINING`.

- **B1.** Given the tiny fixture model, when `decisions derive` runs
  twice on it, then both runs write the same artifact digest, trimmed
  tokenizer and derivation record.
- **B2.** Given the tiny fixture model and its tokenizer, when `derive`
  trims it, then the kept tokens, kept merges and cut-off are the ones the
  rule of section 8.10 gives for that tokenizer, and the derivation record
  names each.
- **B3.** Given the tiny fixture model and the trim B1 derives from it, fed
  the identical token pieces, when the pinned `decisions check` runs
  MODEL-05, then their probabilities differ by at most 0.01.
- **B4.** Given the fixture corpus as the tiny fixture model and its trim
  each tokenize it, when the same check reports the divergence, then the
  number ships with the artifact as a report for the owner's decision and is
  never labeled within tolerance.
- **B5.** Given the exact tuple of that trim, when TOK-01 runs through the
  pinned `decisions check`, then the trimmed tokenizer's IDs agree between
  Swift and Python, and every option code is one token of it.

## Architecture scenarios

- **A1.** Given the derivation record, when its lineage is read, then it
  names stock pico as the parent with the recipe and record digests and no
  training dataset (MODEL-04, REQ-BASAL-MODELS).
- **A2.** Given a fixture that passes a gold-answer field to the
  `DerivationRun` input type, when the type check runs, then it fails, so
  nothing is trained here (MODEL-04).

## Seeded deviations

On disposable branches:

- Keep one token more than the rule of section 8.10 allows: B2 fails.
- Label the corpus divergence as within tolerance: B4 fails.
- Add a gold-answer field to `DerivationRun`: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1, A2 and the deviations above. Deriving `pico-t` itself needs the
published stock pico weights, which a plain scenario does not fetch, so its
match with the measured reference of 40,000 tokens, 39,433 merges and
575,619,136 bytes **[measured, M-2026-11-24]** is recorded once in the
handoff, with its two MODEL-05 numbers and its TOK-01 result beside that
reference.
