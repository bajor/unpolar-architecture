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

- **B1.** Given a clean installation on each floor device whose Safari
  already runs the extension and allows it on the sites the guide uses,
  when a fresh session follows every other step of the guide in order, then
  every journey it documents, from the agreement through site choice,
  filters, models, imported sites and iCloud sync with the configuration
  history to withdrawal, reaches the result the guide states, with no
  missing step (`@agent`, `@device`).
- **B2.** Given the guide, when it is searched for export, training and
  anonymity, then every mention of the first two is labeled unsupported in
  R1, and redaction is never called anonymization.
- **B3.** Given the `verify-unpolar` skill, when a fresh session runs it for
  each module, then each section uses an explicit destination, synthetic
  fixtures and its reset procedure, and observes the result it states
  (`@agent`).
- **B4.** Given the examples in the guide and in the runbook, when they are
  scanned, then they hold no private account, identifier or user text.
- **B5.** Given the guide, when its site-choice steps are read, then they say
  that every supported site, including one an update adds or the user
  imports, is on until the user turns it off, and reads nothing until Safari
  allows it.
- **B6.** Given the guide, when its filter steps are read, then they describe
  one filter for each domain, a question with 2 to 5 answers the user edits,
  one or several of which hide an item, and a new filter for a domain that
  replaces the old one only after the user confirms.
- **B7.** Given the guide, when its sync steps are read, then they say that
  sync is on by default after the agreement and is turned off in Settings,
  that the agreement and Safari's website access stay on each device, and
  how to restore an earlier configuration and delete the configuration
  with its history.

## Architecture scenarios

- **A1.** Given a change that edits `verify-unpolar` together with a product
  file, when SKL-02 runs, then it fails naming the skill, because the
  runbook skill changes only in skill-only changes.
- **A2.** Given the commit under test, when the documentation checks run, then
  the guide and the runbook have no broken link or anchor.

## Seeded deviations

On disposable branches:

- Remove the guide's step that writes a site's first filter: B1 fails.
- Describe redaction as anonymization in the guide: B2 fails.
- Add a real account name to an example: B4 fails.
- Tell the reader to turn each site on before use: B5 fails.
- Describe two filters for one domain: B6 fails.
- Say that the agreement syncs to the user's other devices: B7 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1, A2 and the deviations above. The guide's Safari enablement and
website-access steps are the one-time manual device-lab step that no
automation can perform
([section 29.7](../../29-device-performance.md#297-metrics-and-benchmarks)),
so a person, as task 061's independent actor, follows them by hand from a
clean installation, and the handoff records the result once.
