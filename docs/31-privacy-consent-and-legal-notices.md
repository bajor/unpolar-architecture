---
type: Architecture View
status: Proposed
---
# 31. Privacy, consent and legal notices

**[design choice; amended 2027-01-01 by ADR-0101]** Keep local inference and
the agreement in 31.5; the developer collects zero data in any release (R1, R2,
and R3; [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
No release stores browsed or marked content, collects training pairs, trains or
fine-tunes models, offers paid features, or syncs over iCloud.
**[verified]** GDPR requires lawful processing, data minimisation and appropriate
safeguards ([Articles 5, 6, 9, 25 and 32](https://eur-lex.europa.eu/eli/reg/2016/679/oj)).
This chapter owns the privacy rules. Section 9 owns storage, section 32 owns
release files, and section 20 owns the gates. This is a proposed design,
not legal clearance.

## 31.1 What the developer receives

**Zero data in any release (R1–R3)** (REQ-NO-COLLECTION,
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
No account, analytics, telemetry, advertising identifier, crash payload with
content, or browsing/model feedback reaches the developer in any release. Every
byte unpolar reads or stores stays on the device where it was made: nothing
syncs (REQ-CONFIG-SYNC), nothing is exported or uploaded, and the app downloads
no model ([section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust)).

**[design choice]** Site plugins extract only an item's body text, never the
author's name, handle, avatar, profile link, reply target, timestamps or
engagement counts, within the
[capture window](09-data-architecture.md#capture-window) (BUDGET-04), and
hold it in memory only. Each plugin's golden fixtures assert the extracted
fields.

**[assumption]** The developer's controller role needs an operation-specific
assessment. No developer receipt does not itself settle that role. The user's
household exemption is not a blanket developer exemption.

**[user requirement, 2026-12-21 UTC; amended 2027-01-01 by ADR-0101; design choice for the check]**
The App Privacy answer is **"Data Not Collected" across all releases (R1–R3)**
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
It holds only while the shipped app meets
[Apple's collection definition](https://developer.apple.com/app-store/app-privacy-details/),
including SDK behavior. This label is not a GDPR exemption. SEC-01 observes
network, filesystem and diagnostics for egress; LEGAL-01 checks the label
against that egress inventory.

### Sensitive by default

**[user requirement, 2026-11-12, extended 2026-11-20, amended 2026-12-21 and 2027-01-01]**
The filters the user writes (a question such as "Is this Russian
propaganda?" says what they want to avoid) and the site documents they
import (R1+, which sites they chose to filter) can reveal their political
views, and unpolar cannot know in advance what a user will write
(REQ-SENSITIVE-BY-DEFAULT, gate PRIV-03). They are therefore handled as
special-category data (political opinions, GDPR art. 9), together with
R3 BYOM imported models and model-choice records: filter revisions,
imported-site revisions, imported models, and model choices.

1. **Stays on the device.** The boundary is who can read the data: only the
   user, on the device where it was made.
   - **iPhone and iPad:** the App Group container, with iOS Data Protection
     `complete` (readable only while the device is unlocked).
   - **Mac:** the App Group container too, never the app's private sandbox
     container: the Safari extension is a separate sandboxed process and can
     reach only the shared container. `complete` exists only on iOS. On Mac
     the volume's protection is FileVault if the user enabled it, which the
     app cannot enforce, so the agreement says so (31.5). **[assumption]** The
     Mac group identifier format (a team ID prefix) and
     `isExcludedFromBackup` for Time Machine need checking with the
     entitlements; PRIV-03 runs the journey on a Mac.
2. **Not in backups.** Every such file is excluded from iCloud Backup and
   computer backups (`isExcludedFromBackup`), because backups are on by
   default and would otherwise copy it off the device without the user acting.
3. **Never leaves app protection.** No release syncs, exports, or uploads
   sensitive data (`REQ-CONFIG-SYNC`, `REQ-NO-COLLECTION`,
   [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
4. **Never summarized for anyone else.** No statistics, counts or summaries of
   sensitive data ever leave the app (in R1+ Settings → **Advanced** renders
   aggregate device-local operational tuning counters from
   `Sensitive/inference-stats-g<N>.json` — zero browsing text, domains, filter
   names, or wall-clock timestamps — solely for the user on this device per
   [ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)).
   Logs, diagnostics and crash reports never contain sensitive data: these
   types have no printable description.
5. **Deletable.** Local reset and removal in Settings delete the user's
   filters, sites, settings, and local tuning statistics (incrementing
   `statsResetGeneration` in `DecisionSettings` and unlinking
   `Sensitive/inference-stats-g*.json`) on the device
   ([section 9](09-data-architecture.md#erasure-retention-and-undo)).

## 31.2 Redaction on the device before storage

Withdrawn across all releases by [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)
and [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md):
no release stores captured content, so nothing is redacted on the device.
Classification reads item text only in memory.

## 31.3 Project training corpora (Withdrawn)

<a id="313-project-training-corpora"></a>
**Withdrawn on 2027-01-01 UTC ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).**
Project model training and corpus scrubbing (`PRIV-01`, `DATA-01`) are
permanently withdrawn across all releases; this heading stays only so
historical anchors resolve.

## 31.4 Annotators

Removed on 2026-11-14: nobody labels data, so the project has no annotators
and records no annotator data
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)).

## 31.5 Notices and consent before first use

**[user requirement, 2026-11-12, amended 2026-12-21 and 2027-01-01]** One
mandatory agreement before first use (REQ-INFORMED-CONSENT, gate LEGAL-01,
[ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md));
there is no second agreement in any release.

1. **The agreement.** The first launch of the containing app shows a
   plain-language summary followed by the full Terms of Use and Privacy
   Policy (31.6), with one unticked box: "I have read the Terms of Use and
   Privacy Policy. I understand that the filters I write can reveal my
   political views and stay only on this device, and I agree to use unpolar
   on my device as described." The R1 agreement states that unpolar collects
   nothing and describes no collection, marks, personal models, custom model
   imports, exports, iCloud sync or Premium as a feature (while accurately
   describing R1's user-pasted declarative site documents per
   [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md);
   [ADR-0064](adr/0064-architecture-review-hardening.md)). Until the user
   accepts, the app shows only that screen and the Safari extension does
   nothing: it reads, classifies and stores nothing, and pages stay
   unchanged.
2. **The summary states at least:**
   - **In R1:**
     - unpolar reads item text only on active supported sites (bundled `X` and
       `Instagram` defaults, which the user can remove or restore, and any
       declarative JSON site document the user pastes into the app) that are on
       and allowed in Safari; unpolar does not review, fetch, or auto-update
       pasted site documents; every active site is on until the user turns it
       off, and a site turned off stays off
       ([section 6](06-plugin-architecture.md#choosing-sites),
       [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md));
       unpolar classifies text on the device, and on a site with no active
       filter it dims nothing;
     - the user writes the filters; unpolar sets none, filters can reveal
       political views and are protected as sensitive data (31.1), and each
       covered item shows which filter covered it;
     - the developer receives nothing (31.1); unpolar stores nothing you
       browse, and every site switch, filter and setting stays on this
       device;
     - filters are excluded from device backups; on a Mac files are
       protected by FileVault only if turned on;
     - model results can be wrong and any item can be revealed;
     - how to delete local settings/filters and how to withdraw.
   - **Added in R3 (post-optimization BYOM):** unpolar still collects nothing;
     the user may import any compliant custom dense model
     ([section 36](36-custom-model-verification-and-import.md)),
     user-controlled without developer review; the app downloads no model.
3. **Consent scope.** Across all releases (R1–R3), everything the agreement
   describes works without another agreement because nothing is ever sent to
   the developer. An import (sections 6 and 36) shows an exact preview and asks
   the user to confirm it; that confirmation is not a separate agreement.
4. **Consent record.** The `consent` module ([section 4](04-component-architecture.md#ownership-and-volatility))
   owns it. The app stores, on the device only, the agreement
   version, the SHA-256 of each document, the time and the app version. A
   changed document shows the agreement again at the next launch; the app and
   extension wait until the user accepts before reading or filtering. Local
   reset remains reachable.
5. **Withdrawal.** Withdrawing the agreement in Settings immediately revokes
   consent in the shared App Group store so every subsequent native handler
   `beginRequest` / inference call refuses processing at once without silently
   erasing device-local filters or site settings (`041`/`041-bdd` B5); already-dimmed
   open Safari pages reveal when Safari returns to the foreground / focus / visibility
   refresh (since the containing app cannot push directly to open extension pages,
   [section 2](02-product-business-architecture.md#20-product-intent-and-user-control));
   Settings keeps task `041a`'s confirmed reset control reachable even after
   withdrawal.
6. **Sites and Safari access.** After the agreement, onboarding shows every
   site plugin, all on, with what unpolar reads on each, and the user turns
   off any site they do not want. An imported site (R1+, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md))
   is shown the same way,
   with its patterns and selectors instead of a description, and the popup's
   Allow button asks Safari for its hosts. Before guiding the user to Safari's
   extension settings (via `SFSafariApplication.showPreferencesForExtension` on
   macOS, or inline step-by-step instructions on iOS/iPadOS without private
   `App-Prefs:` URL schemes), the app explains that Safari will warn that the
   extension can read and change pages on the supported sites, that unpolar
   acts only on the sites left on, and that the user can allow just those
   sites in Safari.
7. **Always reachable in Settings:**
   - **R1:** the agreement and its version, the consent record, the
     unified Sites list with switches, removal, **Restore defaults**, and
     Import Site + `(i)` AI authoring sheet (section 6, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)),
     filter and decision-wait settings, withdrawal and the acknowledgements.
   - **R3 (post-optimization BYOM, in addition):** imported dense models and
     the model choice of this device with rollback.
   No release has paid features, subscriptions, data collection, model
   training, or iCloud sync
   ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
   [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

## 31.6 Documents and store declarations

The project writes the texts; they are versioned Markdown in
`platform/apple/shared/legal/`, rendered in the app and on the project website. They
are drafted by the project under the owner's no-lawyer decision. That decision
is not evidence of lawfulness. LEGAL-01 and SEC-01 check behavior and declarations;
the processing assessment in 31.9 addresses authority, not technical tests alone.

| Document | Must state (split by shipped edition, [ADR-0064](adr/0064-architecture-review-hardening.md)) |
|---|---|
| Terms of Use | **R1:** unpolar is free; it is provided as is to the extent applicable law allows, and consumers keep the mandatory rights of their country; the user writes their own filters and thresholds; model results are probabilities, can be wrong and are not judgments about facts or people; any item can be revealed; unpolar is not a parental-control, safety or moderation tool; the code is Apache-2.0; Apple's TestFlight terms govern R1 external beta distribution (and Apple's standard EULA governs post-R1 App Store distribution, [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)); user-pasted declarative site documents are the user's responsibility and are not reviewed, fetched, or auto-updated by unpolar ([ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)); how to contact the developer (zero mention of collection, imported models, iCloud or Premium in R1). **Added in R3 (BYOM):** imported dense models are the user's responsibility. |
| Privacy Policy | **R1:** who the developer is and how to contact them; that the developer collects no data (31.1); what the app reads and processes strictly on the device (for each item only the first part of its text, up to a fixed limit) and that nothing browsed is stored and nothing leaves the device; that it reads only on active supported sites (bundled `X` and `Instagram` defaults plus any user-pasted declarative site document, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)) that are on and allowed in Safari, every active one on until the user turns it off, with the list of active sites and what each reads shown in the app; that filters, imported site documents, settings, and aggregate device-local performance tuning counters (containing zero browsing text, domains, filter names, or timestamps, [ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)) stay only on this device, excluded from device backups (and on Mac protected by FileVault only if enabled); how to delete all local filters/settings/tuning stats and withdraw the agreement; the user's rights; no tracking, advertising or sale of data; how changes are announced (zero mention of collection, redaction, iCloud sync, exports or Premium). **Added in R3 (BYOM):** that the developer still collects nothing, imported models stay on the device where they were imported, and the app downloads no model. |
| Acknowledgements | license texts and notices of the actual shipped assets and dependencies, including the bundled model, Public Suffix List and runtime assets in R1 (no standalone capture tokenizer is shipped, [ADR-0064](adr/0064-architecture-review-hardening.md)), generated from root `licenses.yaml` and the lock files; model-specific notices follow section 14 |
| AI notice | from R1 ([ADR-0034](adr/0034-inference-ships-in-r1.md)), in onboarding and Settings: unpolar uses machine-learning models on the device; they make mistakes; dimming is a suggestion the user controls. Platforms without a qualified R1 model do not ship R1 ([section 25.4](25-roadmap.md#254-releases-after-bootstrap)) |

Store declarations, checked at release (for TestFlight External Beta in R1 per [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md), and for App Store publication post-R1):

- **Privacy policy link** in App Store Connect (Beta App Information / Store listing) and inside the app
  (**[verified]** [App Review Guidelines 5.1.1(i)](https://developer.apple.com/app-store/review/guidelines/)).
- **Privacy label** `"Data Not Collected"` across **all releases (R1–R3)** (31.1,
  [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
  [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)),
  recorded in `platform/apple/shared/legal/app-privacy.yaml`.
- **Privacy manifests** (`PrivacyInfo.xcprivacy`) in the app and the
  extension: no tracking or tracking domains, accurate data declarations, and an
  approved reason for every required-reason API the code uses. **[verified]**
  Uploads have needed those reasons since 2024-05-01
  ([Apple](https://developer.apple.com/news/?id=r1henawx)).
- **Age rating / Beta App Information** answered from the shipped features.
- **EU Digital Services Act (DSA, Articles 30–31) trader status:** App Store Connect
  declaration of trader vs non-trader status (and verified contact details if
  classified as a trader) is required prior to later public EU App Store
  storefront publication; in R1 TestFlight external beta, `eu_dsa_trader_status`
  is recorded as `deferred_until_app_store` (or owner-supplied early status).
- **R1 release assessment record (`LEGAL-01`):** stored at
  `platform/apple/shared/legal/r1-release-assessment.yaml` with required fields `schema`,
  `release` (`R1`), `owner_signoff_date_utc`,
  `owner_legal_identity`, `eu_dsa_trader_status` (`deferred_until_app_store` in R1 beta or confirmed status), `scope_confirmation`
  (zero collection, zero imported models, user-pasted declarative site documents only per ADR-0098, zero iCloud sync, TestFlight external beta distribution), and
  `checklists` (`gdpr_r1`, `eprivacy`, `ai_act_minimal_risk`, `eu_dsa_art30_31`).

**[assumption]** Under the EU AI Act, unpolar's models are a minimal-risk
system: not a prohibited practice or an Annex III high-risk use, and not a
chatbot, content generator or emotion-recognition system that article 50
covers. The AI notice is therefore voluntary.

## 31.7 Collected data: see, remove and count (Withdrawn)

<a id="317-collected-data-see-remove-and-count"></a>
**Withdrawn across all releases by [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)
and [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md):**
no release collects data, so there is no Collected data screen, pair store,
retention policy, or export flow.

## 31.8 Acceptance

The rules of this section are accepted when their gates pass as defined in
the [gate catalog](20-enforcement.md#203-gate-catalog):

| Gate | Covers |
|---|---|
| PRIV-03 | Protection `complete` and exclusion from backups of every sensitive store (31.1) |
| CFG-01 | Nothing syncs and no release uses CloudKit |
| LEGAL-01 | One agreement before first use, shown again when a document changes, and every document and store declaration of 31.6 |
| SEC-01 | Zero developer egress, zero model download, and zero browsing-data persistence beyond the in-memory/bounded decision cache across all releases (R1–R3) |

## 31.9 Processing authority and external admission

**[verified]** Where GDPR applies, processing special-category personal data
needs both an Article 6 basis and an Article 9 condition. Nobody can consent
on behalf of people mentioned in posts. Article 9(2)(e) concerns information
manifestly made public by that same subject, not anything available online
([GDPR Articles 6 and 9](https://eur-lex.europa.eu/eli/reg/2016/679/oj)).
Filters and imported site documents can reveal political or personal views;
treat them under 31.1's safeguards.

**[design choice, amended by [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md) and [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
Across all releases (R1–R3), the app sends no user data to the developer and
the project runs no model training on corpora (all training and paid-transfer
tracks are withdrawn by `ADR-0101`), so no processor contract or training
corpus processing record is needed.

**Acceptance:** LEGAL-01 checks the R1 release assessment at
`platform/apple/shared/legal/r1-release-assessment.yaml`. Every release (R1–R3)
holds zero corpus, zero developer upload destination, and zero developer data
collection.
