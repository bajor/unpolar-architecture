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
consent before it is built. SEC-01 observes network, filesystem and diagnostics
for egress.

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
                                       |                 iCloud (R2, opt-in)
                                       |                 export (consent)
                                       |
                                       +--> cannot redact --> mark stored
                                                              without text
```

1. **Extract less.** The site adapter extracts only the item's body text:
   never the author's name, handle, avatar, profile link, reply target,
   timestamps or engagement counts. Each adapter's golden fixtures assert the
   extracted fields.
2. **Remove identifiers.** One versioned rule set,
   `shared/contracts/pii/rules-v1`, replaces e-mail addresses (`[EMAIL]`),
   URLs (`[URL]`), user handles (`[USER]`), phone numbers in Polish and
   international formats (`[PHONE]`), PESEL and NIP numbers with valid
   checksums, ID card and passport numbers (`[ID]`), payment card numbers
   passing the Luhn check (`[CARD]`), IBANs (`[IBAN]`) and IP addresses
   (`[IP]`).
3. **Remove person names.** A NaturalLanguage `NLTagger` adapter returns
   `personalName` spans for the detected language; the pure redactor replaces
   them with `[PERSON]`. A language counts as qualified only when PRIV-01's
   fixtures show name recall of at least 0.95 **[design choice]**. For an
   unqualified language, strict mode replaces every capitalized word that does
   not start a sentence and every all-capitals token of two or more letters
   with `[NAME]`. That removes names at the cost of place and party names.
   **[assumption]** Polish starts unqualified: Apple does not document
   `nameType` support per language.
4. **Fail closed.** The rule set scans the result again. A remaining match, a
   redactor error or a timeout stores the mark without text, the
   metadata-only mark section 9 already allows.
5. **Only redacted text is storable.** Raw extracted text is a type with no
   persistence encoding. `CapturedContent` holds `RedactedText`, which only the
   redactor constructs, together with the rule-set version and the
   qualification mode per language. Logs, diagnostics and crash reports
   contain neither type.
6. **New rule-set versions** re-redact stored captures at the next launch.
   Redaction only ever removes more; it never restores text.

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

## 31.5 Acceptance

- PRIV-01 fixtures for Polish and English: every identifier class is removed;
  names are removed in qualified and strict modes; redaction is idempotent and
  leaves no rule-set match.
- A smoke journey marks fixture items that contain every identifier class and
  then finds none of them in the App Group store, the iCloud payload or an
  export.
- No code path stores, syncs, exports or logs a raw extracted text value; the
  types make it uncompilable.
- PRIV-02 passes for every evaluation report used in a release.
