---
type: Architecture View
status: Proposed
---
# 31. Privacy, consent and legal notices

**[user requirement, 2026-11-12]** unpolar is legal from the start without a
lawyer's approval (section 14): the developer receives no user data, personal
data is removed on the device before anything is stored, and the user knows
and agrees to everything the system does before it does it. This section is
the only home for those rules; section 9 owns storage and sync, section 20 the
gates. It is an engineering design, not legal advice.

## 31.1 What the developer receives

**Nothing, in releases R1 to R3** (REQ-NO-COLLECTION). No account, analytics,
telemetry, advertising identifier, crash payload with content, model upload or
captured text reaches the developer. Every byte unpolar reads or stores stays on
the user's devices and, when the user enables it, in the user's own iCloud
account or an export destination the user chooses.

**[assumption]** Processing that a person does on their own devices for their
own browsing falls under the GDPR's household exemption (art. 2(2)(c)), and a
developer that receives no personal data processes none. The design does not
depend on this: it removes personal data before storage anyway (31.2).

The App Store privacy label is "Data Not Collected" for as long as this holds.
Premium (section 25.4) changes it and needs its own privacy design, label and
consent before it is built, including why it keeps a user's uploaded data
and produced models until the user asks for their removal (8.10 rule 8), which
its DPIA must justify under storage limitation (GDPR art. 5(1)(e))
**[assumption]**. SEC-01 observes network, filesystem and diagnostics for
egress; LEGAL-01 checks the label against that egress inventory.

### Sensitive by default

**[user requirement, 2026-11-12]** What a user marks with minus, the OK
samples collected with the marks (section 2.0), the categories named from them
and the personal model trained from them can reveal their political views, and
unpolar cannot know in advance what a user will mark
(REQ-SENSITIVE-BY-DEFAULT, gate PRIV-03). All of it is therefore handled as
special-category data (political opinions, GDPR art. 9) wherever it is:
captures, feedback events, training snapshots, category lists, personal
adapters and their derived heads, the two model-choice records and the
performance records of personal models (8.7).

1. **Stays under the user's control.** The boundary is who can read the
   data, not which device holds it: the user's devices and, only if the user
   turns on iCloud sync, the user's own private iCloud database. Nobody else
   can read it there, including the developer, because sync stores the
   sensitive fields as CloudKit encrypted values
   **[assumption: `CKRecord.encryptedValues` covers every field; verify before
   R2, and if it cannot be shown, the sync screen says that Apple's iCloud
   holds the data and this claim is dropped]**.
   - **iPhone and iPad:** the App Group container, with iOS Data Protection
     `complete` (readable only while the device is unlocked). Capture happens
     while the user browses, so the device is unlocked; sync and re-redaction
     run only then.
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
   It reaches the user's iCloud only through iCloud sync, a setting that is
   off by default (R2). A new device without sync starts empty, and the
   agreement says so (31.5).
3. **Leaves that boundary only by a confirmed transfer.** Turning on iCloud
   sync is itself a confirmed act: a one-time screen names iCloud, states that
   the data can reveal political views and says where it will be stored, and
   sync stays off until the user accepts it. Any transfer to someone else, an
   export or a Premium upload, asks for confirmation each time, naming the
   destination and stating the same (REQ-TRANSFER-CONSENT; explicit consent
   under art. 9(2)(a) when someone other than the user receives it). Sync
   alone is never consent for an external destination.
4. **Never summarized for anyone else.** No statistics, counts or summaries of
   it leave the app. Logs, diagnostics and crash reports never contain it:
   these types have no printable description.
5. **Deletable.** "Delete all collected data" removes captures, events,
   labels, snapshots and personal adapters together (section 9), and offers
   to delete personal models.
6. **Premium** (after R3) would make the developer a recipient of
   special-category data. Its privacy design must include a data protection
   impact assessment (GDPR art. 35) before it is built.

## 31.2 Redaction on the device before storage

**[design choice]** (REQ-PII-REDACTION, gate PRIV-01). Classification reads the
item's text in memory only. When the user marks an item with minus, its text
is redacted in memory before the first write, so no unredacted text is ever
stored, synced, exported or logged.

```text
Legend: --> data flow   [ ] component   { } in memory only, never stored

page --> [site plugin] --> {item text} --> [classifier] --> dim or show
                                 |
                                 | minus mark
                                 v
                          [redactor] --+--> RedactedText --> [capture store]
                                       |                         |
                                       |                         v
                                       |                 iCloud (R2, setting)
                                       |                 export (consent)
                                       |
                                       +--> cannot redact --> mark stored
                                                              without text
```

1. **Extract less.** The site plugin extracts only the item's body text:
   never the author's name, handle, avatar, profile link, reply target,
   timestamps or engagement counts. Each plugin's golden fixtures assert the
   extracted fields. It reads at most the item text byte cap of the body
   ([section 30.10.3](30-inference-placement.md#30103-the-request-the-cut-and-the-stored-text)),
   and the stored text is cut further to the storage window, the stock Mac
   model's post token limit (30.10.3 item 6, BUDGET-04), so a long post is
   stored only as far as the model reads it and the rest is never kept.
2. **Remove what Apple's data detector finds.** **[user decision,
   2026-11-12]** One `NSDataDetector` with the `.link`, `.phoneNumber` and
   `.address` types, created once per process and reused, finds URLs
   (`[URL]`), e-mail addresses, which it returns as `mailto:` links
   (`[EMAIL]`), phone numbers (`[PHONE]`) and postal addresses (`[ADDRESS]`)
   (**[verified]** [NSDataDetector](https://developer.apple.com/documentation/foundation/nsdatadetector),
   [email as mailto](https://nshipster.com/nsdatadetector/)). The pure
   redactor writes the placeholders in one pass. Nothing else is removed:
   names, handles and ID numbers in the post text stay, and the stored text is
   still handled as sensitive data (31.1). **[assumption]** How well the
   detector finds Polish phone numbers and postal addresses is unmeasured;
   PRIV-01's fixtures measure it.
3. **Budget.** Redaction runs only when the user taps minus, on the marked
   item and its OK sample, never on the other items scrolled past, so it is
   off the classify path. **[design choice]** p95 at most 1 ms per item of up
   to 2,000 characters on the floor
   iPhone, no model load, and at most 1 MB steady in the handler (ledger entry
   `redactor`). **[estimate]** The detector scans a string of that size well
   under 1 ms on an A19-class CPU; PERF-07 and the device engine cases measure
   it. A 20 ms timeout stores the mark without text (step 4).
4. **Fail closed.** The detector scans the result again. A remaining match, a
   detector error or a timeout stores the mark without text, the
   metadata-only mark section 9 already allows.
5. **Only redacted text is storable.** Raw extracted text is a type with no
   persistence encoding. `CapturedContent` holds `RedactedText`, which only the
   redactor constructs, together with the detector configuration version (the
   list of detector types). Logs, diagnostics and crash reports contain
   neither type.
6. **A new detector configuration** re-redacts stored captures at the next
   launch. Redaction only ever removes more; it never restores text.

Kept out on purpose, to stay simple: regular expressions for handles and ID
numbers, name rules, `NLTagger`, Foundation Models, custom models and
server-side tools. Any of them can be added later through PRIV-01's fixtures
and the same budget. The DataDetection framework added in iOS 26 may replace
`NSDataDetector` if it passes the same fixtures and budget **[assumption:
unmeasured]**.

Consequences: personal training (R3), its naming LLM and every export see
placeholders for links, e-mail addresses, phone numbers and postal addresses.
Names and handles inside post text remain; author fields are never extracted
(step 1).

## 31.3 Project training corpora

The project's own corpora pass the same `NSDataDetector` configuration through
`local-training scrub`, a small Swift helper the Python toolkit calls on macOS,
before any training or derivation run
(PRIV-01; LIC-01 fails a corpus manifest without the scrub record). Civil
Comments is the only real-world text (section 14).

**Legitimate interest** (GDPR art. 6(1)(f)), assessed by the project itself:
1. *Interest:* train a filter that each user runs on their own device for
   their own browsing.
2. *Necessity:* real comments teach the derived model the language of real
   pages, which synthetic text alone does not; only Civil Comments is used,
   and only after the scrub.
3. *Balancing:* the platform's operator published the texts openly, without
   usernames; nothing is redistributed or shipped; the models output scores,
   not text.

Synthetic text contains no real people.

## 31.4 Annotators

Removed on 2026-11-14: nobody labels data, so the project has no annotators
and records no annotator data
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md)).

## 31.5 Notices and consent before first use

**[user requirement, 2026-11-12]** One agreement, mandatory, before the app is
used (REQ-INFORMED-CONSENT, gate LEGAL-01).

1. **One agreement before first use.** The first launch of the containing app
   shows one agreement: a plain-language summary followed by the full Terms of
   Use and Privacy Policy (31.6). The user ticks one unticked box and taps
   "I agree". The box reads, in substance: "I have read the Terms of Use and
   Privacy Policy. I understand that what I mark, the items unpolar keeps with
   each mark as examples of content I accepted, the categories named from them
   and my personal model can reveal my political views, and I agree that unpolar
   processes them on my devices as described." Until the user agrees, the app
   shows only the agreement and the Safari extension does nothing: it reads,
   classifies and stores nothing, and pages stay unchanged.
2. **The summary states at least:**
   - unpolar reads the text of items only on the sites the user turns on,
     each site off until then
     ([section 6](06-plugin-architecture.md#choosing-sites)), and classifies
     it on the device;
   - what the user marks with minus is stored on their devices after
     redaction (31.2), together with one random item they scrolled past
     without marking (an OK sample), and stays until the user removes it;
   - marks, categories and personal models can reveal political views and are
     handled as sensitive data (31.1);
   - the developer receives nothing (31.1);
   - captures are not in backups, and a new device starts empty unless iCloud
     sync is on, which stores them in the user's own iCloud after a separate
     confirmation;
   - on a Mac the files are protected by FileVault only if the user turned it
     on;
   - exports and Premium uploads ask for confirmation each time;
   - model results can be wrong and any item can be revealed;
   - how to delete everything and how to withdraw.
3. **No other agreement.** Everything the agreement describes works without
   another agreement: capture and the settings work at once, and personal
   training starts when the user chooses it (REQ-PERSONAL-OPTIN). iCloud sync
   is a setting, off by default. The only later confirmation is per
   transfer: an export or Premium upload names the destination and asks each
   time, because REQ-TRANSFER-CONSENT requires it and the data can reveal
   political views (31.1). That is a confirmation, not a second agreement.
4. **Consent record.** The `consent` module ([section 4](04-component-architecture.md#ownership-and-volatility))
   owns it. The app stores, on the device only, the agreement
   version, the SHA-256 of each document, the time and the app version. A
   changed document shows the agreement again at the next launch; the app and
   extension wait until the user accepts.
5. **Withdrawal.** Withdrawing the agreement in Settings stops the extension
   and offers to delete all collected data (31.1 item 5).
6. **Sites and Safari access.** After the agreement, onboarding shows every
   site plugin, all off, with what unpolar reads on each, and the user turns
   on the sites they want. Before sending the user to Safari's settings, the
   app explains that Safari will warn that the extension can read and change
   pages on the supported sites, that unpolar acts only on the sites the user
   turned on, and that the user can allow just those sites in Safari.
7. **Always reachable in Settings:** the agreement and its version, the
   consent record, the site list with its switches (section 6), the iCloud
   sync setting, the Collected data screen (31.7), "delete all collected
   data", withdrawal and the acknowledgements.

## 31.6 Documents and store declarations

The project writes the texts; they are versioned Markdown in
`platform/apple/legal/`, rendered in the app and on the project website. They
are not lawyer-reviewed (owner decision, section 18), so each states only what
LEGAL-01 and SEC-01 verify about the system.

| Document | Must state |
|---|---|
| Terms of Use | unpolar is free; it is provided as is to the extent applicable law allows, and consumers keep the mandatory rights of their country; the user defines their own filter; model results are probabilities, can be wrong and are not judgments about facts or people; any item can be revealed; unpolar is not a parental-control, safety or moderation tool; imported models are the user's responsibility; the code is Apache-2.0; Apple's standard EULA governs App Store distribution; how to contact the developer |
| Privacy Policy | who the developer is and how to contact them; that the developer collects no data (31.1); what the app reads, processes and stores on the device (for each item only the first part of its text, up to a fixed limit), why and for how long; that it reads only on the sites the user turns on, with the list of site plugins and what each reads shown in the app from the site catalog, so a new plugin changes neither this policy nor the agreement (section 6); on-device redaction (31.2); iCloud uses the user's own Apple account; exports go only where the user sends them; how to delete everything and withdraw each consent; the user's rights; no tracking, advertising or sale of data; how changes are announced |
| Acknowledgements | license texts and notices of everything shipped: pico (Apache-2.0, Qwen attribution), the derived iOS model (e5-small MIT notice and the pico notice), llama.cpp (MIT) and every SwiftPM dependency, generated from `licenses.yaml` and the lock files |
| AI notice | in onboarding and Settings: unpolar uses machine-learning models on the device; they make mistakes; dimming is a suggestion the user controls |

Store declarations, checked at release:

- **Privacy policy link** in App Store Connect and inside the app
  (**[verified]** [App Review Guidelines 5.1.1(i)](https://developer.apple.com/app-store/review/guidelines/)).
- **Privacy label** "Data Not Collected", recorded in
  `platform/apple/legal/app-privacy.yaml` (31.1).
- **Privacy manifests** (`PrivacyInfo.xcprivacy`) in the app and the
  extension: no tracking, no tracking domains, no collected data types, and an
  approved reason for every required-reason API the code uses. **[verified]**
  Uploads have needed those reasons since 2024-05-01
  ([Apple](https://developer.apple.com/news/?id=r1henawx)).
- **Age rating** answered from the shipped features.

**[assumption]** Under the EU AI Act, unpolar's models are a minimal-risk
system: not a prohibited practice or an Annex III high-risk use, and not a
chatbot, content generator or emotion-recognition system that article 50
covers. The AI notice is therefore voluntary.

## 31.7 Collected data: see, remove and count

**[user requirement, 2026-11-12]** (REQ-DATA-VISIBILITY, gate VIEW-01).
Collection works the same for every user, with or without Premium: one
agreement (31.5), the same redaction (31.2) and the same store. The containing
app has one Collected data screen, reachable from Settings:

1. **Rows.** Every collected row, newest first: the redacted text exactly as
   stored, the site, the date, whether it is a marked row or the OK sample
   shown next to its mark, and its status (eligible for training, undone,
   metadata-only, removed or exported). Nothing stored is left out of the list.
2. **Remove.** The user removes any row, one at a time or by selection, or
   everything at once after a confirmation. Nothing is removed automatically.
   Removing erases the row's text everywhere it is stored (the device, and
   iCloud when sync is on), keeps only a non-content tombstone, and keeps the
   row out of every later export and training run
   ([section 9](09-data-architecture.md#erasure-retention-and-undo)).
   A pair with one row removed is no longer used for training; the other row
   stays visible until the user removes it.
   **[design choice]** Removal is the only action, so the screen stays simple;
   there is no separate "exclude but keep".
3. **Export preview.** Before any export, to a file, a self-hosted endpoint or
   Premium (after R3), the app shows exactly the rows and fields the export
   will send, rendered from the snapshot bytes, with the destination. This
   preview is the per-transfer confirmation (31.5 item 3). The user can remove
   rows there with the same action, and the preview updates. The export sends
   only the snapshot of the preview the user confirmed, bound by its digest.
   **[user requirement, 2026-11-14]** With iCloud sync off, the preview first
   warns: sync is off, so this export holds only data collected on this
   device. Before rendering, the export hashes the rows and removes every OK
   sample whose text hash matches a marked row (section 10), and the preview
   states how many it removed and why.
4. **Statistics.** The number of rows collected (marked rows and OK samples
   counted separately), eligible, undone, removed and exported, and a chart
   of rows collected per week since the first capture, so the user sees how
   collection grows over time. The device computes them
   from the event log when the screen opens. They are shown only to the user
   and never leave the app ("Sensitive by default", item 4).
5. **Premium removal.** A Premium user asks Premium from this screen to remove
   everything they uploaded; Premium deletes that data and the models it
   produced for them (REQ-PREMIUM-SAME-TOOLS). Premium is built after R3.

Rows, removal and statistics ship with local capture in R1; the export preview
ships with export in R2
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)).

## 31.8 Acceptance

- PRIV-01 fixtures for Polish and English: links, e-mail addresses, phone
  numbers and postal addresses are removed as far as the detector finds them,
  with the recall per class reported; redaction is idempotent and leaves no
  detector match.
- Every file holding collected data has protection `complete` and is excluded
  from backups; an export or upload without a per-transfer confirmation is
  impossible (PRIV-03).
- Redaction meets its budget: p95 at most 1 ms per 2,000-character item on
  the floor iPhone, no model load, at most 1 MB in the handler.
- A smoke journey marks fixture items that contain links, e-mail addresses
  and phone numbers and then finds none of them in the App Group store, the
  iCloud payload or an export.
- No code path stores, syncs, exports or logs a raw extracted text value; the
  types make it uncompilable.
- The Collected data screen lists every stored row with its redacted text;
  removing a row or everything erases the text from the App Group store and
  the iCloud payload, no later export contains it, and nothing removes a row
  without the user's command. An export sends exactly the rows of
  the confirmed preview. Statistics equal the counts recomputed from a fixture
  event log, and computing them sends nothing (VIEW-01, SEC-01).
- On a fresh install the app shows exactly one agreement, and the app and
  extension do nothing until it is accepted; a changed document shows it again;
  exports and uploads ask for confirmation each time (LEGAL-01).
- Every document and store declaration in 31.6 is in the release archive or
  App Store Connect and matches the system (LEGAL-01).
