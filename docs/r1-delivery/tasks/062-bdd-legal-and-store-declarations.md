---
id: "062-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: []
verifies: "062"
status: Merged
merged_into: "062"
---
# 062-bdd. Gherkin scenarios for 062: Legal and store declarations

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `062` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `062`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
packaged documents, the public policy and the store declarations the merged
task [062](062-legal-and-store-declarations.md) reconciled agree with the
R1 binary's observed privacy behavior and shipped licenses, and that a
missing declaration fails, under the [follow-up protocol](../bdd-follow-ups.md).
The owner's authorized hosting and access to the App Store Connect record
are preconditions; without them the follow-up is blocked.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 062](062-legal-and-store-declarations.md) and the sources its Read
  first lists
- [Documents and store declarations](../../31-privacy-consent-and-legal-notices.md#316-documents-and-store-declarations)

## Behavior scenarios

Every scenario carries `@task-062`; B1 also carries `@REQ-INFORMED-CONSENT`,
and B5 `@REQ-NO-COLLECTION` and `@REQ-FREE`.

- **B1.** Given the release build, when its packaged legal documents are
  compared with the versioned texts in `platform/apple/legal/`, then each
  digest matches the document set the consent record names, and one changed
  byte fails the check (LEGAL-01).
- **B2.** Given the app and extension privacy manifests, when they are
  compared with the required-reason APIs the built code uses, then each such
  API has an approved reason, and a missing reason fails
  `make check-apple-submission` (APP-01).
- **B3.** Given the generated Acknowledgements, when they are compared with
  root `licenses.yaml` and the lock files, then every shipped asset and
  dependency has its license text and notice, and a missing notice fails.
- **B4.** Given the release build, when the privacy-policy URL it carries
  is compared with the URL and the policy version recorded in
  `platform/apple/legal/`, then they match.
- **B5.** Given the observed storage and traffic evidence of task 057, when
  the shipped documents and store declarations are compared with it, then
  they declare no data the developer collects, no account and no purchase.
- **B6.** Given the shipped Terms, Privacy Policy and summary, when they are
  compared with the R1 scope, then they describe local classification and
  user filters as shipped, say that settings and filters stay on each
  device, and claim no iCloud sync, model import, imported sites, export or
  training ([ADR-0063](../../adr/0063-icloud-syncs-only-collected-data.md)).
- **B7.** Given `platform/apple/legal/app-privacy.yaml`, when it is read,
  then it declares no iCloud storage, because R1 syncs nothing.

## Architecture scenarios

- **A1.** Given `platform/apple/legal/app-privacy.yaml` and the privacy
  manifests, when LEGAL-01's release verification runs, then they match the
  collection observed under section 31.1.
- **A2.** Given a fixture diff that changes a file under
  `platform/apple/legal/`, when the protected-path policy check runs on it,
  then it reports the path as protected, so the change waits for a
  maintainer (POL-01).

## Seeded deviations

On disposable branches:

- Package a document that differs from its recorded digest: B1 fails.
- Remove the reason of one required-reason API: B2 fails.
- Drop the capture tokenizer's notice from the Acknowledgements: B3 fails.
- Describe iCloud sync in the summary as a setting the user can turn on:
  B6 fails.
- Declare iCloud storage of synced data in `app-privacy.yaml`: B7 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B7, A1, A2 and the deviations above. The scenarios check agreement between
declarations and observed behavior; they establish no legal conclusion. The
live fetch of the hosted policy and the policy link in the App Store Connect
record are recorded once in the handoff, because a plain scenario reaches
neither service.
