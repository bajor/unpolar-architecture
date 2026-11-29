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
persistence boundary, and that every error path returns metadata only, under
the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 027](027-native-redaction.md) and the sources its Read first lists

## Behavior scenarios

Every scenario carries `@task-027`; B1 to B4 also carry `@REQ-PII-REDACTION`.
B1 to B5 drive the redactor's public API.

- **B1.** Given English and Polish synthetic text with one match of each
  approved detector class, when the redactor runs, then the `RedactedText`
  it returns holds that class's placeholder for each match, and redacting it
  again changes nothing.
- **B2.** Given the detector fails for the next item, when the redactor
  runs, then it returns the metadata-only outcome, and no log or error
  description holds the original text.
- **B3.** Given an injected clock that passes the redaction deadline, when
  the redactor runs, then it returns the same metadata-only outcome as in B2.
- **B4.** Given text whose redacted output still matches the detector, when
  the redactor runs, then it returns the metadata-only outcome, never text
  that holds the match.
- **B5.** Given a synthetic handle, a person's name and a numeric identifier
  that no approved detector class covers, when the redactor runs, then the
  `RedactedText` it returns holds them unchanged, because no handle, name or
  identifier rule exists.
- **B6.** Given a fixture that logs a value of each sensitive type, when it
  is compiled, then the build fails, because the types have no printable
  description (PRIV-03).

## Architecture scenarios

- **A1.** Given the commit under test, when DEP-01 and PURE-01 run, then only
  the `feedback-collection` adapter calls `NSDataDetector`, and its Domain and
  Application targets import no platform API.
- **A2.** Given a fixture source file that encodes raw extracted text for
  persistence, when it is compiled, then the build fails, because only the
  redactor constructs the storable-text type (TYPE-01).
- **A3.** Given redaction of a fixture corpus, when the redactor's network
  traffic is observed, then it makes no request (REQ-NO-COLLECTION).

## Seeded deviations

On disposable branches:

- Return the raw text when the detector fails: B2 fails.
- Skip the rescan of redacted output: B4 fails.
- Give the raw-text type a persistence encoding: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above. Capture into the store arrives with
task 034, so 034-bdd B3 checks the stored row of a failed redaction.
