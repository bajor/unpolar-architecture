---
id: "062a"
trail: H
repository: et/unpolar/unpolar
depends_on: ["062"]
status: Planned
---
# 062a. Prepare App Store metadata, localized screenshots and App Review Notes

**[design choice]** App Review evaluates an on-device Safari Web Extension with
a 576–812 MB bundled model and zero default filters; clear metadata, localized
EN/PL listings and step-by-step App Review Notes prevent avoidable Guideline
2.1 and 4.2 rejections.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Task 062](062-legal-and-store-declarations.md) and [task 065](065-authorized-release.md)
- [Supported languages](../../adr/0053-english-and-polish-filters.md)
- [Legal and store declarations](../../31-privacy-consent-and-legal-notices.md#316-documents-and-store-declarations)

## Deliver

1. Author versioned App Store Connect metadata in English and Polish under
   `platform/apple/shared/store/`: app name, subtitle, description, keywords, support
   URL, privacy policy URL (from task 061a) and R1 release notes, matching the
   shipped R1 inference-only scope (zero mention of collection, iCloud sync,
   model import, training or Premium).
2. Capture and commit deterministic App Store screenshots (light and dark,
   English and Polish) for required iPhone, iPad and macOS display sizes using
   synthetic fixtures only (zero real third-party posts or handles).
3. Write concise **App Review Notes** covering:
   - offline verification **first** via the in-app `"Try it"` screen (zero
     account, zero network, deterministic synthetic text), followed by exact
     steps to accept the agreement, enable the Safari extension on iOS,
     iPadOS and macOS, grant access to `x.com` / `instagram.com`, add a starter
     filter, and verify dimming and reveal in live Safari using the reviewer's
     own X/Instagram session while **unpolar itself requires no login,
     sign-in, or account** (`REQ-FREE`, `REQ-NO-COLLECTION`);
   - plain explanation of the ~576 MB (iOS/iPadOS) and ~812 MB (macOS) bundled
     on-device open-weights model (`basal-omni-pico` / `pico-t`, Apache-2.0)
     and why inference runs strictly offline with zero network calls;
   - note that no iCloud, analytics, tracking or in-app purchases exist in R1.

## Verification and evidence

Native check (`@task-062a`, `@REQ-INFORMED-CONSENT`, `@REQ-FREE`,
`@REQ-NO-COLLECTION`) verifies that store metadata and review notes match the
shipped R1 scope, link the live Privacy Policy URL from task 061a, contain zero
forbidden R2/Premium claims and use only synthetic screenshot fixtures.

## Stop conditions

Do not submit to App Store Connect in this task (task 065 owns authorized
submission). Do not include real social-media screenshots or user handles.

## Acceptance

Localized EN/PL App Store metadata, synthetic screenshots and complete App
Review Notes are reviewed and ready for task 063's sealed release candidate.
