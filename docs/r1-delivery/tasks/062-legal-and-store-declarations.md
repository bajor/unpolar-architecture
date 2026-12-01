---
id: "062"
trail: H
repository: et/unpolar/unpolar
depends_on: ["061a-bdd"]
status: Planned
---
# 062. Reconcile legal documents and store declarations

**[design choice]** Ship declarations that describe observed R1 behavior and actual assets.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Documents and store declarations](../../31-privacy-consent-and-legal-notices.md#316-documents-and-store-declarations)
- [License obligations](../../14-licensing-strategy.md)
- [APP-01 and LEGAL-01](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Compare completed behavior, storage/traffic evidence and dependency inventory
   with the versioned agreement, Terms, Privacy Policy and generated acknowledgments.
2. Verify packaged document digests, required-reason API declarations, app/extension
   privacy manifests, age-rating answers and the current App Privacy record.
3. Use the Privacy Policy page of the project website (task
   [061a](061a-project-website.md)) as the required public privacy-policy URL.
   Keep publishing/access needs explicit and outside app data flow.
4. Describe R1's local classification, user filters, model import and imported
   sites as shipped ([ADR-0034](../../adr/0034-inference-ships-in-r1.md)), and
   iCloud sync, on by default, as shipped ([ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)), including the
   iCloud storage in the App Privacy record; remove any claim that R1 exports
   or trains. Keep existing owner
   decisions about legal review explicit, not claimed legal assurance.

## Verification and evidence

Run the maintained submission/privacy checks against actual build resources and
observed behavior. A missing notice, digest, API reason or supporting evidence
must fail. Verify no developer data collection, account or purchase is introduced.

## Stop conditions

Do not guess legal identity/contact fields, create a new service/account or change
store answers without the authorized owner. Missing required declarations block release.

## Acceptance

Actual packaged documents, public policy access and store declarations agree with
the R1 binary's measured privacy behavior and shipped dependency licenses.
