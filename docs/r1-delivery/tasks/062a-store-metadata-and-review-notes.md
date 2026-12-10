---
id: "062a"
trail: H
repository: et/unpolar/unpolar
depends_on: ["062"]
owner_gate: true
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
   URL, localized privacy policy URLs (English `/` from task `061a`/`061b` for
   EN metadata; Polish `/pl/` from task `061d` for PL metadata) and R1 release
   notes, matching the shipped R1 inference-only scope (zero mention of
   collection, iCloud sync, model import, training or Premium), plus EU DSA
   trader/non-trader status reference from `062`.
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
   - **Guideline 5.2.2 rationale** explaining why client-side Safari Web
     Extension DOM dimming is strictly a user-configured reading-accessibility
     filter (user-initiated, per-site explicit Safari permission, strictly
     reversible via Reveal, zero scraping, zero remote servers, zero ad-bypass,
     and zero credential reading);
   - **X/Instagram login-wall contingency**: include an owner-recorded unlisted
     walkthrough/live-demo video link showing Safari dimming/reveal on X and
     Instagram in case the App Review team lacks or declines to sign into a
     personal X/Instagram account (since X blocks logged-out feeds);
   - note that no iCloud, analytics, tracking or in-app purchases exist in R1.

## Verification and evidence

Native check (`@task-062a`, `@REQ-INFORMED-CONSENT`, `@REQ-FREE`,
`@REQ-NO-COLLECTION`) verifies that store metadata and review notes match the
shipped R1 scope, link the live EN (`/`, task `061a`/`061b`) and PL (`/pl/`,
task `061d`) Privacy Policy URLs, contain zero
forbidden R2/Premium claims and use only synthetic screenshot fixtures:
- **B1.** Given EN/PL App Store Connect metadata under `platform/apple/shared/store/`,
  when scanned, then EN metadata links `/` (`061a`/`061b`), PL metadata links
  `/pl/` (`061d`), and neither mentions collection, iCloud sync, model import,
  training, or Premium.
- **B2.** Given committed light/dark EN/PL screenshots, when inspected, then
  only synthetic fixtures appear with zero real user handles or third-party posts.
- **B3.** Given App Review Notes, when checked, then they document offline
  `"Try it"` verification first, Safari setup, bundled ~576/812 MB open-weights
  explanation, Guideline 5.2.2 user-controlled accessibility/dimming rationale,
  the login-wall walkthrough video contingency, and zero account/login
  requirement.
- **A1.** Given `verify-r1-boundaries`, when run over store metadata, then zero
  R2-only keywords or links appear.

## Seeded deviations

- Mention iCloud sync, collection, or Premium features in EN/PL release notes: **B1** fails.
- Omit offline `"Try it"` instructions from App Review Notes: **B3** fails.

## Stop conditions

Do not submit to App Store Connect in this task (task 065 owns authorized
submission). Do not include real social-media screenshots or user handles.

## Acceptance

Localized EN/PL App Store metadata, synthetic screenshots and complete App
Review Notes are reviewed and ready for task 063's sealed release candidate.
