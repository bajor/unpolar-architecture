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
consent before it is built, including the 30-day retention of the user's
Premium models and performance records (8.10 rule 8). SEC-01 observes
network, filesystem and diagnostics for egress; LEGAL-01 checks the label against that egress inventory.

### Sensitive by default

**[user requirement, 2026-11-12]** What a user marks with minus, the criteria
they write and the personal model trained from them can reveal their political
views, and unpolar cannot know in advance what a user will mark
(REQ-SENSITIVE-BY-DEFAULT, gate PRIV-03). All of it is therefore handled as
special-category data (political opinions, GDPR art. 9) wherever it is:
captures, feedback events, criteria revisions, labels, training snapshots,
personal adapters and their derived heads, the two model-choice records and
the performance records of personal models (8.7).

1. **Stays on the user's devices.** Stored with iOS Data Protection
   `complete` (readable only while the device is unlocked) in the App Group
   container, and in the app sandbox on Mac. Capture happens while the user
   browses, so the device is unlocked; sync and re-redaction run only then.
2. **Not in backups.** Every such file is excluded from iCloud Backup and
   computer backups (`isExcludedFromBackup`), because backups are on by
   default and would otherwise copy it off the device without the user acting.
   It reaches the user's iCloud only through iCloud sync, a setting that is
   off by default (R2). A new device without sync starts empty, and the
   agreement says so (31.5).
3. **Leaves only by a confirmed transfer.** An export or a Premium upload asks
   for confirmation each time, naming the destination and stating that the
   data can reveal political views (REQ-TRANSFER-CONSENT; explicit consent
   under art. 9(2)(a) when someone other than the user receives it).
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

page --> [site adapter] --> {item text} --> [classifier] --> dim or show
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

1. **Extract less.** The site adapter extracts only the item's body text:
   never the author's name, handle, avatar, profile link, reply target,
   timestamps or engagement counts. Each adapter's golden fixtures assert the
   extracted fields.
2. **Remove identifiers natively, in one pass.** A scanner adapter in
   `feedback-collection` holds two Foundation detectors, created once per
   process and reused:
   - `NSDataDetector` with the `.link` and `.phoneNumber` types, Apple's data
     detectors: URLs (`[URL]`), e-mail addresses, which it returns as
     `mailto:` links (`[EMAIL]`), and phone numbers (`[PHONE]`)
     (**[verified]** [NSDataDetector](https://developer.apple.com/documentation/foundation/nsdatadetector),
     [email as mailto](https://nshipster.com/nsdatadetector/)).
   - One precompiled `NSRegularExpression` alternation from the versioned rule
     set `shared/contracts/pii/rules-v1` for what data detectors do not cover:
     user handles (`[USER]`), IBANs (`[IBAN]`), IPv4 and IPv6 addresses
     (`[IP]`), ID card and passport numbers (`[ID]`), and digit runs of 9 to
     19 digits. A digit run is replaced only when it passes a checksum (PESEL
     and NIP as `[ID]`, Luhn as `[CARD]`); prices, years and counts stay.
   The pure redactor merges the spans and writes the placeholders in one pass
   over the string.
3. **Names: strict mode by default.** No model: every capitalized word that
   does not start a sentence, and every all-capitals token of two or more
   letters, becomes `[NAME]`. It over-removes place, party and brand names but
   keeps the rhetoric ("[NAME] are traitors"), which is what training needs.
   `NLTagger` name detection is not on the default path: it loads a language
   model into the memory-limited handler, and Apple does not document its
   Polish support. It may replace strict mode for one language only when
   PRIV-01's fixtures show name recall of at least 0.95 and the budget in step
   4 still holds with it **[design choice]**.
4. **Budget.** Redaction runs only when the user taps minus, never on items
   that are just scrolled past, so it is off the classify path. **[design
   choice]** p95 at most 1 ms per item of up to 2,000 characters on the floor
   iPhone, no model load, and at most 1 MB steady in the handler (ledger entry
   `redactor`). **[estimate]** Both detectors scan a string of that size well
   under 1 ms on an A19-class CPU; PERF-07 and the device engine cases measure
   it. A 20 ms timeout stores the mark without text (step 5).
5. **Fail closed.** The rule set scans the result again. A remaining match, a
   redactor error or a timeout stores the mark without text, the
   metadata-only mark section 9 already allows.
6. **Only redacted text is storable.** Raw extracted text is a type with no
   persistence encoding. `CapturedContent` holds `RedactedText`, which only the
   redactor constructs, together with the rule-set version and the
   name mode per language (strict or tagger). Logs, diagnostics and crash reports
   contain neither type.
7. **New rule-set versions** re-redact stored captures at the next launch.
   Redaction only ever removes more; it never restores text.

Rejected for the capture path: `NLTagger` by default (step 3); Foundation
Models (Apple Intelligence devices only, too slow for a tap); a custom
on-device name model (memory in the handler, and no legally clean Polish
training data, section 14); server-side tools such as Presidio (the text would
leave the device). The DataDetection framework added in iOS 26 has its own
e-mail match type and may replace `NSDataDetector` if it passes the same
fixtures and budget **[assumption: unmeasured]**.

Consequences: personal training (R3), its labeler and every export see
placeholders, never the removed values. A derived or personal model never sees
a removed name or identifier.

## 31.3 Project training corpora

The project's own corpora pass the same rule set through the Python scrubber
(`local-training scrub`) before any training, derivation or evaluation run
(PRIV-01; LIC-01 fails a corpus manifest without the scrub record). Civil
Comments is the only real-world text (section 14).

**Legitimate interest** (GDPR art. 6(1)(f)), assessed by the project itself:
1. *Interest:* train and evaluate a filter that each user runs on their own
   device for their own browsing.
2. *Necessity:* only real comments show quality on real pages, which synthetic
   text cannot; only Civil Comments is used, and only after the scrub.
3. *Balancing:* the platform's operator published the texts openly, without
   usernames; nothing is redistributed or shipped; the models output scores,
   not text.

Synthetic and annotator-written text contains no real people.

## 31.4 Annotators

Annotators label evaluation data (section 8.9) under a written agreement that
contains:

1. assignment to the project of the rights in any text they write;
2. the information notice for their own data (GDPR art. 13): what is stored,
   why, for how long, and their rights;
3. a separate, optional consent to record their political leaning, which is
   special-category data (art. 9(2)(a)). Refusing it does not affect the
   contract; that annotator's labels are kept without a leaning.

Withdrawn consent removes the leaning from the roster and regenerates the
affected reports. Leanings are stored only in the restricted evaluation roster,
under pseudonymous annotator IDs, and appear in reports only as aggregates.
PRIV-02 refuses an evaluation manifest that records a leaning without a
consent record.

## 31.5 Notices and consent before first use

**[user requirement, 2026-11-12]** One agreement, mandatory, before the app is
used (REQ-INFORMED-CONSENT, gate LEGAL-01).

1. **One agreement before first use.** The first launch of the containing app
   shows one agreement: a plain-language summary followed by the full Terms of
   Use and Privacy Policy (31.6). The user ticks one unticked box and taps
   "I agree". The box reads, in substance: "I have read the Terms of Use and
   Privacy Policy. I understand that what I mark, the criteria I write and my
   personal model can reveal my political views, and I agree that unpolar
   processes them on my devices as described." Until the user agrees, the app
   shows only the agreement and the Safari extension does nothing: it reads,
   classifies and stores nothing, and pages stay unchanged.
2. **The summary states at least:** unpolar reads the text of posts on the
   listed sites and classifies it on the device; what the user marks with
   minus is stored on their devices after redaction (31.2); marks, criteria
   and personal models can reveal political views and are handled as
   sensitive data (31.1); the developer receives nothing (31.1); captures are
   not in backups, and a new device starts empty unless iCloud sync is on;
   exports and Premium uploads ask for confirmation each time; model results
   can be wrong and any item can be revealed; how to delete everything and how
   to withdraw.
3. **No other agreement.** Everything the agreement describes works without
   another agreement: capture and the settings work at once, and personal
   training starts when the user chooses it (REQ-PERSONAL-OPTIN). iCloud sync
   is a setting, off by default. The only later confirmation is per
   transfer: an export or Premium upload names the destination and asks each
   time, because REQ-TRANSFER-CONSENT requires it and the data can reveal
   political views (31.1). That is a confirmation, not a second agreement.
4. **Consent record.** The app stores, on the device only, the agreement
   version, the SHA-256 of each document, the time and the app version. A
   changed document shows the agreement again at the next launch; the app and
   extension wait until the user accepts.
5. **Withdrawal.** Withdrawing the agreement in Settings stops the extension
   and offers to delete all collected data (31.1 item 5).
6. **Safari access.** Before sending the user to Safari's settings, the app
   explains that Safari will warn that the extension can read and change pages
   on the listed sites, and what unpolar does with that access.
7. **Always reachable in Settings:** the agreement and its version, the
   consent record, the iCloud sync setting, the Collected data screen (31.7),
   "delete all collected data", withdrawal and the acknowledgements.

## 31.6 Documents and store declarations

The project writes the texts; they are versioned Markdown in
`platform/apple/legal/`, rendered in the app and on the project website. They
are not lawyer-reviewed (owner decision, section 18), so each states only what
LEGAL-01 and SEC-01 verify about the system.

| Document | Must state |
|---|---|
| Terms of Use | unpolar is free; it is provided as is to the extent applicable law allows, and consumers keep the mandatory rights of their country; the user defines their own filter; model results are probabilities, can be wrong and are not judgments about facts or people; any item can be revealed; unpolar is not a parental-control, safety or moderation tool; imported models and criteria are the user's responsibility; the code is Apache-2.0; Apple's standard EULA governs App Store distribution; how to contact the developer |
| Privacy Policy | who the developer is and how to contact them; that the developer collects no data (31.1); what the app reads, processes and stores on the device, why and for how long; on-device redaction (31.2); iCloud uses the user's own Apple account; exports go only where the user sends them; how to delete everything and withdraw each consent; the user's rights; no tracking, advertising or sale of data; how changes are announced |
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
   stored, the site, the date and its status (eligible for training, undone,
   metadata-only, removed or exported). Nothing stored is left out of the list.
2. **Remove.** The user removes any row, one at a time or by selection.
   Removing erases the row's text everywhere it is stored (the device, and
   iCloud when sync is on), keeps only a non-content tombstone, and keeps the
   row out of every later export and training run
   ([section 9](09-data-architecture.md#erasure-retention-and-undo)).
   **[design choice]** Removal is the only action, so the screen stays simple;
   there is no separate "exclude but keep".
3. **Export preview.** Before any export, to a file, a self-hosted endpoint or
   Premium (after R3), the app shows exactly the rows and fields the export
   will send, rendered from the snapshot bytes, with the destination. This
   preview is the per-transfer confirmation (31.5 item 3). The user can remove
   rows there with the same action, and the preview updates. The export sends
   only the snapshot of the preview the user confirmed, bound by its digest.
4. **Statistics.** The number of rows collected, eligible, undone, removed and
   exported, and a chart of rows collected per week since the first capture,
   so the user sees how collection grows over time. The device computes them
   from the event log when the screen opens. They are shown only to the user
   and never leave the app ("Sensitive by default", item 4).

Rows, removal and statistics ship with local capture in R1; the export preview
ships with export in R2
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)).

## 31.8 Acceptance

- PRIV-01 fixtures for Polish and English: every identifier class is removed;
  names are removed in strict mode, and in tagger mode where qualified;
  redaction is idempotent and leaves no rule-set match.
- Every file holding collected data has protection `complete` and is excluded
  from backups; an export or upload without a per-transfer confirmation is
  impossible (PRIV-03).
- Redaction meets its budget: p95 at most 1 ms per 2,000-character item on
  the floor iPhone, no model load, at most 1 MB in the handler.
- A smoke journey marks fixture items that contain every identifier class and
  then finds none of them in the App Group store, the iCloud payload or an
  export.
- No code path stores, syncs, exports or logs a raw extracted text value; the
  types make it uncompilable.
- PRIV-02 passes for every evaluation report used in a release.
- The Collected data screen lists every stored row with its redacted text;
  removing a row erases its text from the App Group store and the iCloud
  payload, and no later export contains it. An export sends exactly the rows of
  the confirmed preview. Statistics equal the counts recomputed from a fixture
  event log, and computing them sends nothing (VIEW-01, SEC-01).
- On a fresh install the app shows exactly one agreement, and the app and
  extension do nothing until it is accepted; a changed document shows it again;
  exports and uploads ask for confirmation each time (LEGAL-01).
- Every document and store declaration in 31.6 is in the release archive or
  App Store Connect and matches the system (LEGAL-01).
