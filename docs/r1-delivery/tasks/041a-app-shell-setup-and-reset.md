---
id: "041a"
trail: E
repository: et/unpolar/unpolar
depends_on: ["041"]
status: Planned
---
# 041a. Build the app shell, Safari setup guide, model-prep UX and local reset

**[design choice]** Unite the R1 screens in one accessible app shell so a fresh
install guides the user through Safari extension setup, first-launch model
preparation and creating a first filter, and gives them one clear way to erase
all local filters and settings.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Agreement and settings surfaces](../../31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)
- [Local data deletion](../../09-data-architecture.md#retention-policy)
- [Preparation stamp and recovery](../../30-inference-placement.md#306-lifecycle-fallback-and-recovery)
- [Safari enablement](../../06-plugin-architecture.md#activation-on-a-page)

## Deliver

1. Build the top-level iOS, iPadOS and macOS app navigation uniting Filters
   (wired with a ready empty state until task 074), Sites & Settings (tasks 040
   and 041) and **Legal & About**. Render inside **Legal & About** the active
   agreement and its version, the local consent record summary, the
   local-inference AI Notice, the generated Acknowledgements (from `011`'s
   `tools/repo gen-acknowledgements`, extended for bundled models/engine in
   `071a`/`072a`), and a read-only active model provenance row (populated in
   task `072a` per section 25.4).
2. Add the post-agreement first-run onboarding guide:
   - On macOS, query `SFSafariExtensionManager.getStateOfSafariExtension` and
     offer `SFSafariApplication.showPreferencesForExtension` to open Safari
     extension settings.
   - On iOS and iPadOS, show concise inline step-by-step instructions for
     enabling the extension and allowing `x.com` and `instagram.com` in Safari
     Settings (never use private `App-Prefs:` or `prefs:` URL schemes).
   - Hand off to the Filters tab with a clear empty state ("No filters yet —
     add one from the starter library or write your own so unpolar knows what
     to dim") so a first-time user or App Reviewer never sees an unexplained
     inert extension.
3. Add first-launch `ModelPreparation` progress, error and retry states in the
   app shell, plus a visible `NeedsPreparation` recovery banner and extension
   toolbar badge trigger (wired to the real `ModelPreparation` port in task
   072a).
4. Add a confirmed **"Delete all local filters and reset settings"** control in
   Settings (REQ-SENSITIVE-BY-DEFAULT,
   [section 31.5](../../31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)
   item 2 and [section 9](../../09-data-architecture.md#retention-policy)) that
   atomically deletes all device-local `FilterRevision`, `DecisionSettings`,
   `UserPreferences` and `DeviceSiteState` files in the App Group container
   and advances a monotonic persisted `resetEpoch` (or `previousRevision + 1`,
   never resetting revision counters back to `0` so live extension caches
   cannot treat post-reset state as older/equal) without touching the consent
   record unless the user separately withdraws.

## Verification and evidence

Native Swift Testing (`@Test`) and XCUITest behavioral checks (`@task-041a`,
`@REQ-INFORMED-CONSENT`, `@REQ-AGENCY`, `@REQ-SENSITIVE-BY-DEFAULT`):
- Fresh launch shows agreement first; after acceptance, shows the platform's
  Safari setup guide, model-prep state and empty-filter handoff.
- No private URL scheme (`App-Prefs:`, `prefs:`) exists in iOS/iPadOS source.
- Confirming local reset removes all device-local filter/settings files from the
  App Group container, advances the persisted monotonic `previousRevision + 1` /
  `resetEpoch`, restores defaults cleanly across app and extension restart, and
  remains reachable even after agreement withdrawal (task 041).

## Stop conditions

Do not invent deep links to iOS Settings. Do not add collection, iCloud sync,
model import or Premium controls in R1.

## Acceptance

iOS, iPadOS and macOS share one navigable app shell with truthful Safari setup
instructions, model-preparation recovery states, a first-filter handoff and a
verified local-settings/filter reset control.
