---
id: "027"
trail: D
repository: et/unpolar/unpolar
depends_on: ["026b"]
status: Planned
---
# 027. Implement native redaction and the storable-text type

**[design choice]** Redact selected text before any persistence boundary.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Redaction contract](../../31-privacy-consent-and-legal-notices.md#312-redaction-on-the-device-before-storage)
- [PRIV-01](../../20-enforcement.md#203-gate-catalog)
- [Feature ownership](../../04-component-architecture.md#ownership-and-volatility)

## Deliver

1. Implement the specified reusable `NSDataDetector` adapter under feedback-collection
   and the native replacement pipeline for the approved detector classes only.
2. Make raw text non-persistable; only the redactor constructs the restricted
   storable text. Sensitive types have no accidental logging/debug descriptions.
3. Rescan output and handle matches, detector error and deadline failure as explicit
   metadata-only capture. Bound work without unbounded workers or extension timers.

## Verification and evidence

Use focused English/Polish fixtures for each detector class, placeholders and
idempotence; report actual per-class coverage without claiming anonymity. Inject
errors/deadlines deterministically. Compile a negative raw-persistence fixture and
measure native performance separately through task 026's harness.

## Stop conditions

Do not add handle/name/ID regexes, a classifier, an external service or a new
agreement. Failed redaction never falls back to storing raw text.

## Acceptance

Only approved redacted text or explicit metadata-only content can reach the store
contract, and error paths cannot persist or log the original text.
