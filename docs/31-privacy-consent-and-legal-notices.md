---
type: Architecture View
status: Proposed
---
# 31. Privacy, consent and legal notices

**[design choice]** Keep local inference, on-device cleaning and the agreement
in 31.5. Cleaning reduces exposure. It does not prove anonymity or lawfulness.
**[verified]** GDPR requires lawful processing, data minimisation and appropriate
safeguards, not a particular PII detector or universally anonymous training data
([Articles 5, 6, 9, 25 and 32](https://eur-lex.europa.eu/eli/reg/2016/679/oj)).
This chapter owns the privacy rules. Section 9 owns storage and sync, section 32
owns secure transfer, and section 20 owns the gates. This is a proposed design,
not legal clearance.

## 31.1 What the developer receives

**Nothing in the free product**, in any release (REQ-NO-COLLECTION). No account, analytics,
telemetry, advertising identifier, crash payload with content, model upload or
captured text reaches the developer. Every byte unpolar reads or stores stays on
the user's devices, in the user's own iCloud account (iCloud sync, on by
default at its scheduled release, with an off switch). Collection, capture
sync, export and training are Premium-only capabilities in R2 or later;
Premium receives only uploads the user explicitly authorizes. Active access
never substitutes for the collection choice or transfer consent. Existing-data
visibility and erasure remain available after access expires
(REQ-PREMIUM-DATA-TRAINING,
[ADR-0058](adr/0058-premium-collection-and-training.md)).

**[assumption]** The developer's controller role needs an operation-specific
assessment. No developer receipt does not itself settle that role. The user's
household exemption is not a blanket developer exemption. Redaction does not
settle either question. Section 31.9 defines the processing-authority check.

**[design choice]** Use "Data Not Collected" only while the shipped edition meets
[Apple's collection definition](https://developer.apple.com/app-store/app-privacy-details/),
including SDK behavior. This label is not a GDPR exemption.
Premium (section 25.4) changes it and needs its own privacy design, label and
consent before it is built, including why it keeps a user's uploaded data,
the releases it delivered (the model history) and the reports of its runs
until the user asks for their removal (8.10 rule 8), which
its DPIA must justify under storage limitation (GDPR art. 5(1)(e))
**[assumption]**. The DPIA also has to cover measuring those kept releases
again in each later run, on data Premium already keeps (8.9), and the digest
and measured values that later records keep about a release the user
removed. SEC-01 observes network, filesystem and diagnostics for
egress; LEGAL-01 checks the label against that egress inventory.

### Sensitive by default

**[user requirement, 2026-11-12, extended 2026-11-20]** What a user marks with
minus, the OK samples collected with the marks (section 2.0), the filters the
user writes (a question such as "Is this Russian propaganda?" says what they
want to avoid), the site documents they import (which sites they chose to
filter), the filters and suggestions trained from their marks, and the
personal model trained from them can reveal their political views, and unpolar
cannot know in advance what a user will mark or write (REQ-SENSITIVE-BY-DEFAULT,
gate PRIV-03). All of it is therefore handled as special-category data
(political opinions, GDPR art. 9) wherever it is: captures, feedback events,
training snapshots, filter revisions, imported-site revisions, the
configuration history in iCloud (section 9), trained and suggested filter
lists,
personal models and their calibration files, the two model-choice records and
the performance and measurement records of personal models (8.7).

1. **Stays under the user's control.** The boundary is who can read the
   data, not which device holds it: the user's devices and, while iCloud
   sync is on (on by default from R1), the user's own private iCloud
   database. Nobody else
   can read it there, including the developer, because sync stores the
   sensitive fields as CloudKit encrypted values
   **[assumption: `CKRecord.encryptedValues` covers every field; verify before
   R1 ships, and if it cannot be shown, the sync screen says that Apple's iCloud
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
   on by default from R1 and disclosed in the first-use agreement; the user
   can turn it off (31.5). A new device with sync turned off starts empty,
   and the agreement says so (31.5). The configuration history that lets the
   user restore earlier sites and filters
   ([section 9](09-data-architecture.md#configuration-sync-and-restorable-history))
   is not a backup in this sense: it exists only in the user's private
   iCloud database while sync is on, holds no captured content, and keeps
   its sensitive fields as encrypted values (item 1).
3. **Leaves that boundary only by a confirmed transfer.** iCloud sync is on
   by default, and the confirmed act covering it is the mandatory first-use
   agreement: it names iCloud, states that the data can reveal political
   views and says where it will be stored, and nothing is captured or synced
   until the user accepts it (31.5) **[user requirement, 2026-11-28]**. The
   sync setting turns it off at any time. Any transfer to someone else, an
   export or a Premium upload, asks for confirmation each time, naming the
   destination and stating the same (REQ-TRANSFER-CONSENT). When Article 9
   consent is the established condition for the customer's data, the confirmation
   records explicit consent for that purpose. It does not authorise another
   person's sensitive data (31.9). Sync alone never authorises an external destination.
4. **Never summarized for anyone else.** No statistics, counts or summaries of
   it leave the app. Logs, diagnostics and crash reports never contain it:
   these types have no printable description.
5. **Deletable.** "Delete all collected data" removes captures, events,
   labels and snapshots together (section 9), and offers to delete personal
   models and the user's filters and sites. Deleting the filters and sites,
   there or on its own in Settings, also erases every earlier configuration
   kept in iCloud, so no restore brings them back
   ([section 9](09-data-architecture.md#erasure-retention-and-undo)).
6. **Premium** (R2 or later) makes the developer a recipient of sensitive data.
   Section 31.9 owns the processing assessment required before that use.

## 31.2 Redaction on the device before storage

**[design choice]** PII means personally identifiable information here, not a
separate GDPR exemption. REQ-PII-REDACTION and PRIV-01 require the chosen cleaning
step before storage. Classification reads item text only in memory. Captures
pass through the redactor before the first write; raw input has no storage,
sync, export or diagnostic path. `RedactedText` proves that the redactor ran,
not that all personal data was removed. The limitations below still apply.

```text
Legend: --> data flow   [ ] component   { } in memory only, never stored

page --> [site plugin] --> {item text} --> [classifier] --> dim or show
                                 |
                                 | minus mark
                                 v
                          [redactor] --+--> RedactedText --> [capture store]
                                       |                         |
                                       |                         v
                                       |                 iCloud (R1, default on)
                                       |                 export (R2, consent)
                                       |
                                       +--> cannot redact --> mark stored
                                                              without text
```

1. **Extract less.** The site plugin extracts only the item's body text:
   never the author's name, handle, avatar, profile link, reply target,
   timestamps or engagement counts. Each plugin's golden fixtures assert the
   extracted fields. Extraction and redacted storage obey the
   [capture window](09-data-architecture.md#capture-window) (BUDGET-04), without
   requiring a model. R1 has the local collection path and classification
   beside it ([ADR-0034](adr/0034-inference-ships-in-r1.md)) and iCloud sync
   ([ADR-0043](adr/0043-icloud-sync-ships-in-r1.md)), with export added in
   R2.
2. **Remove what Apple's data detector and name tagger find, and handles.**
   **[user decision, 2026-11-12; handles and names added on 2026-11-29,
   [ADR-0046](adr/0046-redact-handles-and-names.md)]** Three finders run over
   the item text, each created once per process and reused:
   - One `NSDataDetector` with the `.link`, `.phoneNumber` and `.address`
     types finds URLs (`[URL]`), e-mail addresses, which it returns as
     `mailto:` links (`[EMAIL]`), phone numbers (`[PHONE]`) and postal
     addresses (`[ADDRESS]`)
     (**[verified]** [NSDataDetector](https://developer.apple.com/documentation/foundation/nsdatadetector),
     [email as mailto](https://nshipster.com/nsdatadetector/)).
   - One pattern finds handles (`[HANDLE]`): an `@` that does not follow a
     letter, digit or `_`, then letters, digits and `_`, with single `.` or
     `-` between them, written
     `(?<![\p{L}\p{N}_])@[\p{L}\p{N}_]+(?:[.\-][\p{L}\p{N}_]+)*`
     **[design choice]**. It matches `@jan_kowalski`, `@Ola.Nowak-1`,
     `@Zażółć` and the `@jack` of `.@jack`, and nothing in
     `jan@example.com` (**[verified]**
     [M-2026-11-29](measurements/2026-11-29-name-tagger-probe/index.md)).
   - One `NLTagger` with the `.nameType` scheme and the `.omitWhitespace`,
     `.omitPunctuation` and `.joinNames` options finds personal names
     (`[NAME]`); organization and place names stay **[design choice]**. The
     app never calls `requestAssets`, so the tagger finds names only in a
     language whose scheme the device already holds. **[verified, floor
     Mac, a command-line process outside the handler]** English had a
     scheme; Polish had none, and none arrived within 300 seconds of a
     request. The tagger found English names in running text and on their
     own, missed lowercase ones such as `elon musk`, found nothing in Polish
     and did not tag `[NAME]`
     ([M-2026-11-29](measurements/2026-11-29-name-tagger-probe/index.md)).
     **[assumption: unmeasured]** The Safari handler and iOS and iPadOS see
     the English scheme too; the 33.18 re-run reads it in the handler on
     the floor devices.

   The pure redactor merges overlapping ranges into their union, which takes
   the placeholder of the first of its classes in the order data detector,
   handle, name, so no part of an overlapping match survives: in
   `@John Smith` the handle `@John` and the name `John Smith` become one
   `[HANDLE]` **[design choice]**. It writes the placeholders in one pass.
   Nothing else is removed: ID numbers, names in Polish text and names the
   tagger misses stay, and the stored text is still handled as sensitive
   data (31.1).
   **[measured]** How well the data detector finds Polish phone numbers and
   postal addresses is now known: 47 of 47 planted values were replaced on
   all three floor devices, including ten Polish phone formats, ten addresses
   without diacritics and four rewritten with them, with no remainder after
   the rescan
   ([M-2026-11-26](measurements/2026-11-26-33-18-redaction/index.md),
   [M-2026-11-27](measurements/2026-11-27-floor-iphone/index.md)). PRIV-01's
   fixtures keep measuring every class, per language.
3. **Budget.** Redaction runs only when the user taps minus, on the marked
   item and its OK sample, never on the other items scrolled past, so it is
   off the classify path. **[design choice]** p95 at most 1 ms per item of up
   to 2,000 characters on the floor iPhone, no model shipped by the app, and
   at most 1 MB steady in the handler (ledger entry `redactor`). **The 1 ms
   target is not feasible; for R2 the owner moved redaction off the tap path
   (end of this step).** **[measured, data
   detector only]** p95 for one 2,000-character item is 8.24 ms on the floor
   iPhone, which this budget names, 2.3 to 10.4 ms on the floor iPad and 2.0
   to 9.1 ms on the floor Mac, and an item with **no** personal data still
   costs about 2 ms because the rescan runs regardless
   ([M-2026-11-26](measurements/2026-11-26-33-18-redaction/index.md),
   [M-2026-11-27](measurements/2026-11-27-floor-iphone/index.md)). The data
   detector alone fits the footprint target: 573,464 bytes on the iPhone and
   704,560 on the iPad. **With the name tagger it probably does not
   [assumption].** **[measured, floor Mac, outside the handler]** A probe
   process grew by
   1.54 to 1.56 MB over its first tagging calls and by 2.08 to 2.11 MB after
   400 more, and the tagger cost 0.25 to 0.30 ms p95 per 2,000-character
   English item
   ([M-2026-11-29](measurements/2026-11-29-name-tagger-probe/index.md)).
   Those readings include the probe's own language recognizer, strings and
   unreleased objects, so they are not a ledger value.
   Experiment [33.18](33-r1-experiments.md#3318-redaction-speed-and-what-it-finds-in-polish)
   runs again with all three finders in the handler. The 20 ms timeout
   the measurement harness used for step 4 is above every p95 measured but
   below the 22.75 ms worst single call seen on the iPhone, so a first call
   can hit it. **[user requirement, 2026-12-06]** The owner moved
   redaction off the tap path for the release after the talk: a background
   queue redacts and the store writes only redacted text
   ([ADR-0046](adr/0046-redact-handles-and-names.md), amendment of
   2026-12-06). The queue's bound, step 4's timeout and the `redactor`
   entry are decided on that run.
   [Task 026c](r1-delivery/tasks/026c-collection-decisions.md) records the
   decisions and blocks collection work until they exist.
4. **Fail closed.** All three finders scan the result again. A remaining
   match, a finder error or a timeout stores the mark without text, the
   metadata-only mark section 9 already allows. The name tagger reads
   context, so replacing one name can let it find another; such a result is
   never stored, which also keeps redaction idempotent. The timeout is a
   per-call deadline whose value the owner decides with the step 3 budget
   (task 026c); only the measurement harness's 20 ms exists today.
5. **Only redacted text is storable.** Raw extracted text is a type with no
   persistence encoding. `CapturedContent` holds `RedactedText`, which only the
   redactor constructs, together with the redaction configuration version: the
   detector types, the handle pattern, the name scheme with its options, and,
   because the name tagger is a model the OS supplies, the OS build and the
   languages whose name scheme the device held. Logs, diagnostics and crash
   reports contain neither type.
6. **A new redaction configuration**, including a new OS build or a newly
   available name scheme, re-redacts stored captures at the next launch.
   Redaction only ever removes more; it never restores text.

Kept out on purpose, to stay simple: patterns for ID numbers, name lists,
capitalization rules, loading other languages' name schemes, Foundation
Models, custom models and server-side tools
([ADR-0046](adr/0046-redact-handles-and-names.md) gives the reasons for
names). Any of them can be added later through PRIV-01's fixtures and the
same budget. The DataDetection framework added in iOS 26 may replace
`NSDataDetector` if it passes the same fixtures and budget **[assumption:
unmeasured]**.

Consequences: personal training (R2), the basal model it runs and every export
see placeholders for links, e-mail addresses, phone numbers, postal addresses,
handles and the names the tagger finds, including the names of public figures.
Classification reads the unredacted text in memory, so the model still sees
names when it decides, but personal training sees only `[NAME]` and cannot
learn which person a post names. Names in Polish text, names the tagger misses
and ID numbers remain; author fields are never extracted (step 1).

## 31.3 Project training corpora

The project's own corpora pass the same redaction configuration (31.2 step 2)
through `local-training scrub`, a small Swift helper that the Python toolkit builds from
its pinned product commit and calls on macOS ([ADR-0036](adr/0036-separate-training-repository.md)),
before any training or derivation run
(PRIV-01; LIC-01 fails a corpus manifest without the scrub record). Civil
Comments is the only real-world text (section 14).

**[assumption]** Article 6(1)(f) is a candidate, not established permission.
The project must substantiate this proposed legitimate-interest assessment:
1. *Interest:* train a filter that each user runs on their own device for
   their own browsing.
2. *Necessity:* real comments teach the derived model the language of real
   pages, which synthetic text alone does not; only Civil Comments is used,
   and only after the scrub.
3. *Balancing:* the platform's operator published the texts openly, without
   usernames; nothing is redistributed or shipped; the models output scores,
   not text.

**[design choice, 2026-12-01]** The project's GPU runs on these corpora
happen on rented RunPod machines
([ADR-0050](adr/0050-runpod-training-and-device-tests.md)), and the run
outputs derived from them are stored in private Hugging Face repositories.
Both are processors: the 31.9 record names them, their Article 28 terms and
their international access before the first upload (DATA-01, RUN-01).

Publication, a licence and a scrub do not establish an Article 9 condition.
Synthetic text must avoid actual identifiable people; its name alone does not
establish that fact. Section 31.9 governs admission independently of LIC-01.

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
   each mark as examples of content I accepted, the filters I write and my
   personal model can reveal my political views, and I agree that unpolar
   processes them on my devices as described." Until the user agrees, the app
   shows only the agreement and the Safari extension does nothing: it reads,
   classifies and stores nothing, and pages stay unchanged.
2. **The summary states at least:**
   - unpolar reads the text of items only on supported sites that are on and
     that the user allows in Safari; every supported site is on until the user
     turns it off, including a site added by an update and a site the user
     imports, and a site turned off stays off
     ([section 6](06-plugin-architecture.md#choosing-sites)); unpolar
     classifies the text on the device, and on a site with no active filter
     it dims nothing;
   - collecting is the user's choice, asked next: a user who does not
     collect has no minus control and unpolar stores nothing they browse;
     while collection is on, what the user marks with minus is stored on
     their devices after
     redaction (31.2), together with one random item they scrolled past
     without marking (an OK sample). Data stays until manual removal unless the
     user enables [automatic retention](09-data-architecture.md#retention-policy),
     which is off by default;
   - marks, filters and personal models can reveal political views and are
     handled as sensitive data (31.1);
   - the user writes the filters; unpolar sets none, and each covered item
     shows which filter covered it;
   - the user may add a site unpolar does not support by pasting a site
     document; unpolar does not review it, reads only the hosts written in it
     after the user allows them in Safari, and never fetches or updates it
     ([section 6](06-plugin-architecture.md#importing-a-site));
   - the developer receives nothing (31.1);
   - captures are not in backups; iCloud sync, on by default, stores them in
     the user's own iCloud, this agreement is the confirmation for it, the
     user can turn sync off, and a new device with sync off starts empty;
   - with sync on, the sites, imported site documents and the collection
     choice are the same on every device, and filters stay on the device
     they were written on; the user's iCloud keeps the 100 most recent
     versions so an earlier one can be restored, which means an imported
     site removed in the editor can come back until 100 newer versions
     replace it
     or the user deletes the filters and sites in Settings; Safari's access to each site and this agreement
     are given on each device;
   - on a Mac the files are protected by FileVault only if the user turned it
     on;
   - exports and Premium uploads ask for confirmation each time;
   - model results can be wrong and any item can be revealed;
   - how to delete everything and how to withdraw.
3. **No other agreement.** Everything the agreement describes works without
   another agreement: the settings work at once, capture once the user
   chooses to collect (item 6), and personal training starts when the user
   chooses it (REQ-PERSONAL-OPTIN). iCloud sync
   is a setting, on by default; this agreement discloses it, and the user can
   turn it off. R1's first agreement version already names iCloud, so no
   upgrade has to accept a changed agreement for sync. An export or
   Premium upload names the
   destination and asks for confirmation each time, because REQ-TRANSFER-CONSENT
   requires it and the data can reveal
   political views (31.1). Destructive retention changes also need confirmation
   (31.7). These confirmations are not additional agreements.
4. **Consent record.** The `consent` module ([section 4](04-component-architecture.md#ownership-and-volatility))
   owns it. The app stores, on the device only, the agreement
   version, the SHA-256 of each document, the time and the app version. A
   changed document shows the agreement again at the next launch; the app and
   extension wait until the user accepts before reading, filtering, capture or
   transfer. Existing-data erasure and retention controls remain reachable, and
   an already confirmed retention policy still authorizes expiry. These operations
   do not grant collection consent.
5. **Withdrawal.** Withdrawing the agreement in Settings stops the extension
   and offers to delete all collected data (31.1 item 5).
6. **Collection, sites and Safari access.** After the agreement, only an
   eligible R2+ Premium user with active access is asked whether unpolar
   should collect what they mark
   (REQ-COLLECTION-CHOICE), with neither answer selected and both explained:
   collecting shows the minus control and keeps each marked item with its
   OK sample for a personal model later; not collecting shows no minus
   control and keeps nothing. The answer is a setting, not another
   agreement, and the app asks again whenever it is unanswered, such as at
   the next launch after a configuration erasure. On a device that already
   holds an answer synced from another device, onboarding shows that answer
   instead of asking. Free onboarding skips collection entirely. Every tier
   then shows every
   site plugin, all on, with what unpolar reads on each, and the user turns
   off any site they do not want. An imported site is shown the same way,
   with its patterns and selectors instead of a description, and the popup's
   Allow button asks Safari for its hosts. Before sending the user to
   Safari's settings, the app explains that Safari will warn that the
   extension can read and change pages on the supported sites, that unpolar
   acts only on the sites left on, and that the user can allow just those
   sites in Safari.
7. **Always reachable in Settings:** the agreement and its version, the
   consent record, the collection switch, whose turning off keeps the
   collected rows and offers to remove them all, the site list with its
   switches (section 6), the iCloud
   sync setting, the configuration history with restore and its deletion
   (section 9), the Collected data screen (31.7), "delete all collected
   data", withdrawal and the acknowledgements.

## 31.6 Documents and store declarations

The project writes the texts; they are versioned Markdown in
`platform/apple/legal/`, rendered in the app and on the project website. They
are drafted by the project under the owner's no-lawyer decision. That decision
is not evidence of lawfulness. LEGAL-01 and SEC-01 check behavior and declarations;
the processing assessment in 31.9 addresses authority, not technical tests alone.

| Document | Must state |
|---|---|
| Terms of Use | unpolar is free; it is provided as is to the extent applicable law allows, and consumers keep the mandatory rights of their country; the user writes their own filters and thresholds; model results are probabilities, can be wrong and are not judgments about facts or people; any item can be revealed; unpolar is not a parental-control, safety or moderation tool; imported models are the user's responsibility; the code is Apache-2.0; Apple's standard EULA governs App Store distribution; how to contact the developer |
| Privacy Policy | who the developer is and how to contact them; that the developer collects no data (31.1); what the app reads, processes and stores on the device (for each item only the first part of its text, up to a fixed limit), why and for how long; that it reads only on supported sites that are on, every one on until the user turns it off, with the list of site plugins and what each reads shown in the app from the site catalog, so a new plugin changes neither this policy nor the agreement (section 6); on-device redaction (31.2); iCloud uses the user's own Apple account and keeps the 100 most recent configurations of sites and filters until the user deletes them (section 9); exports go only where the user sends them; how to delete everything and withdraw each consent; the user's rights; no tracking, advertising or sale of data; how changes are announced |
| Acknowledgements | license texts and notices of the actual shipped assets and dependencies, including the capture tokenizer and the selected model and runtime assets in R1, generated from root `licenses.yaml` and the lock files; model-specific notices follow section 14 |
| AI notice | from the release that ships inference, which is R1 ([ADR-0034](adr/0034-inference-ships-in-r1.md)), in onboarding and Settings: unpolar uses machine-learning models on the device; they make mistakes; dimming is a suggestion the user controls. On a platform whose model has not qualified, the notice states collection only |

Store declarations, checked at release:

- **Privacy policy link** in App Store Connect and inside the app
  (**[verified]** [App Review Guidelines 5.1.1(i)](https://developer.apple.com/app-store/review/guidelines/)).
- **Privacy label** matching the shipped edition under 31.1, recorded in
  `platform/apple/legal/app-privacy.yaml` (31.1).
- **Privacy manifests** (`PrivacyInfo.xcprivacy`) in the app and the
  extension: no tracking or tracking domains, accurate data declarations, and an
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
Collection works the same for every user who chooses it, with or without
Premium: one agreement (31.5), the same redaction (31.2) and the same store.
The screen stays reachable while collection is off, with every row the user
collected before (REQ-COLLECTION-CHOICE). The containing
app has one Collected data screen, reachable from Settings:

1. **Rows.** Every collected row, newest first: the redacted text exactly as
   stored, the site, the date, whether it is a marked row or the OK sample
   shown next to its mark, and its status (eligible for training, undone,
   metadata-only, removed or exported). Nothing stored is left out of the list.
2. **Remove.** The user removes any row, one at a time or by selection, or
   everything at once after a confirmation. Automatic removal follows only the
   user's [retention policy](09-data-architecture.md#retention-policy).
   Removing erases the row's text everywhere it is stored (the device, and
   iCloud when sync is on), keeps only a non-content tombstone, and keeps the
   row out of every later export and training run
   ([section 9](09-data-architecture.md#erasure-retention-and-undo)).
   A pair with one row removed is no longer used for training; the other row
   stays visible until manual removal or expiry under that policy.
   **[design choice]** Removal is the only action, so the screen stays simple;
   there is no separate "exclude but keep". The screen also has **Keep forever**
   (default) or **Remove after N days**, with an editable positive day count.
   Confirm enabling or shortening retention with the due-row preview. Show the
   next expiry time and pending removals. Explain suspended execution, offline
   replicas and that disabling retention cannot restore deleted data. These
   controls and manual erasure remain reachable after agreement withdrawal.
3. **Export preview.** Before any export, to a file, a self-hosted endpoint or
   Premium (R2 or later), the app shows exactly the rows and fields the export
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
   counted separately), eligible, undone, manually removed, expired and exported,
   and a chart of rows collected per week since the first capture, so the user sees how
   collection grows over time. The device computes them
   from the event log when the screen opens. They are shown only to the user
   and never leave the app ("Sensitive by default", item 4).
5. **Premium removal.** A Premium user asks Premium from this screen to remove
   everything they uploaded; Premium deletes that data, the releases it
   delivered to them and the reports of its runs (REQ-PREMIUM-SAME-TOOLS). A
   single release can also be removed from the model history
   (REQ-PREMIUM-MODEL-HISTORY); the records of later releases and runs keep
   its digest and the values they measured for it until they are removed
   too, and removing everything removes them. Premium starts in R2 or later after the talk.

Rows, optional retention, statistics and export preview ship only with their
Premium capabilities in R2 or later. Existing-row visibility and erasure
remain usable after access expires
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)).

## 31.8 Acceptance

The rules of this section are accepted when their gates pass as defined in
the [gate catalog](20-enforcement.md#203-gate-catalog):

| Gate | Covers |
|---|---|
| PRIV-01 | Redaction fixtures and recall per class and language, idempotence, the redaction budget (31.2 step 3), the smoke journey that finds no fixture link, e-mail address, phone number, handle or English name in any store, no call that loads language assets, and types that make storing raw text uncompilable |
| PRIV-03 | Protection `complete`, exclusion from backups, and no export or upload without a per-transfer confirmation |
| CFG-01 | The configuration history holds no captured content, stays in the private iCloud database and is erased with the filters and sites |
| VIEW-01 | The Collected data screen, removal, statistics and the export preview (31.7) |
| LEGAL-01 | One agreement before first use, shown again when a document changes, and every document and store declaration of 31.6 |
| SEC-01 | No egress: computing statistics and every other local action sends nothing |
| DATA-01 | Processing authority and external admission under 31.9, separately from detector results and transfer confirmation |

## 31.9 Processing authority and external admission

**[verified]** Where GDPR applies, processing special-category personal data
needs both an Article 6 basis and an Article 9 condition. The subscriber cannot consent
on behalf of people mentioned in posts. Article 9(2)(e) concerns information
manifestly made public by that same subject, not anything available online
([GDPR Articles 6 and 9](https://eur-lex.europa.eu/eli/reg/2016/679/oj)).
A political topic is not automatically a person's political opinion. Conversely,
names, distinctive quotations, feedback, filters and models can reveal personal
or sensitive information after cleaning. Treat them under 31.1's safeguards.

**[design choice]** Before project corpus use or release of an affected feature,
the privacy owner records the operation's roles, subjects, purpose,
fields, Article 6 basis and any Article 9 condition or Article 10 authority.
The record covers earlier local processing where the developer is a controller,
not only upload. It also covers notices, rights, recipients, subprocessors,
international access and justified retention. Article 28 contracts and any
Chapter V transfer safeguards must match actual access, not only the hosting region.
Premium requires a completed DPIA before personal-data experiments or launch.
Assess Article 36 consultation if high residual risk remains.

Keep the single onboarding agreement and per-transfer confirmation in 31.5.
Where consent is relied on, assess whether the actual choice is specific,
informed, freely given and withdrawable. Terms acceptance is not that assessment.
No detector result, licence or subscriber assurance replaces processing authority.

DATA-01 binds the approved processing record to the corpus or destination policy
revision. Before transfer, the app checks the snapshot's fields and provenance
against the approved input classes. Detector output cannot establish whose
information remains or supply a legal basis. Missing or uncertain admission denies
upload, with no raw-text fallback. The backend checks the current policy before
training or publication. Restrict eligible material or postpone the affected
processing when authority is unresolved. Premium training remains on the backend;
runtime inference remains local. Embeddings and derived features are not assumed
anonymous.

**Acceptance:** LEGAL-01 checks the scoped release assessment. DATA-01 checks
that admission and revocation rules are enforced. Free needs no live Premium
backend; passing Free checks cannot authorise Premium processing.
