---
type: Requirements
---
# 2. Product and Business Architecture

**[design choice]** These are product requirements, not claims of implemented
capability. Section 2.0 is the product owner's text.

## 2.0 Product intent and user control

**[design choice, user requirement] We create our own censor, for ourselves;
the application's authors do not impose theirs.** Each person decides what they
consider polarizing or unwanted and what to limit in their own browsing. Their
choices affect their own view, not other people's access to the same content.
Reducing polarization is a personal goal, not a universal editorial rule.

**[user requirement, 2026-12-06]** Until the owner's talk at Data Science
Summit AI Edition in June 2027, unpolar is an inference project. R1 ships
filtering: the user's filters asked on the device, with dim and reveal.
Collection, export and training, Premium, model import, imported site
documents and iCloud sync are deferred to the release after the talk; the
requirements below that describe them stay the intent for that release, and
[section 25.4](25-roadmap.md#254-releases-after-bootstrap) schedules each one
([ADR-0055](adr/0055-inference-only-until-dss-2027.md)).

**[user requirement, 2026-11-20]** The user writes their own filters. A
filter is a question for the model in the user's words, the answers it may
give, the answers that hide an item and how sure the model must be (a
threshold): for example "Is this Russian propaganda?" with the answers yes,
no and maybe, hiding the post when the probability of yes is above 0.8. The app
starts with no filter and offers example filters only as templates the user
can add and edit. The user can change, replace, switch off or delete any
filter, turn filtering off and reveal covered content. A model's answers are
predictions, not objective annotations or factual verification.

**[user requirement, 2026-11-27, amended 2026-11-29]** Filters belong to the
domains of the sites they run on. The user adds a website by choosing its plugin, the
bundled default the project ships for that site or a site document they
import, and gives it filters. On a page, inference asks only the filter of
that page's domain
([ADR-0039](adr/0039-filters-attach-to-sites.md)). Until 2026-11-29 this
paragraph also let one filter be attached to several sites and gave a site
up to 10 filters; the two requirements below replace that, and
[ADR-0042](adr/0042-site-filters-with-answer-choices.md) and
[ADR-0045](adr/0045-one-filter-per-domain.md) record why.

**[user requirement, 2026-11-29]** Each question has 2 to 5 answer choices,
which the user can edit; the user edits the question and selects which
answers dim an item, one or several. Changing which answers dim, or the
threshold, reuses the probabilities already computed; changing the question
or its answer choices asks the model again. Reordering the answers keeps the
user's selection
([ADR-0042](adr/0042-site-filters-with-answer-choices.md)).

**[user requirement, 2026-11-29, amended 2026-12-05 and 2026-12-06]** A
domain has at most one filter: `www.example.com` and `example.com` are one
domain, `example.com`, and it cannot have two filters. A user who wants a new
filter for a domain that has one replaces it. Every site on that domain asks
that filter. On iPhone and iPad a filter is one question; on the Mac it can
hold up to three. An information button in the editor says why on each
platform, and on the Mac that more questions make filtering slower
([ADR-0045](adr/0045-one-filter-per-domain.md)). Filters never sync through
iCloud: each device keeps the filters written on it, because the Mac and
the iPhone run models that give one filter different probabilities
([ADR-0056](adr/0056-filters-stay-on-their-device.md)).

**[user requirement, 2026-11-27, amended 2026-12-05 and 2026-12-06]** R1
supports only English and Polish: its filters, limits, vocabulary trim and
measurements are made for these two languages, and for no other. A filter's
question and answers are written in English or Polish and limited by their
number of characters; saving a filter
with a character outside the English and Polish set is refused with the
reason. The storage window and the filter limits are decided at Polish input
lengths, the more costly of the two
([section 33.7](33-r1-experiments.md#337-prompt-fit-for-the-storage-window-and-the-filter-limits)),
and the qualifying run measures the latency targets at them
([section 30.5](30-inference-placement.md#305-filters-at-inference)).
Posts in other languages are not blocked, but they are not supported: no R1
limit or measurement is sized for them.
Until 2026-12-05 R1 was built for English, with Polish a nice-to-have;
[ADR-0053](adr/0053-english-and-polish-filters.md) records the change.

**[user requirement, 2026-12-05]** While the user writes a filter, the
editor shows how many characters are left in the question and in each
answer, with a small information icon beside each counter that explains why
the limit exists: on iPhone and iPad the model reads the post and the
question with its answers together, at most 1,024 tokens, so a longer filter
leaves less of the post, and letters outside English and Polish cost several
times more.

**[user requirement, 2026-12-06]** Deciding one post takes at most 5 s at
p95 on every supported device, measured per post in a sustained scroll
session. A post still without a decision when the
user's timeout runs out, 5 s by default, stays visible; only the posts seen
most recently are asked, 10 by default and at most; and the app remembers
the posts it asked, so a post seen again calls no inference. The user sets
the timeout, the number of recent posts and the size of that memory in
Settings, each within a hard limit
([section 29.9.1](29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache),
[ADR-0057](adr/0057-five-seconds-per-post.md)).

### Two independent model choices

1. **Starting model:** stock basal without additional unpolar fine-tuning
   (`basal-omni-pico` on Mac and its derived model on iPhone and iPad), a
   basal model tuned on openly licensed datasets with a public datasheet and
   model card, or a basal-derived model the user fine-tuned or obtained
   themselves and imported. Stock basal is already pretrained; no choice is
   neutral or free of prior assumptions. All are first-class choices, not
   fallback modes. Every model is a basal model or derived from one
   (REQ-BASAL-MODELS).
2. **Personal training:** keep that starting model unchanged, or train a
   personal model from the data the user collected (below). Self-hosted
   training is available in V1; Premium is a future managed provider. Neither
   personal training nor a subscription is required to use a starting model.

### Collected data, filters and the single feedback action

**Deferred until after the talk, 2026-12-06** (collection, export and
training: [ADR-0055](adr/0055-inference-only-until-dss-2027.md)). Only the
paragraph on asking the filter of a page's domain, near the end of this
subsection, is in R1.

**[user requirement, 2026-11-14, amended 2026-11-20 and 2026-11-30]** Nobody
labels collected data. The user writes the filters and their thresholds, and
nobody else does
([ADR-0029](adr/0029-llm-named-clusters-no-evaluation.md),
[ADR-0033](adr/0033-user-filters-with-gates.md)).

**[user requirement, 2026-11-30]** The training pipeline measures every model
it trains against the original, the starting model it was trained from, with
objective metrics, and does not release a model that degraded over the
original. A model is released only when the measurement shows that it did
not, so one the pipeline cannot measure well enough is not released either.
This holds for a run on the user's own hardware and for Premium. A
Premium user can change to any model Premium trained and delivered to them in
the past, including one whose metrics are lower than another's. Until
2026-11-30 no model was evaluated or compared;
[ADR-0047](adr/0047-measured-training-and-premium-model-history.md) records
the change. Nobody labels anything for the measurement: it uses the user's
own marks, on pairs kept out of training, and the published labels of a
public test suite
([section 8.9](08-ml-architecture.md#89-measurement-against-the-original)).
The user still judges a model by using it.

**[user requirement, 2026-11-30]** The pipeline also tests whether a newly
trained model performs better than the user's previous one or their best
one. It measures the earlier models and the new one on the same test pairs
and reports, for each statistic, whether the new model is better, worse or
not distinguishable. The owner chose on 2026-11-30 that this comparison is
reported and never blocks a release: the release rule stays the comparison
with the original, and a model that measured lower than an earlier one stays
available
([ADR-0048](adr/0048-compare-with-earlier-releases.md),
[section 8.9](08-ml-architecture.md#89-measurement-against-the-original)).

The only content-feedback button is **minus (−), meaning "less of this"**.
There is no plus button. The user can undo a mark. A minus never creates or
changes a filter. **[user requirement,
2026-11-14]** A minus collects the marked item and one OK sample: a random
item the user scrolled past on the same site without marking it. Both are
redacted on the device (section 31.2), and undo removes both. No other
unmarked content is collected. **[user requirement, 2026-11-14]** Every row
is stored cut to one window, the most the model reads, so equal items have
equal text. An item taken as an OK sample may later be marked by the user, so
every export hashes the rows and removes each OK sample whose hash matches a
marked row; nothing is hashed at capture.

**[user requirement, 2026-12-01]** Collecting is the user's choice. After the
agreement, onboarding asks whether unpolar should collect what the user
marks, with neither answer selected, and the user can change the answer in
Settings at any time. A user who does not collect sees no minus control, and
unpolar keeps nothing they browse. They use the model as it is, with the
filters they write and edit as before, and train no personal model from
marks; they can still choose or import a model. Turning collection off keeps
the rows already collected until the user removes them, and its confirmation
offers to remove them all. With iCloud sync on, the choice is the same on
every device (REQ-COLLECTION-CHOICE,
[ADR-0051](adr/0051-collection-is-the-users-choice.md)).

**[user requirement, 2026-11-18]** Automatic retention is disabled by default:
collected data stays until the user removes it. The Collected data screen shows
every row and lets the user remove one row or everything. The user can instead
enable automatic removal and choose how many days to keep collected data, or turn
it off again. Expiry and its limits are defined in
[section 9](09-data-architecture.md#retention-policy).
A Premium user can separately ask Premium, from the app, to remove uploaded data.

A personal model comes from the open-source training framework, which the
user runs on their own hardware or Premium runs for them:

1. It sets a share of the pairs aside as test pairs, clusters the other
   marked rows and drops clusters with too few rows. There is no limit on
   the number of clusters.
2. The basal model decides, for each remaining cluster, which of the user's
   filters it fits. A cluster that fits none becomes a suggested filter,
   worded from the cluster's own phrases. No model writes text.
3. It fine-tunes the Mac model with basal's tools on complete pairs, with
   the filter's question in every prompt: each marked row is a yes example
   for its cluster's filter, and its OK sample is a no example for the same
   filter, so yes and no examples are equal in number. Then it derives the
   iPhone and iPad model from the Mac model.
4. It measures each trained model against the original on pairs it kept out
   of training, and releases a model only when the measurement shows it is no
   worse. On the same pairs it compares the new model with the user's earlier
   releases, which decides nothing.
5. The user receives the models, their measurement records with that
   comparison, the filters they were trained on and the suggested filters. A suggestion is active only
   after the user adds it.

On a page, the active model is asked, about each visible item, the question
of the filter of that page's domain, when it is on. As soon as the probability of the filter's hiding answers
is above its threshold, unpolar covers the item (dims or blurs it), says which
filter covered it, and the user can reveal it. The app says that the
framework exists, where it is published and how to use it: export the
collected data and filters, run the framework, import the release.
Pipeline: [section 8.8](08-ml-architecture.md#88-personal-training-from-clustered-marks).

### Sites the user filters

**[user requirement, 2026-11-13]** unpolar filters a website only through a
site plugin written for it, one plugin each. **[user requirement, 2026-11-29]**
R1 bundles only X; YouTube and other sites come later
([ADR-0044](adr/0044-r1-bundles-only-x.md)). The user chooses which sites are
filtered and turns each one on or off separately, in the Safari extension's
popup or in the app; one more switch
turns all filtering off. Turning a site off is as easy as turning it on and
applies to open pages at once from the popup, and from the app as soon as
Safari returns to the foreground **[amended 2026-11-14, accepted by the
owner: the app cannot push to the extension]**. Design: [section 6](06-plugin-architecture.md#choosing-sites).

**[user requirement, 2026-11-25; deferred until after the talk, 2026-12-06,
[ADR-0055](adr/0055-inference-only-until-dss-2027.md)]** Besides the sites
unpolar ships a plugin for, the user can add a site themselves. unpolar shows a link to where site
filters are published; the user copies the text and pastes it into the app,
which checks that it meets the format and keeps it. The import is named by the
text itself and cannot be renamed, the user switches it on and off like any
other site, and the app never fetches or updates it. Design:
[section 6](06-plugin-architecture.md#the-site-document),
[ADR-0035](adr/0035-imported-site-plugins.md).

**[user requirement, 2026-11-29]** Each supported website resolves to one
effective plugin, and that plugin is on by default: a bundled site, a site an
update adds and a site the user imports successfully. When the user turns a
site off, it stays off, including when a bundled plugin later replaces an
imported one. The agreement, the switch for all filtering and Safari's
permission for the site still have to allow it, and a site that is on with no
active filter dims nothing. Design:
[section 6](06-plugin-architecture.md#choosing-sites),
[ADR-0041](adr/0041-sites-on-by-default.md).

Acceptance criteria for the extension and the app:

- The popup shows the current tab's site first with its switch, then every
  supported site with its switch, its status and what unpolar reads there; the
  app's Settings shows the same list.
- On a site that is off, or while filtering is off, unpolar reads, classifies,
  dims and captures nothing; turning a site off reveals that site's dimmed
  content on open pages at once from the popup, and from the app before the
  page next dims or captures anything after Safari returns to the foreground.
- Defaults follow REQ-SITE-CHOICE, with the fresh-install, denied-permission
  and upgrade cases in
  [section 6](06-plugin-architecture.md#compatibility-and-resilience); when
  Safari denies a site that is on, or a site has no active filter, the
  popup and the app say so.
- A bundled site plugin is reviewed code in the signed extension; an imported
  one is a declarative document the user pastes. The app downloads neither, and
  no imported text is executed as code.
- Let the user paste, validate, preview, switch on or off and remove an
  imported site document, with its name taken from the document and no rename
  (REQ-IMPORTED-SITES).

### Settings on every device

**Deferred until after the talk, 2026-12-06**
([ADR-0055](adr/0055-inference-only-until-dss-2027.md)): R1 keeps each
device's sites and filters on that device. Filters stay on their device
after the talk too ([ADR-0056](adr/0056-filters-stay-on-their-device.md)).

**[user requirement, 2026-11-29, amended 2026-12-06]** From R1, with
iCloud sync on, the user's sites are the same on every device they use:
which sites exist and which are on, and the site documents they imported.
Filters are not synced ([ADR-0056](adr/0056-filters-stay-on-their-device.md)). Safari's permission to read a site is
given on each device. Edits made offline or on two devices at once end the
same everywhere, and the user sees anything a merge could not apply. The user's iCloud keeps earlier configurations, so a
mistake that has already reached every device can be undone by restoring an
earlier one. What the user browsed and marked is never part of it.
Design: [section 9](09-data-architecture.md#configuration-sync-and-restorable-history),
[ADR-0040](adr/0040-configuration-sync-and-history.md); release:
[ADR-0043](adr/0043-icloud-sync-ships-in-r1.md).

### Apple app acceptance criteria

**[2026-12-06]** In R1 only the first criterion and the mandatory agreement
apply; the rest are deferred with the scope they describe
([ADR-0055](adr/0055-inference-only-until-dss-2027.md)).

- Let the user write, edit, replace, switch on or off and delete one filter
  for each domain, refuse a second one for that domain, edit each filter's
  question and its 2 to 5 answers,
  choose one or several answers that hide an item, try a filter before saving
  it on text they type or paste, which is kept in memory only (on their own
  collected rows once collection ships), and see which filter covered an item
  (REQ-USER-FILTERS).
- Show each active model's provenance, the filters it was trained on and,
  when its release carries one, its measurement record
  (REQ-MEASURED-RELEASE), including how the model compares with the user's
  earlier releases (REQ-MODEL-COMPARISON); a model without a record is shown
  as not measured.
- Allow either starting model without personal training or a Premium account.
- Import a model the user trained or obtained (file, AirDrop, iCloud Drive or
  URL), validate it and activate it; no account, payment or approval from us.
- Show the Mac model and the iPhone and iPad model separately, each with its
  provenance and trained filters, and let the user choose and roll back each
  one (REQ-USER-MODELS).
- Explain the open-source training framework and link to its guide.
- Allow disabling personal adaptation, returning to the selected starting
  model, and switching models without applying an incompatible adapter.
- Show one mandatory agreement before first use and block reading, filtering,
  capture and transfers until accepted; keep existing-data erasure controls
  available without new collection consent. Confirm each export or upload (31.5).
- Require explicit consent before external training uploads; iCloud sync alone
  never authorizes them. A personal model is never imposed on another user.
- Expose one minus control and undo; no manual annotation step in the user flow.
- Ask after the agreement whether to collect, with neither answer selected,
  and keep the answer changeable in Settings; show the minus control only
  while collection is on, and when it is turned off keep the collected rows
  and offer to remove them (REQ-COLLECTION-CHOICE).
- Show every collected row and how many rows were collected over time; let the
  user remove one row or everything, and see exactly what an export will send
  before it is sent (REQ-DATA-VISIBILITY). With iCloud sync off, warn before
  an export that it holds only data collected on this device.
- With iCloud sync on, show the same sites and imported documents on
  every device, show conflicts a merge resolved, and list the configuration
  history with a preview and a restore (REQ-CONFIG-SYNC).

### Stable requirement references

**[design choice, 2026-11-20; pending owner confirmation, section 18]**
`basal-omni-pico` does not fit the iPhone and iPad handler as published ([section 30.3](30-inference-placement.md#303-ios-and-ipados-profile-ios-decision)).
The product owner chose one training: each starting model and each personal
adaptation is trained once, on the Mac model, and the iPhone and iPad model
is derived from it, keeping pico's architecture: the Mac model's weights
(stock or with the personal adapter fused in) with a trimmed vocabulary, or a
student distilled from the Mac model
([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model),
[ADR-0025](adr/0025-one-training-derived-ios-model.md),
[ADR-0032](adr/0032-basal-runtime-prompts.md)). REQ-MODEL-CHOICE's "stock
basal" therefore means stock pico on Mac and its derived model on iOS. The
Mac stock model is pico unchanged: the app asks it the user's filters at run
time, so no question, adapter or head is baked into it.

This table is the only definition of requirement IDs. Tests carry these IDs as
tags and the TRACE-01 gate ([section 20](20-enforcement.md)) fails when an ID
has no tagged test or a test uses an unknown ID. They do not claim implemented
behavior. Release order is in [section 25.4](25-roadmap.md#254-releases-after-bootstrap).

| ID | Required behavior |
|---|---|
| REQ-AGENCY | The user controls and can disable their own filters; the authors impose no universal censor and preset no filter. |
| REQ-MODEL-CHOICE | Stock and approved dataset-tuned basal starting models are complete choices without personal training. |
| REQ-PERSONAL-OPTIN | Personal adaptation is optional and reversible. An adapter changes how the model answers, never which filters exist or are active, and it records the filters it was trained on. |
| REQ-MINUS-UNDO | Minus/undo only, shown while collection is on (REQ-COLLECTION-CHOICE); minus is a collection preference, never a supplied rhetoric label, and it never creates or changes a filter. Each minus also collects one OK sample, a random item the user scrolled past on the same site without marking it; undo removes both. An export never contains an OK sample whose text hash matches a marked row's; hashes are computed only during the export. |
| REQ-COLLECTION-CHOICE | The user chooses whether unpolar collects. The choice starts unanswered. Whenever it is unanswered while the agreement is accepted, the app asks with neither answer selected: in onboarding, and at the next launch after the configuration was erased; a device whose configuration already holds an answer synced from another device shows that answer instead of asking. Settings changes the answer at any time. Until the user chooses to collect, and while collection is off, a page shows no minus control, keeps no list of scrolled-past items and sends no capture, and the native store refuses one; reading, filters, inference, dimming, model choice and model import work the same. The choice is part of the configuration (REQ-CONFIG-SYNC), so with iCloud sync on it is the same on every device, and different answers given on two devices before they sync end off. Turning collection off keeps the rows already collected, and its confirmation offers to remove them all; kept rows stay visible and removable (REQ-DATA-VISIBILITY) and, from R2, exportable like any row. A mark whose OK sample is still pending when collection is turned off keeps no sample and is never filled later. Without collected rows there is no personal training: the user keeps a starting model or imports one (REQ-MODEL-CHOICE, REQ-USER-MODELS) ([ADR-0051](adr/0051-collection-is-the-users-choice.md)). |
| REQ-REVEAL-PRECEDENCE | Content stays revealable; stale results cannot override later reveal/disable decisions. |
| REQ-SITE-CHOICE | The user chooses which supported sites unpolar filters. Each supported website resolves to one effective plugin: the bundled plugin that matches it, otherwise the one imported document that matches it. Each effective plugin is turned on or off separately, in the extension popup or the app, and is on by default: a bundled site, a site added by an update and a successfully imported site all start on. An explicit choice to turn a site off is kept through updates, and a bundled plugin that replaces an imported site the user turned off starts off on a device that already holds that off, and turns off when an off made on another device syncs in; until then that device runs the bundled plugin as on. A bundled plugin replaces an imported document whole when it matches any of the document's hosts, and the app names the document's hosts that no bundled plugin covers. A site that is on runs only while the agreement is accepted, filtering is on and Safari allows unpolar on that site; a site that is on with no active filter dims nothing. On a site that is off, or while filtering is off, unpolar reads, classifies, dims and captures nothing, and turning a site off reveals its dimmed content on open pages: at once when done in the extension popup, and, when done in the app, before the page next dims or captures anything after Safari returns to the foreground. A bundled site plugin is reviewed code in the signed extension; an imported one is a document the user pastes (REQ-IMPORTED-SITES). The app downloads neither ([section 6](06-plugin-architecture.md#choosing-sites), [ADR-0041](adr/0041-sites-on-by-default.md)). |
| REQ-IMPORTED-SITES | The user can add a site unpolar ships no plugin for by pasting one declarative site document into the app, and in no other way: the app fetches nothing, updates nothing, keeps no index of documents, and no imported text is evaluated, compiled or injected as code; bundled code in the extension interprets it. The app decodes the document strictly, enforces the fields, limits and selector grammar of [section 6](06-plugin-architecture.md#the-site-document), refuses patterns that overlap another plugin's, shows the name, every pattern, every selector and the digest with the statement that the app checked the document's format and not where it came from, and saves it only after the user confirms. The name comes from the document and the user cannot change it; identity is the document's SHA-256, so changed text is a different site. An imported site starts on (REQ-SITE-CHOICE), needs Safari's access for its own hosts, and is then read, filtered and captured exactly like a bundled one. Removing it reveals what it dimmed, removes its filters after saying how many, and leaves its collected rows removable. The project publishes site documents in its sites repository, where the app's link points; publishing one presets no filter, because a document only says which page elements are read ([ADR-0035](adr/0035-imported-site-plugins.md), [ADR-0038](adr/0038-site-plugins-repository.md)). |
| REQ-SYSTEM-LABELING | The system, not a person, turns collected rows into training examples: the training framework clusters the marked rows, drops clusters with too few rows and asks the basal model whether each remaining cluster fits one of the user's filters; a cluster that fits none becomes a suggested filter worded from the cluster's own phrases, and no text is generated. Training uses complete pairs only: each marked row is a yes example for each of its cluster's filters (every filter that asks the matched question, or the suggestion) and its OK sample a no example for the same filters, so yes and no examples are equal in number for every filter. Nobody annotates examples. A suggested filter is active only after the user adds it to a site. |
| REQ-USER-FILTERS | The user writes their own filters for the domains of their sites. A registrable domain, the host's public suffix plus one label (`www.example.com` gives `example.com`), has 0 or 1 filter, on every platform, of one question on iPhone and iPad and up to three on the Mac, kept on the device that runs it and never synced ([ADR-0056](adr/0056-filters-stay-on-their-device.md)): a second filter for a domain is refused, naming the one it holds, and the user may replace that one after confirming ([section 30.5](30-inference-placement.md#305-filters-at-inference), [ADR-0045](adr/0045-one-filter-per-domain.md)). Each filter is a question in the user's words with 2 to 5 answer choices the user edits, the answers that hide an item, one or several, and a threshold ([ADR-0042](adr/0042-site-filters-with-answer-choices.md)). Every visible item on a site that is on is asked the questions this device asks of its page's domain's filter when that filter is on, and it is covered when, for any of them, the probability of its hiding answers is above its threshold; the app shows which filter covered it. The app starts with no filter; the app presets and imposes no filter and offers example filters only as editable templates. A change of the hiding answers or the threshold applies without new inference, a change of the question or of its answer choices is asked again, and reordering the answers keeps the hiding answers ([ADR-0033](adr/0033-user-filters-with-gates.md), [ADR-0042](adr/0042-site-filters-with-answer-choices.md)). |
| REQ-CONFIG-SYNC | From R1, while iCloud sync is on, the user's configuration (each site's identity and on/off value, the collection choice, and the imported site documents; filters stay on each device, [ADR-0056](adr/0056-filters-stay-on-their-device.md)) becomes the same on all their devices after sync, without the user repeating it on each device; Safari's website access and the agreement are given on each device. Offline and concurrent edits converge to one configuration on every device, and a merge loses nothing silently: what it could not apply is shown to the user. The user's private iCloud keeps the 100 most recent configurations; the user can preview and restore any of them, and the restore reaches every device as a new change. Captured browsing content is never part of the configuration or its history, and erasing the configuration erases its history ([section 9](09-data-architecture.md#configuration-sync-and-restorable-history)). |
| REQ-LOCAL-INFERENCE | Runtime inference stays on the user's supported device and fails open when unavailable. |
| REQ-ENCRYPTED-TRANSIT | App-controlled training exports, provider traffic and model delivery are encrypted in transit without plaintext fallback; file handoffs disclose the boundary of app control ([section 32](32-secure-training-model-delivery.md)). |
| REQ-TRANSFER-CONSENT | iCloud sync is not consent to external training; each external destination requires explicit authorization. |
| REQ-PII-REDACTION | Captured content is redacted on the device before it is stored: links, e-mail addresses, phone numbers and postal addresses found by Apple's data detector, handles, and the personal names Apple's name tagger finds are replaced by placeholders, unredacted text exists only in memory, and a capture that cannot be redacted is stored without text. The project's own training corpora pass the same redaction before any run ([section 31](31-privacy-consent-and-legal-notices.md)). |
| REQ-NO-COLLECTION | The developer receives no user data: no account, analytics, telemetry, crash content or captured text, until a user explicitly opts into Premium. |
| REQ-SENSITIVE-BY-DEFAULT | Everything a user marks, the OK samples collected with the marks, the filters the user writes, the site documents they import, and what is trained from them, including the trained and suggested filters of their personal models, is handled as data that can reveal their political opinions: it stays under the user's control, which means on their devices and, while iCloud sync is on (on by default from R1, disclosed in the first-use agreement, with an off switch in Settings), in their own private iCloud database; it is excluded from backups, is never summarized for anyone else, and reaches anyone else, or any place outside that boundary, only by a transfer the user confirms each time ([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default)). |
| REQ-DATA-VISIBILITY | Every user, with or without Premium, can see each collected row as stored, remove any row before export, and see how many rows were collected and how that number changed over time. An export sends exactly the rows and filters the user last saw in its preview, without a whole-snapshot row or byte cap; large snapshots use bounded batches without forced deletion or dropped rows. Automatic retention is off by default. The user may enable removal after a chosen positive number of days, change that duration or disable it; manual removal remains available. Collection works the same for every user who chooses it. |
| REQ-INFORMED-CONSENT | Before first use the user accepts one mandatory agreement (Terms of Use, Privacy Policy and a plain-language summary) that describes everything the system does, including that what they mark and the filters they write can reveal their political views. Missing, outdated or withdrawn acceptance blocks reading, filtering, capture and transfers, not existing-data erasure or retention controls. There is no other agreement; data leaves the user's devices only by a transfer confirmed each time (REQ-TRANSFER-CONSENT). The app shows the license notices and states that model results can be wrong ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)). |
| REQ-FREE | unpolar is free to download and use, permanently. Filtering, inference, model choice, model import, self-hosted fine-tuning and derivation never require payment or an account; Premium managed fine-tuning is the only paid offer. |
| REQ-MODEL-ATOMIC | Switching or rolling back a model activates a compatible model weights file, tokenizer, calibration file and runtime tuple atomically; a failed activation keeps the previous tuple. |
| REQ-ONE-TRAINING | Each starting model and personal adaptation that unpolar's pipeline produces is trained once, on the Mac model. Every iPhone and iPad model that pipeline produces is derived from a trained Mac model and keeps its architecture: the same decoder weights with a trimmed vocabulary, or a student distilled from the Mac model's answers. It records its parent and is never trained on labels itself. |
| REQ-MEASURED-RELEASE | Every model that unpolar's training pipeline trains (a dataset-tuned starting model, a personal model, and the iPhone and iPad model derived from either) is measured before release against its original: the starting model the run trained from, on the same profile. The measurement uses only labels that exist before the run and that nobody assigns for it: examples kept out of training and calibration (for a personal model, complete pairs of the user's own marks and the OK samples collected with them), and the published labels of an approved public test suite that no model is trained on. The pipeline releases a trained model only when the measurement shows, at a fixed confidence and within a fixed margin, that it is no worse than its original; it writes no release for a model that fails that test or that it could not measure, says which statistic failed, and has no override. This holds for the project's runs, self-hosted runs and Premium alike. Each released model carries its measurement record, which the app shows; importing a model never requires one (REQ-USER-MODELS), and a model's answers remain predictions ([section 8.9](08-ml-architecture.md#89-measurement-against-the-original), [ADR-0047](adr/0047-measured-training-and-premium-model-history.md)). |
| REQ-MODEL-COMPARISON | A training run that is given earlier releases the same pipeline trained for the same user (in Premium, every release it delivered to that user and still keeps; in a self-hosted run, the release files the user passes) measures each of them that qualifies (section 8.9) and the new model on the same test examples and the same public test suite, and reports for each gated statistic whether the new model is better, worse or not distinguishable at a fixed confidence. A release that does not qualify, or cannot be measured, is reported as not compared and never stops the run. It names the previous release and the earlier release that measured best. The comparison is written into the measurement record and the run report, which the app shows. It never decides whether a model is released (REQ-MEASURED-RELEASE), imported (REQ-USER-MODELS) or activated (REQ-PREMIUM-MODEL-HISTORY) ([section 8.9](08-ml-architecture.md#89-measurement-against-the-original), [ADR-0048](adr/0048-compare-with-earlier-releases.md)). |
| REQ-COMMERCIAL-USE | Every model, dataset and corpus that the app ships, or that the project's training or derivation runs read, is usable commercially as published, with nobody's approval, and is approved in the license register ([section 14](14-licensing-strategy.md#commercial-use-register)). Anything that would need a legal opinion, a third party's statement or a conditional statutory exception is excluded. |
| REQ-EFFICIENCY | unpolar does not noticeably drain the battery or slow browsing: per-item latency for the active filters stays within the owner's 5 s at p95 on every required device, and memory, energy and Safari responsiveness within measured per-device budgets ([section 29](29-device-performance.md)); a post undecided when the user's timeout runs out stays visible, only the posts seen most recently are asked, and the user sets the timeout, that number of posts and the result cache size within hard limits ([section 29.9.1](29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache), [ADR-0057](adr/0057-five-seconds-per-post.md)). |
| REQ-RUNTIME-PROMPTS | No model carries a baked task: every request is built at run time from the active filters in basal's prompt format 2, with the item text as the state and one filter's question and answer options, and the answer is read from the option codes. The item text is bounded only by the capture window, never shortened for speed, and every model that can be activated holds the longest allowed filter's prompt with a state at that window, so no filter is ever cut to fit. When the device is slow, unpolar delays, pauses or leaves items visible; it never skips a filter or shortens a question ([section 30.5](30-inference-placement.md#305-filters-at-inference)). |
| REQ-BASAL-MODELS | unpolar ships, runs, fine-tunes and derives only basal models: basal models as published, and models derived from one with the same architecture, tokenizer family and prompt format (an adapter fused into its weights, a trimmed vocabulary or a distilled student) whose lineage names its basal base. On the device the app runs basal's prompt-format-2 contract in its own Swift runtime, verified against the basal engine; off the device, fine-tuning and calibration use the basal engine's own tools ([ADR-0032](adr/0032-basal-runtime-prompts.md)). |
| REQ-DEVICE-FLOOR | The App Store offers unpolar only on Apple silicon Macs and on iPhones and iPads at Apple's gaming performance tier (iPhone 15 Pro class and later, M1 and later iPads), with deployment target 26.0. The restriction is made only through store settings: the app never checks the device or shows a not-supported message after install. Caps and budgets are measured on the floor devices (iPhone Air, iPad Air M3, MacBook Air M4). |
| REQ-OPEN-SOURCE | All unpolar code is open source under Apache-2.0, in the product, inference, sites and training repositories, except Premium (the managed training service and the in-app Premium package), which is closed. The app built from the product repository and the inference and sites repositories it pins is complete without Premium and without the training repository ([ADR-0036](adr/0036-separate-training-repository.md), [ADR-0037](adr/0037-inference-repository.md), [ADR-0038](adr/0038-site-plugins-repository.md)). |
| REQ-PREMIUM-SAME-TOOLS | Premium trains with the same open-source framework, the same measurement against the original (REQ-MEASURED-RELEASE) and the same device checks as self-hosted training, and delivers the resulting models with their trained and suggested filters and their measurement records; it adds no measurement, margin or model choice of its own. It keeps the data a user uploaded, the releases it delivered to that user and the reports of its runs, until the user asks from the app for their removal; the weights of a model it withheld are deleted when the run ends. |
| REQ-PREMIUM-MODEL-HISTORY | A Premium user sees in the app every model release Premium delivered to them and still keeps, each with its date, trained filters and measurement record, and can activate any of them on each device, including one that measured lower than another or than the model the device runs. The app also shows, from the newest run, how each kept release measured on the same test examples as the newest model, and which earlier release is the previous and which measured best (REQ-MODEL-COMPARISON). Premium neither activates nor withholds a delivered release because of how it measured against another delivered release; activation stays explicit, per device and atomic (REQ-MODEL-ATOMIC). A model withheld under REQ-MEASURED-RELEASE was never delivered and is not in the history. The user can remove one release or all of them; the digest and values that later records hold about a removed release stay until those are removed too ([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model) rule 8). |
| REQ-USER-MODELS | Users can fine-tune basal models themselves with the open-source tools on hardware they control and import their own basal-derived models into the app. The user chooses the Mac model and the iPhone and iPad model independently; a user's iPhone and iPad model need not be derived from their Mac model. The app accepts any model that passes the same device checks as the project's and Premium's models: the basal decision contract and its conformance fixtures (REQ-BASAL-MODELS), the profile caps and runtime envelope, numerical validity, and the manifest and signature checks. Those checks are published as one versioned model import contract by the inference repository, which the product and the separate training repository pin and run; the app repeats every check on the device, so no producer, fork or report widens what a device accepts ([ADR-0036](adr/0036-separate-training-repository.md), [ADR-0037](adr/0037-inference-repository.md)). The app says that the framework exists and how to use it ([section 30](30-inference-placement.md), [section 8.11](08-ml-architecture.md#811-open-source-training-framework)). |

## 2.1 The two operating modes

**[user requirement, 2026-11-11]** unpolar is free, permanently (REQ-FREE).
Everything except Premium is open source under Apache-2.0: Apple apps, Safari
extensions, synchronization and shared contracts in `et/unpolar/unpolar`, the
decision engine and the model import contract in
`et/unpolar/unpolar-inference`, the site plugins and published site documents
in `et/unpolar/unpolar-sites`, and the training and derivation tools in
`et/unpolar/unpolar-training` (REQ-OPEN-SOURCE,
[ADR-0027](adr/0027-free-app-closed-premium-service.md),
[ADR-0036](adr/0036-separate-training-repository.md),
[ADR-0037](adr/0037-inference-repository.md),
[ADR-0038](adr/0038-site-plugins-repository.md)). All Premium code,
the service and its in-app part, is closed so it cannot be copied and resold,
and Premium is built only after releases R1 and R2 are complete. There are two
operating modes. The application must remain fully usable without our
commercial infrastructure, and a user who never pays loses nothing except
managed training.

### Mode A: Community / Self-Hosted (intended V1)

The user installs the app and extension, collects their own feedback if they choose to, syncs with
their **own** Apple account, and optionally trains or fine-tunes models on
**hardware they control**, following section 2.0. They transfer trained artifacts
to their own devices and run **fully local** inference. They write filters,
choose sites and models, and can revert settings and model versions.

Clustering, matching and training run on a private machine or self-hosted
server: an Apple silicon Mac, or Linux with a GPU. The framework is its own
public repository, `et/unpolar/unpolar-training`, pinned to the model import
contract that `et/unpolar/unpolar-inference` publishes
([ADR-0036](adr/0036-separate-training-repository.md),
[ADR-0037](adr/0037-inference-repository.md)). Training never runs on an
iPhone or iPad and uses **no** Apple-specific training technology; the device
checks and packaging need a Mac and the pinned inference repository, because
they run the same decision runtime as the app, and the scrub needs Apple's data
detector and name tagger ([section 8.11](08-ml-architecture.md#811-open-source-training-framework)). Model
publication and installation may be **manual**. V1 requires **no** account with
us, **no** commercial backend, and **no** subscription. Users may publish or
share their models wherever they choose, for example on Hugging Face, and
import any model that meets the contract in section 30 (REQ-USER-MODELS).

### Mode B: Managed Premium (after R1 and R2, closed source)

Later, a user may **opt in** to buy managed training: they explicitly send
selected training data to our cloud, we train or fine-tune a personalized model on
our infrastructure, and they download and install it, continuing to run inference
**locally**. They can revert to earlier models, stop sharing, and request
deletion of uploaded data.

**[design choice]** Premium fine-tunes the user's Mac model on their consented
data and filters, then derives the iPhone and iPad model from that fine-tuned
model, so the user receives a personalized model on every device
([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model)). Each
model is measured against the original by the same framework a self-hosted
run uses, and is delivered only when it passes that measurement
(REQ-MEASURED-RELEASE). A release is delivered with its trained and suggested
filters and its measurement records, and the user activates it explicitly on
each device (REQ-PREMIUM-SAME-TOOLS, 8.10 rule 8). Premium keeps every release
it delivered, and the user can activate any of them again, including one that
measured lower than another (REQ-PREMIUM-MODEL-HISTORY). Each run compares
the new model with every kept release on the same test pairs and reports the
result; the comparison decides nothing (REQ-MODEL-COMPARISON). Every input to the
Premium pipeline is approved for commercial use in the license register
(REQ-COMMERCIAL-USE).

Premium changes **where training occurs, not where inference occurs**. The
training and derivation pipeline it runs is the same open-source pipeline users
can run themselves; the closed part is the managed service around it (ingest,
orchestration, compute, delivery, billing). Users remain free to self-host
instead of paying. The subscription pays for **managed compute,
infrastructure, and convenience**.

## 2.2 The boundary that lets both modes share one app

The single most important business-architecture decision is that **the domain
model, the training input format, the model artifact format, and the on-device
inference interface do not depend on which provider produced the model.** There is
one logical training workflow with pluggable **execution providers**:

- **Self-hosted training provider** (V1).
- **Managed cloud training provider** (future).

Two small, stable contracts carry this, and no more (we do **not** build a generic
provider framework in V1):

- `TrainingExportSink`: where the app sends the aggregated training dataset,
  built from the iCloud-synced snapshot, or this device's rows when the user
  turned sync off ([section 10](10-critical-data-flows.md#capture-synchronize-and-export)).
  V1 implementations: a user-defined HTTPS endpoint, iCloud Drive, or a file.
  Future: our managed ingest endpoint (opt-in).
- `ModelArtifactSource`: where the app imports a finished model artifact. V1
  implementations: file import / AirDrop / iCloud Drive, a user-defined HTTPS URL,
  or an optional private Hugging Face repo. Future: our managed artifact endpoint.

```text
Legend: [ ] stable contract   { } V1 provider   (( )) future provider

                      +-----------------------------+
   app state  ------> | [TrainingExportSink]        |
   (iCloud-aggregated)| {user HTTPS endpoint}       |
                      | {iCloud Drive} {file}       |
                      | ((managed ingest, opt-in))  |
                      +-------------+---------------+
                                    |
                     training (self-hosted V1 / managed future)
                                    v
                      +-----------------------------+
   on-device    <---- | [ModelArtifactSource]       |
   inference          | {file / AirDrop / iCloud}   |
   (unchanged)        | {user HTTPS URL}            |
                      | {private Hugging Face}      |
                      | ((managed artifact, opt-in))|
                      +-----------------------------+
```

Because inference consumes the **same** artifact format regardless of origin,
there is **one** inference implementation. Premium is "just another provider pair"
behind these two contracts. (See [section 7](07-module-catalog-contracts.md).)

## 2.3 What is V1, an interface, or future-only

V1 means "no premium services" (REQ-FREE); it is delivered in releases R1 and R2
([section 25.4](25-roadmap.md#254-releases-after-bootstrap)).
The table below describes the complete V1 target, not the R1 feature set.
Requirement portions and their delivery gates follow that release matrix.

| Element | Status |
|---|---|
| On-device inference, user filters and their filter gates, policy, bundled and imported site plugins with per-site choice, sync | **V1 component** |
| Self-hosted training (the open-source framework in `et/unpolar/unpolar-training`: clustering, matching clusters to filters, basal fine-tuning and calibration of the Mac model), derivation of the iOS model, measurement of both against the original and their comparison with the user's earlier releases | **V1 component**, in its own repository |
| `TrainingExportSink`, `ModelArtifactSource`, model/dataset metadata schema | **V1 interface** (must exist in V1 to preserve future compatibility) |
| Managed ingest endpoint, managed training pipeline, billing, auth backend | **Future only** (placeholder; not implemented in V1) |
| Automatic retrain triggers, data-window rollover orchestration, the history of delivered releases | **Future only** (Premium) |

No premium-specific service, billing, auth backend, cloud pipeline, or commercial
infrastructure is implemented in V1. Opening an account or subscribing must never
auto-upload browsing data; Premium data flow begins **only** after explicit,
separate opt-in. (See [section 9](09-data-architecture.md#persistence-and-egress-policy).)

## 2.4 Premium orchestration (future context only)

When Premium exists, it adds an orchestration policy on top of the same contracts:

- **Automatic trigger**: export + retrain when enough new rows were collected
  since the last training.
- **Manual trigger**: up to N times per month.
- **Dataset revision**: each fine-tune pins the **dataset revision** it used
  ([section 11](11-versioning-architecture.md)); the next round trains on the
  provider's retained eligible uploads, excluding provider-confirmed deletions.
  Local retention does not recall completed uploads
  ([section 9](09-data-architecture.md#retention-policy)).
- **Same tools, measured releases**: each model is measured against the
  original and withheld when it fails that measurement
  (REQ-MEASURED-RELEASE); a release is delivered with its trained and
  suggested filters and its measurement records; uploaded data, delivered
  releases and run reports are kept until the user asks for their removal
  (REQ-PREMIUM-SAME-TOOLS).
- **Model history**: the app lists every release Premium delivered and still
  keeps, and the user can activate any of them on each device
  (REQ-PREMIUM-MODEL-HISTORY).
- **Comparison with earlier releases**: each run reports whether the new
  model is better, worse or not distinguishable from the previous release
  and from the one that measured best, on the same test pairs
  (REQ-MODEL-COMPARISON).

This orchestration is **not** built in V1. V1 is entirely manual (the user presses
Export, trains, and imports). It is described here only to show that the dataset
revision model already accommodates it with no restructuring.
