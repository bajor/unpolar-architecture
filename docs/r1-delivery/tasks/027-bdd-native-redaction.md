---
id: "027-bdd"
trail: D
repository: et/unpolar/unpolar
depends_on: ["027"]
verifies: "027"
status: Planned
---
# 027-bdd. Gherkin scenarios for 027: Native redaction

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [027](027-native-redaction.md) redacts selected text before any
persistence boundary, and that every error path stores metadata only, under
the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 027](027-native-redaction.md) and the sources its Read first lists

## Behavior scenarios

Every scenario carries `@task-027`; B1 to B4 also carry `@REQ-PII-REDACTION`.

- **B1.** Given English and Polish synthetic text with one match of each
  approved detector class, when the item is marked, then the stored text
  holds that class's placeholder for each match, and redacting it again
  changes nothing.
- **B2.** Given the detector fails for the next item, when the item is
  marked, then the store holds one metadata-only row, and no store file, log
  or error description holds the original text.
- **B3.** Given an injected clock that passes the redaction deadline, when the
  item is marked, then the outcome is the same metadata-only capture as in B2.
- **B4.** Given text whose redacted output still matches the detector, when
  the rescan runs, then the item is stored metadata-only, never with the
  match.
- **B5.** Given a synthetic handle, a person's name and a numeric identifier
  that no approved detector class covers, when the item is marked, then they
  are stored unchanged, because no handle, name or identifier rule exists.
- **B6.** Given a value of a sensitive type, when its debug and logging
  descriptions are printed, then neither shows the text.

## Architecture scenarios

- **A1.** Given the merge commit, when DEP-01 and PURE-01 run, then only the
  `feedback-collection` adapter calls `NSDataDetector`, and its Domain and
  Application targets import no platform API.
- **A2.** Given a fixture source file that encodes raw extracted text for
  persistence, when it is compiled, then the build fails, because only the
  redactor constructs the storable-text type (TYPE-01).
- **A3.** Given redaction of a fixture corpus, when the redactor's network
  traffic is observed, then it makes no request (REQ-NO-COLLECTION).

## Seeded deviations

On disposable branches:

- Store the raw text when the detector fails: B2 fails.
- Skip the rescan of redacted output: B4 fails.
- Give the raw-text type a persistence encoding: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above.
