---
id: "057-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: ["057"]
verifies: "057"
status: Planned
---
# 057-bdd. Gherkin scenarios for 057: Storage and privacy audit

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
R1 storage, diagnostics and traffic the merged task
[057](057-storage-and-privacy-audit.md) audited stay inside the protected
boundary of the user's devices and, while sync is on, their private CloudKit
database, so that the audit repeats on every later candidate instead of
standing as a one-time report, under the
[follow-up protocol](../bdd-follow-ups.md). Every scenario uses recognizable
synthetic text.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 057](057-storage-and-privacy-audit.md) and the sources its Read
  first lists
- [Persistence and egress policy](../../09-data-architecture.md#persistence-and-egress-policy)

## Behavior scenarios

Every scenario carries `@task-057`; B1 to B3, B7 and B8 also carry
`@REQ-SENSITIVE-BY-DEFAULT`, B4 and B5 `@REQ-NO-COLLECTION`, and B6
`@REQ-PII-REDACTION` and `@REQ-MINUS-UNDO`.

- **B1.** Given synthetic items marked with their OK samples and then
  removed, a filter written and tried with "Try it", and an imported site
  document, when every file the app and the extension write is listed,
  including database sidecars, temporary paths, logs and diagnostic
  attachments, then each sensitive file is in the App Group container with
  backup exclusion and, on iOS and iPadOS, protection `complete`
  (`@device`).
- **B2.** Given a model import, preparation, activation and rollback, when
  the same files are listed, then the prepared artifacts, their stamps, the
  in-flight marker and the model choice follow the rule of B1 (`@device`).
- **B3.** Given protected storage that is locked or unavailable, when the
  user marks an item and when a store write fails, then nothing is written
  to a fallback location, and no crash report or error description holds
  selected or candidate text, a filter question or a probability
  (`@device`).
- **B4.** Given iCloud sync turned off, and the agreement, settings, data
  listing, statistics, removal and filter-editor actions, when
  product-originated traffic is observed apart from the website's own
  loading, then the product sends no request and reaches no CloudKit
  endpoint (`@device`).
- **B5.** Given iCloud sync turned off and a model import the user starts
  from a URL, when traffic is observed, then that download is the only
  product-originated request, and it meets SEC-02's transit rules.
- **B6.** Given every file B1 lists, when the files are scanned for the
  unredacted fixture values and for the text of unmarked items other than
  the OK samples, then none holds them (`@device`).
- **B7.** Given iCloud sync on, with captures, a removal and a configuration
  edit synced, when the same files are listed, then the sync change state,
  its outbox and the stored configuration follow the rule of B1
  (`@device`).
- **B8.** Given iCloud sync on and the actions of B4, when product-originated
  traffic is observed, then it reaches only the user's private CloudKit
  database (SEC-01, `@device`).

## Architecture scenarios

- **A1.** Given the traces, logs and reports these scenarios produce, when
  they are scanned for the synthetic text and fixture identifiers, then
  none holds them, so no evidence uploaded to CI or Entire carries user
  text.
- **A2.** Given the built app and extension, when SEC-02's archive
  inspection runs, then it finds no App Transport Security exception that
  weakens transport security.

## Seeded deviations

On disposable branches:

- Write a capture's temporary file to the app's private container: B1 fails.
- Put the filter question in an error description: B3 fails.
- Send a request when the statistics screen opens: B4 fails.
- Write the sync outbox to the app's private container: B7 fails.
- Send synced records to an endpoint other than the private database: B8
  fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B8, A1, A2 and the deviations above. The handoff cites 083-bdd A3 and 084-bdd
A2, which read the sensitive fields as encrypted values in the CloudKit
fake. Observations that no tool on a required platform can make, such as a
full backup-exclusion experiment, are listed in the handoff as having no
observation point.
