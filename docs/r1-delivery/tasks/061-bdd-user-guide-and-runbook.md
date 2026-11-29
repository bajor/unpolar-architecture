---
id: "061-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: ["061"]
verifies: "061"
status: Planned
---
# 061-bdd. Gherkin scenarios for 061: User guide and verification runbook

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that a
reader can reproduce the shipped R1 controls from the guide the merged task
[061](061-user-guide-and-runbook.md) finished, without hidden setup, and
that the guide and the `verify-unpolar` runbook claim nothing R1 does not
ship, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 061](061-user-guide-and-runbook.md) and the sources its Read first
  lists
- [Local verification skill](../../23-feature-maps-and-formal-verification.md#232-local-verification-skill)

## Behavior scenarios

Every scenario carries `@task-061`.

- **B1.** Given a clean installation on each floor device, when a fresh
  session follows the guide step by step, then every journey it documents,
  from the agreement through filters, models and imported sites to
  withdrawal, reaches the result the guide states, with no missing step
  (`@agent`, `@device`).
- **B2.** Given the guide, when it is searched for sync, export, training
  and anonymity, then every mention of the first three is labeled
  unsupported in R1, and redaction is never called anonymization.
- **B3.** Given the `verify-unpolar` skill, when a fresh session runs it for
  each module, then each section uses an explicit destination, synthetic
  fixtures and its reset procedure, and observes the result it states
  (`@agent`).
- **B4.** Given the examples in the guide and in the runbook, when they are
  scanned, then they hold no private account, identifier or user text.

## Architecture scenarios

- **A1.** Given a change that edits `verify-unpolar` together with a product
  file, when SKL-02 runs, then it fails naming the skill, because the
  runbook skill changes only in skill-only changes.
- **A2.** Given the merge commit, when the documentation checks run, then
  the guide and the runbook have no broken link or anchor.

## Seeded deviations

On disposable branches:

- Remove the step that grants Safari access from the guide: B1 fails.
- Describe redaction as anonymization in the guide: B2 fails.
- Add a real account name to an example: B4 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B4, A1, A2 and the deviations above.
