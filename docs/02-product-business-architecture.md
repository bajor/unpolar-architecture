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

**[user requirement, 2027-01-01 UTC; [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
**Project goal:** technical reputation earned through the best achievable
on-device inference performance on **iOS/iPadOS and macOS**. Revenue is not a
goal. The core story for the project and the June 2027 Data Science Summit
(DSS) talk is: *"A decision model inside a Safari extension on iPad, within the
124 MiB limit, with every optimization measured."*

Starting point on `iPad Air M3` (`iPad15,3`), `SafariWebExtensionHandler`,
`pico-t` (`Q8_0`, `n_ubatch = 64`), 256-token state
([M-2026-12-09](measurements/2026-12-09-review-measurements/index.md)):
- post prefill: **`967.08 ms`** (~`967 ms`, **[measured]**);
- per question: **`192.51 ms`** (`192.5 ms` median, **[measured]**);
- 3 questions: **`1,544.61 ms`** (~`1,545 ms`, **[computed from measured `M-2026-12-09`]**);
- peak footprint: **`107.89 MiB`** (**[measured]**, under the `124 MiB` cap
  and `180.00 MiB` Jetsam limit).
Prefill accounts for **`~62.6%`** (~`63%`, **[computed]**) of a 3-question
item. A `2x` faster prefill (`483.5 ms`) would yield **`~1,061 ms`**
(~`1,060 ms`, `-31.3%`, **[computed, not measured]**). This is the initial R2
research hypothesis, not a settled conclusion.

**Guiding principle — primitives and extensibility [guidance, no gate; user
requirement, 2027-01-01 UTC]:**
- Build on small primitives with clear contracts: **site**, **filter**,
  **model**, and **engine**. Anyone should be able to add any website, write a
  filter for it easily, and plug in any dense model that satisfies the device
  limits and decision contract.
- Keep the engine behind one boundary (`DecisionEngine` / `DecisionKit`) so it
  can later be replaced or extended. As an independent, reusable open-source
  component for memory-constrained Apple decision inference (`<= 124 MiB`,
  prefill + option-logit scoring with zero token generation), the engine carries
  its own brand name **`plimsoll`** — named after the Plimsoll load line for
  staying safely below the iOS `Jetsam` limit (**[user requirement, 2027-01-02 UTC]**;
  hosted at `github.com/bajor/unpolar-inference` during R1 so R1 pins and cards
  remain unchanged, with standalone repository renaming/packaging deferred until
  after R1).
- Use this guidance to choose between concrete designs. It never justifies
  speculative abstractions, extra backends, or future-proofing cards. When in
  conflict, **performance wins**.

**[user requirement, 2027-01-01 UTC]** Exactly **three** releases are planned
(no releases exist after R3;
[section 25.4](25-roadmap.md#254-releases-after-bootstrap),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)):
- **R1** (unchanged): local inference filtering on iOS/iPadOS and macOS Safari
  with uniform removable bundled site defaults (`x`, `instagram`), user-pasted
  declarative site documents, and `(i)` AI authoring instructions
  ([ADR-0055](adr/0055-inference-only.md),
  [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md),
  [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)).
- **R2 — Performance research:** reports, standalone `plimsoll` library
  documentation, and pre-push/CI docs verification skills (zero product or
  engine runtime code changes) identifying where time and memory go
  (`O01`–`O04`, `O13`), reviewing
  `github.com/bajor/open-source-inference-engines` (`R2-01`), documenting
  `plimsoll` as an external Apple library (deep-dive visual style + monochrome
  SVGs) with `optimizations/<NN>-<id>/` subfolders + 6-family metrics catalog +
  5 global SVG charts and four pre-push/CI skills (`OPT-METRICS-01`,
  `DOCS-OPT-01`, `DOCS-SYNC-01`, `DOCS-VISUAL-01`) (`R2-03`), and
  producing an owner-approved final ranking report with an evidence-backed
  recommendation on whether to build a Rust engine (`R2-02`).
- **R3 — Decision and optimizations:** opens with an owner decision on whether
  to build a Rust engine or optimize `llama.cpp` (`R3-DEC-01`, recorded in an
  ADR) and backlog reconciliation (`R3-DEC-02`), executes the R2-ranked Apple
  inference optimization experiments (`O05`–`O08`, `O10`, `O11`, `O12a`–`O12d`,
  `O12`, `O14`, `O15`; screened on `homelab`, accepted only after physical
  Apple measurement), and adds custom dense model import (BYOM, gated by
  `BYOM-01`, [section 36](36-custom-model-verification-and-import.md)) and
  optional Core ML ANE (`ANE-01`) **after** optimizations (`O15`) so they never
  block the June 2027 DSS talk.

All releases are 100% free and open source (Apache-2.0). No release has paid or
Premium features, subscriptions, user data collection or telemetry, iCloud
sync, model training or fine-tuning, or non-Apple product platforms (no CUDA,
Windows, Android, Chrome, Firefox, or Linux product builds; Linux `homelab` is
a test/CI/tooling host only)
([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

**[user requirement, 2026-12-28 UTC]** <https://unpolar.app/> is the main
entry point for downloads. Link to the App Store once the app is published
there.

**[user requirement, 2026-12-10 UTC]** R1 ends with an authorized **external
TestFlight beta release** and **testing invitations published on the project
website** (`https://unpolar.app/` via static Apple TestFlight
invitation links without signup forms or email collection), rather than public
App Store submission; public App Store publication moves after R1
([ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)).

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
domains of the sites they run on. The user adds a website by choosing its
plugin, the bundled default the project ships for that site or a site document
they import, and gives it filters. On a page, inference asks only the filter of
that page's domain ([ADR-0039](adr/0039-filters-attach-to-sites.md)). Until
2026-11-29 this paragraph also let one filter be attached to several sites and
gave a site up to 10 filters; the two requirements below replace that, and
[ADR-0042](adr/0042-site-filters-with-answer-choices.md) and
[ADR-0045](adr/0045-one-filter-per-domain.md) record why.

**[user requirement, 2026-11-29]** Each question has 2 to 5 answer choices,
which the user can edit; the user edits the question and selects which
answers dim an item, one or several. Changing which answers dim, or the
threshold, reuses the probabilities already computed; changing the question
or its answer choices asks the model again. Reordering the answers keeps the
user's selection ([ADR-0042](adr/0042-site-filters-with-answer-choices.md)).

**[user requirement, 2026-12-07]** The sum-and-threshold rule stays, not
the highest-answer rule. The user sets the threshold for each question in
the editor, beside an information button that explains it. Each question
must have at least one answer switched to dim and at least one not to dim;
an invalid question prevents saving the filter, including on the Mac
([ADR-0060](adr/0060-summed-dim-probability-and-threshold-help.md)).

**[user requirement, 2026-11-29, amended 2026-12-05, 2026-12-06 and 2026-12-10]** A
domain has at most one filter: `www.example.com` and `example.com` are one
domain, `example.com`, and it cannot have two filters. A user who wants a new
filter for a domain that has one replaces it. Every site on that domain asks
that filter. On iPhone and iPad a domain's filter holds up to **three**
questions; on the Mac it holds up to **nine** ([ADR-0066](adr/0066-three-ios-nine-macos-questions.md),
amending [ADR-0045](adr/0045-one-filter-per-domain.md)). An information button
in the editor says why on each platform and that each additional question makes
filtering slower (with early exit as soon as one covers the post). Filters
never sync through iCloud: each device keeps the filters written on it, because
the Mac and the iPhone run models that give one filter different probabilities
([ADR-0056](adr/0056-filters-stay-on-their-device.md)).

**[user requirement, 2026-11-27, amended 2026-12-05 and 2026-12-06]** R1
supports only English and Polish: its filters, limits, vocabulary trim and
measurements are made for these two languages, and for no other. A filter's
question and answers are written in English or Polish and limited by their
number of characters; saving a filter with a character outside the English and
Polish set is refused with the reason. The storage window and the filter limits
are decided at Polish input lengths, the more costly of the two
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
times more. **[user requirement, 2026-12-07]** The editor also shows the
post-token allowance left by each draft question and its answers in either
Polish or English. The help explains the supported languages and why the same
character count can cost different numbers of tokens. See
[section 30.5](30-inference-placement.md#305-filters-at-inference).

**[user requirement, 2026-12-06, amended 2026-12-07, 2026-12-09 and 2026-12-30]**
Deciding one post takes at most 5 s at p95 on every supported device at R1
defaults, measured per post in a sustained scroll session. The visible posts go
first (up to `maxVisibleItems`); right after them the nearest `lookaheadItems`
posts below the screen (`3` by default, fewer if `windowItems` is smaller), so
a post scrolls into view already dimmed or not; while the engine is idle it
decides further posts below the screen up to `windowItems` (`10` by default;
`0` disables off-screen prefetch). Every post that went through inference is
remembered, dimmed or not (unless cache is set to `0`), so a post seen again
calls no inference. After the timeout (`5 s` default, `1–60 s`), queued work
for that sighting expires. Under the default `lateDecisionAction`
(`keepVisibleCacheOnly`), a result finishing after a visible post's timeout
enters the cache without dimming the post already visible past the timeout;
users may switch to `dimWhenReady` to dim late in-flight completions while the
sighting stays current. Settings places all seven device-local `DecisionSettings`
controls under **Settings → Advanced** with accessible explanations, a
confirmation-gated **Reset to defaults** button, and zero-overhead local
**Tuning Stats** (`Sensitive/inference-stats-g<N>.json`, aggregate operational
counters with zero browsing content, domains, or timestamps)
([section 29.9.1](29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache),
[section 29.10](29-device-performance.md#2910-field-data-without-telemetry-and-local-tuning-statistics),
[ADR-0057](adr/0057-five-seconds-per-post.md),
[ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)).

**[user requirement, 2026-12-21 UTC; amended 2027-01-01 UTC by ADR-0101]**
Across every release (**R1–R3**), unpolar has zero paid features, zero
developer data collection, zero billing, zero telemetry, zero iCloud sync, and
zero model training or fine-tuning. The app keeps no browsed content beyond the
decision cache.
In **R3**, after optimizations (`O15`) and `BYOM-01` close, any user can plug
in **any custom dense model** (not only `basal`) on iOS/iPadOS and macOS
provided it passes the device, memory, file-size, context, latency, safety and
decision-contract criteria of
[section 36](36-custom-model-verification-and-import.md) (gated by
[BYOM-01](r2-delivery/tasks/BYOM-01-custom-model-verification-architecture.md);
[ADR-0071](adr/0071-r2-custom-model-import-and-free-local-collection-export.md)).
Every model the app runs is dense: a mixture-of-experts model is refused at
import **[user requirement, 2026-12-24]**
([ADR-0082](adr/0082-dense-models-only-no-moe.md)).

### Model choice

1. **Bundled or custom model:** stock basal without unpolar fine-tuning
   (`basal-omni-pico` on Mac and `pico-t` on iPhone and iPad, the R1 defaults);
   or, in R3 after `O15` and `BYOM-01`, **any compatible dense model**
   (basal-derived or non-basal) the user obtained elsewhere that passes the
   qualification criteria of
   [section 36](36-custom-model-verification-and-import.md)
   (`REQ-USER-MODELS`). Stock basal is already pretrained; no choice is
   neutral or free of prior assumptions. All are first-class choices, not
   fallback modes. Project-shipped defaults follow `REQ-BASAL-MODELS`.
2. **Choice on each device [user requirement, 2026-12-21]:** the user picks
   in the app which of these models each device runs, activates it
   atomically and can roll back (`REQ-MODEL-CHOICE`, `REQ-MODEL-ATOMIC`). The
   app downloads no model: an imported model reaches it only as a file the user
   imports through the file picker, AirDrop or the iCloud Drive file picker.

### Open model tuning (withdrawn)

<a id="open-model-tuning-r6"></a>

**Withdrawn, 2027-01-01 UTC ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).**
Open model tuning and personal fine-tuning are withdrawn completely. R1's
weight-preserving vocabulary trim and single-step quantization of `pico-t`
([ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md))
is not training and stays unchanged in R1.

### Filters on a page

<a id="collected-data-filters-and-the-single-feedback-action"></a>

**[user requirement, 2026-11-14, amended 2026-11-20, 2026-11-30, 2026-12-21
and 2027-01-01]** Nobody labels data for unpolar. The user writes the filters
and their thresholds, and nobody else does
([ADR-0033](adr/0033-user-filters-with-gates.md)).

On a page, the active model is asked, about each visible item, the question
of the filter of that page's domain, when it is on. As soon as the
probability of the filter's hiding answers is above its threshold, unpolar
covers the item (dims or blurs it), says which filter covered it, and the
user can reveal it.

### Sites the user filters

**[user requirement, 2026-11-13; amended 2026-12-08 and 2026-12-30]** unpolar
filters a website only through a site adapter written for it, at most one
active adapter per registrable domain. R1 bundles `x` and `instagram` as
uniform removable defaults with **Restore defaults**
([ADR-0062](adr/0062-r1-bundles-x-and-instagram.md),
[ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)),
and lets the user paste a declarative JSON site document for any website,
supported by an in-app `(i)` AI authoring sheet (`URL-01`). The user chooses
which sites are filtered and turns each one on or off separately, in the Safari
extension's popup or in the app; one more switch turns all filtering off.
Turning a site off is as easy as turning it on and applies to open pages at
once from the popup, and from the app as soon as Safari returns to the
foreground **[amended 2026-11-14, accepted by the owner: the app cannot push to
the extension]**. Design: [section 6](06-plugin-architecture.md#choosing-sites).

Acceptance criteria for the extension and the app:

- The popup shows the current tab's site first with its switch, then every
  supported site with its switch, its status and what unpolar reads there; the
  app's Settings shows the same list.
- On a site that is off, or while filtering is off, unpolar reads, classifies
  and dims nothing; turning a site off reveals that site's dimmed content on
  open pages at once from the popup, and from the app before the page next
  dims anything after Safari returns to the foreground.
- Defaults follow `REQ-SITE-CHOICE`, with the fresh-install, denied-permission
  and upgrade cases in
  [section 6](06-plugin-architecture.md#compatibility-and-resilience); when
  Safari denies a site that is on, or a site has no active filter, the
  popup and the app say so.
- A bundled site plugin is reviewed code in the signed extension; an imported
  one is a declarative document the user pastes. The app downloads neither, and
  no imported text is executed as code.
- Let the user paste, validate, preview, switch on or off and remove an
  imported site document (and remove/restore bundled defaults), with its name
  taken from the document and no rename (`REQ-IMPORTED-SITES`).

### Settings on every device

**No sync in any release ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)):**
R1 keeps each device's sites and filters on that device. Filters and settings
stay on their device in R2 and R3 too
([ADR-0056](adr/0056-filters-stay-on-their-device.md)).

**[user requirement, 2026-12-07; extended 2026-12-09; amended 2026-12-11 and
2026-12-21]** Sites, filters, settings and model choices stay on each device.
Nothing syncs in any release, and no release uses iCloud sync
(`REQ-CONFIG-SYNC`, [ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)).

### Apple app acceptance criteria

**[2026-12-06; updated 2027-01-01]** In R1 the filter, site, bundled-default,
and mandatory-agreement criteria apply; custom model import applies in R3 after
optimizations (`O15` and `BYOM-01`,
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).

- Let the user write, edit, replace, switch on or off and delete one filter
  for each domain, refuse a second one for that domain, edit each filter's
  question and its 2 to 5 answers, choose one or several answers that hide an
  item, try a filter before saving it on text they type or paste, which is kept
  in memory only, and see which filter covered an item (`REQ-USER-FILTERS`).
- Allow the bundled default model without any account or payment.
- In R3 (`BYOM`), import a compliant dense model the user obtained elsewhere
  (file picker, AirDrop or iCloud Drive file picker), validate it and activate
  it; no account, payment or approval from us, and no download by the app.
- Show the Mac model and the iPhone and iPad model separately, each with its
  provenance, and let the user choose and roll back each one
  (`REQ-MODEL-CHOICE`, `REQ-USER-MODELS`).
- Show one mandatory agreement before first use and block reading and
  filtering until accepted (31.5).

### Stable requirement references

**[design choice, 2026-11-20; R1 defaults locked by ADR-0055, ADR-0064, ADR-0067]**
`basal-omni-pico` does not fit the iPhone and iPad handler as published ([section 30.3](30-inference-placement.md#303-ios-and-ipados-profile-ios-decision)).
The iOS/iPadOS default `pico-t` is derived once from the Mac default
`basal-omni-pico` by weight-preserving vocabulary trim (and single-step
quantization in late R1 per
[ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)),
keeping pico's architecture
([section 8.10](08-ml-architecture.md#810-one-training-derived-ios-model),
[ADR-0025](adr/0025-one-training-derived-ios-model.md),
[ADR-0032](adr/0032-basal-runtime-prompts.md)). `REQ-MODEL-CHOICE`'s "stock
basal" therefore means stock pico on Mac and its derived `pico-t` on iOS. The
Mac stock model is pico unchanged: the app asks it the user's filters at run
time, so no question, adapter or head is baked into it.

This table is the only definition of requirement IDs. Tests carry these IDs as
tags and the `TRACE-01` gate ([section 20](20-enforcement.md)) fails when an ID
has no tagged test or a test uses an unknown ID. They do not claim implemented
behavior. Release order is in [section 25.4](25-roadmap.md#254-releases-after-bootstrap),
and the executable R1 portion-to-owner, gate, and task mapping lives in
[r1-delivery-contract.md](r1-delivery/r1-delivery-contract.md) and
[r1-delivery-contract.yaml](specs/r1-delivery-contract.yaml) without redefining
any ID below.

| ID | Required behavior |
|---|---|
| REQ-AGENCY | The user controls and can disable their own filters; the authors impose no universal censor and preset no filter. |
| REQ-MODEL-CHOICE | The bundled stock defaults (R1) and compliant imported dense models (R3 after `O15` and `BYOM-01`, `REQ-USER-MODELS`) are complete choices; the user chooses in the app, separately on each device, which one runs. Across every release a model file reaches the app only as a file the user imports, never by a download the app makes ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)). |
| REQ-PERSONAL-OPTIN | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy personal adaptation on a user's data. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-MINUS-UNDO | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy minus and undo controls and OK samples. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-PREMIUM-DATA-TRAINING | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy Premium cloud training, provider upload, billing and delivered-model history. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-COLLECTION-CHOICE | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy collection choice. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-REVEAL-PRECEDENCE | Content stays revealable; stale results cannot override later reveal/disable decisions. |
| REQ-SITE-CHOICE | The user chooses which supported sites unpolar filters. Across bundled defaults (`x`, `instagram`) and user-pasted site documents, each registrable domain holds at most one active site adapter, and every site on the list — including bundled defaults — can be switched on/off or removed uniformly as a primitive; **Restore defaults** restores bundled defaults (after confirming replacement of any colliding imported site for those default domains without removing other imported sites or any saved domain filters). Each active site is turned on or off separately, in the extension popup or the app, and starts on by default: a bundled site on fresh install, a restored default, and a successfully imported site all start on. An explicit choice to turn a site off is kept through updates. Removing a site frees its registrable domain(s) and drops its stored off choice without deleting the domain's filter questions. A site that is on runs only while the agreement is accepted, filtering is on and Safari allows unpolar on that site; a site that is on with no active filter dims nothing. On a site that is off, removed, or while filtering is off, unpolar reads, classifies and dims nothing, and turning off or removing a site reveals its dimmed content on open pages: at once when done in the extension popup, and, when done in the app, before the page next dims anything after Safari returns to the foreground. A bundled site plugin is reviewed code in the signed extension; an imported one is a declarative JSON document the user pastes (`REQ-IMPORTED-SITES`). The app downloads neither ([section 6](06-plugin-architecture.md#choosing-sites), [ADR-0041](adr/0041-sites-on-by-default.md), [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)). |
| REQ-IMPORTED-SITES | In **R1+** ([ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)), the user can add or replace a site adapter for any domain (including replacing a removed bundled default) by pasting one declarative JSON site document into the app, and in no other way: the app fetches nothing, updates nothing, keeps no index of documents, and no imported text is evaluated, compiled or injected as code; bundled code in the extension interprets it. An accessible **`(i)`** help sheet provides a one-tap local **"Copy AI instructions"** button (`URL-01`, pointing to pinned repository docs so an AI assistant can generate a valid pasteable document), step-by-step paste and Safari-access setup instructions, and the one-adapter-per-domain rule. The app decodes the document strictly, enforces the fields, limits and selector grammar of [section 6](06-plugin-architecture.md#the-site-document), refuses any document whose resolved `RegistrableDomain` is already owned by an active bundled or imported site (naming the colliding site to remove first), shows the name, every pattern, every selector and the digest with the statement that the app checked the document's format and not where it came from, and saves it only after the user confirms. The name comes from the document and the user cannot change it; identity is the document's SHA-256, so changed text is a different site. An imported site starts on (`REQ-SITE-CHOICE`), needs Safari's access for its own hosts, and is then read and filtered exactly like a bundled one. Removing any site (bundled or imported) reveals what it dimmed and preserves the domain's saved filter questions (inactive until another adapter covers that domain). The project publishes the format guide and fixture example in its sites repository, where the app's pinned link and AI prompt point; publishing one presets no filter, because a document only says which page elements are read ([ADR-0035](adr/0035-imported-site-plugins.md), [ADR-0038](adr/0038-site-plugins-repository.md), [ADR-0086](adr/0086-in-app-ai-authoring-prompts-and-url-freshness.md), [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)). |
| REQ-SYSTEM-LABELING | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)): Turning a user's collected rows into training examples and suggested filters. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-USER-FILTERS | The user writes their own filters for the domains of their sites. A registrable domain, the host's public suffix plus one label (`www.example.com` gives `example.com`), has 0 or 1 filter, on every platform, holding up to **three** questions on iPhone and iPad and up to **nine** on the Mac ([ADR-0066](adr/0066-three-ios-nine-macos-questions.md)), kept on the device that runs it and never synced ([ADR-0056](adr/0056-filters-stay-on-their-device.md)): a second filter for a domain is refused, naming the one it holds, and the user may replace that one after confirming ([section 30.5](30-inference-placement.md#305-filters-at-inference), [ADR-0045](adr/0045-one-filter-per-domain.md)). Each question is written in the user's words with 2 to 5 answer choices the user edits, the answers that hide an item, one or several, and a threshold ([ADR-0042](adr/0042-site-filters-with-answer-choices.md)). Every visible item on a site that is on is asked the questions of its page's domain's filter in order when that filter is on, stopping early as soon as one covers it; an item is covered when, for any question, the probability of its hiding answers is above its threshold, and the app shows which filter and question covered it. The app starts with no filter; the app presets and imposes no filter and offers example filters only as editable templates. A change of the hiding answers or the threshold applies without new inference, a change of the question or of its answer choices is asked again, and reordering the answers keeps the hiding answers ([ADR-0033](adr/0033-user-filters-with-gates.md), [ADR-0042](adr/0042-site-filters-with-answer-choices.md)). |
| REQ-CONFIG-SYNC | Nothing syncs, in any release: no CloudKit container, entitlement, subscription, record type or sync setting, and no agreement mentions iCloud sync. Site switches, imported site documents, filters, decision settings and model choices stay on the device where they were set. Choosing a model file from iCloud Drive in the system file picker is not sync ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)). |
| REQ-LOCAL-INFERENCE | Runtime inference stays on the user's supported Apple device and fails open when unavailable. |
| REQ-DETERMINISTIC-INFERENCE | **Withdrawn** ([ADR-0083](adr/0083-withdraw-deterministic-inference.md)): Bit-identical repeated inference readouts on one device. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-ENCRYPTED-TRANSIT | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy encrypted transit of training exports and provider traffic. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-TRANSFER-CONSENT | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy consent to transfer collected data to an external provider. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-PII-REDACTION | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Scrub of project training corpora. All training and fine-tuning is withdrawn; no release stores captured content or runs training corpora. The ID stays defined only so earlier records resolve. |
| REQ-NO-COLLECTION | The developer receives zero user data in any release: no account, analytics, telemetry, crash content, browsed content, or model feedback (`Data Not Collected` across R1–R3). The app keeps no content the user browses beyond the decision cache ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)). |
| REQ-SENSITIVE-BY-DEFAULT | The filters the user writes and the site documents and bundled-site removals they save (R1+, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)), together with imported models and model choices (R3), are handled as data that can reveal their political opinions: they stay on the device where they were made, are excluded from backups, are never summarized for anyone else, and never leave app protection ([section 31.1](31-privacy-consent-and-legal-notices.md#sensitive-by-default), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)). |
| REQ-DATA-VISIBILITY | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy viewing, counting, retaining and exporting collected rows. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-INFORMED-CONSENT | Before first use the user accepts one mandatory agreement (Terms of Use, Privacy Policy and a plain-language summary) that describes everything the shipped release does, including that the filters they write can reveal their political views and that unpolar collects zero data. Missing, outdated or withdrawn acceptance blocks reading and filtering, not local reset. There is no other agreement in any release. The app shows the license notices and states that model results can be wrong ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)). |
| REQ-FREE | unpolar is 100% free to download and use permanently with zero paid features, zero subscriptions, and zero accounts in every release (R1–R3). Local filtering, inference, user filters, imported site documents and removable defaults with Restore defaults (R1+, [ADR-0098](adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)), dim/reveal, performance optimizations (R2–R3), model choice, and compliant custom dense model import (R3 after `O15` and `BYOM-01`) never require payment or an account ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)). |
| REQ-MODEL-ATOMIC | Switching or rolling back a model activates a compatible model weights file, tokenizer, calibration file and runtime tuple atomically; a failed activation keeps the previous tuple. |
| REQ-ONE-TRAINING | In R1, the iPhone and iPad default (`pico-t`) is derived once from the Mac default (`basal-omni-pico`) via weight-preserving vocabulary trimming and single-step quantization ([ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)), keeping its architecture and recording its parent; it is never trained on labels itself. Post-R1 model training is withdrawn ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)). |
| REQ-MEASURED-RELEASE | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Measurement of pipeline-trained models against their originals. All model training and fine-tuning is withdrawn; the ID stays defined only so earlier records resolve. |
| REQ-MODEL-COMPARISON | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Comparison of pipeline-trained models against earlier project releases. All model training and fine-tuning is withdrawn; the ID stays defined only so earlier records resolve. |
| REQ-COMMERCIAL-USE | Every model, tokenizer, fixture and tool asset that the app ships or derives in R1 is usable commercially as published, with nobody's approval, and is approved in the license register ([section 14](14-licensing-strategy.md#commercial-use-register)). Anything that would need a legal opinion, a third party's statement or a conditional statutory exception is excluded. |
| REQ-EFFICIENCY | unpolar does not noticeably drain the battery or slow browsing: per-item latency for the active filters stays within the owner's 5 s at p95 on every required device at R1 defaults, and memory, energy and Safari responsiveness within measured per-device budgets ([section 29](29-device-performance.md)); a post undecided when the user's timeout runs out stays visible unless `lateDecisionAction == dimWhenReady`, visible posts are asked first (up to `maxVisibleItems`), followed by `lookaheadItems` and idle off-screen prefetch up to `windowItems` (`0` disables prefetch), uncached decodes obey `classificationCapPerMinute`, every post that went through inference is cached (unless cache size is `0`), dimmed or not, and Settings → **Advanced** exposes all seven bounded device-local `DecisionSettings` with confirmation-gated **Reset to defaults** and zero-overhead local **Tuning Stats** ([section 29.9.1](29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache), [section 29.10](29-device-performance.md#2910-field-data-without-telemetry-and-local-tuning-statistics), [ADR-0057](adr/0057-five-seconds-per-post.md), [ADR-0097](adr/0097-r1-advanced-inference-settings-and-local-tuning-stats.md)). |
| REQ-RUNTIME-PROMPTS | No model carries a baked task: every request is built at run time from the active filters via an admitted declarative decision contract (`basal-format-2` for R1 defaults and `basal`-format models; `declarative-v2` or any `BYOM-01`-approved declarative adapter in R3 BYOM), with the item text as the state and one filter's question and answer options, and the answer is read from the option codes. The item text is bounded only by the capture window, never shortened for speed, and every model that can be activated holds the longest allowed filter's prompt with a state at that window, so no filter is ever cut to fit. When the device is slow, unpolar delays, pauses or leaves items visible; it never skips a filter or shortens a question ([section 30.5](30-inference-placement.md#305-filters-at-inference)). |
| REQ-BASAL-MODELS | Scoped to **R1** and project bundled defaults: in R1, unpolar ships, runs, and derives basal models (`basal-omni-pico` and `pico-t`, and models derived from a registered basal base with the same architecture, tokenizer family and prompt format). On the device the R1 app runs basal's prompt-format-2 contract in its own Swift runtime, verified against the basal engine ([ADR-0032](adr/0032-basal-runtime-prompts.md)). In **R3** after `O15` and `BYOM-01`, user-imported models open to any compliant dense model (`REQ-USER-MODELS`, [section 36](36-custom-model-verification-and-import.md), [ADR-0071](adr/0071-r2-custom-model-import-and-free-local-collection-export.md), [ADR-0082](adr/0082-dense-models-only-no-moe.md)). |
| REQ-DEVICE-FLOOR | Apple distribution offers unpolar (via TestFlight in R1 and App Store post-R1, [ADR-0069](adr/0069-r1-testflight-beta-and-website-invitations.md)) only on Apple silicon Macs and on iPhones and iPads at Apple's gaming performance tier (iPhone 15 Pro class and later, M1 and later iPads), with deployment target 26.0. The restriction is made only through distribution settings: the app never checks the device or shows a not-supported message after install. Caps and budgets are measured on the required floor devices (`floor-mobile` — `iPhone Air` first, `iPad Air M3` fallback per [ADR-0099](adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md) — plus `floor-mac`, `MacBook Air M4`). |
| REQ-OPEN-SOURCE | All first-party unpolar repositories (`unpolar`, `unpolar-architecture`, `unpolar-inference`, `unpolar-sites`, and `unpolar-post-training` used strictly for R1 weight-preserving vocab trim + quantization per [ADR-0077](adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md)) are public and open source under Apache-2.0; there is no closed repository. The app built from `github.com/bajor/unpolar` and its pinned public dependencies is complete without `unpolar-post-training` (`OSS-01`, [ADR-0037](adr/0037-inference-repository.md), [ADR-0038](adr/0038-site-plugins-repository.md), [ADR-0068](adr/0068-sites-repository-in-r1-and-github-releases.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)). |
| REQ-PREMIUM-SAME-TOOLS | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Legacy Premium training with the public framework. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-OPEN-TRAINING | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Project open model tuning on public datasets. All model training and fine-tuning is withdrawn; R1's weight-preserving vocab trim and quantization (`ADR-0077`) is not training. The ID stays defined only so earlier records resolve. |
| REQ-PREMIUM-MODEL-HISTORY | **Withdrawn** ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md)): The history of models Premium delivered to a user. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-USER-MODELS | In **R3** (after optimizations `O15` and the hard design blocker `BYOM-01` close, without blocking the June 2027 DSS talk; [ADR-0071](adr/0071-r2-custom-model-import-and-free-local-collection-export.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)), any user can import **any custom dense model** (basal-derived or non-basal) they obtained outside unpolar, without payment, an account or approval from us. Mac and iPhone/iPad model choices are independent. Each import passes the multi-layer qualification and admission contract published by `unpolar-inference` and specified in [section 36](36-custom-model-verification-and-import.md): file caps (`<= 572 MiB` iOS / `<= 858 MiB` macOS), hard handler peak memory (`<= 124 MiB` iOS / `<= 730 MiB` macOS, [ADR-0072](adr/0072-r1-mib-accounting-picot-quant-gate-ios-load-and-macos-xpc.md)), read-only `mmap` with no `mlock`/repacking, zero executable code (App Review 2.5.2), context and `PromptFitPort` compliance, vocabulary-size and offline vocabulary-trimming invariants ([section 36.2.1](36-custom-model-verification-and-import.md#3621-vocabulary-size-constraints-and-vocabulary-trimming-ios-and-other-platforms)), declarative decision-contract conformance, numerical validity, latency and crash-safe on-device probing, manifest integrity, explicit provenance disclosure, and a dense architecture: a mixture-of-experts (MoE) model is refused ([ADR-0082](adr/0082-dense-models-only-no-moe.md)). No producer, fork or report widens admission. Project-signed releases retain Ed25519 signature verification (`MODEL-06`); user-imported external models require explicit user confirmation and carry an explicit provenance badge ([section 30](30-inference-placement.md), [section 36](36-custom-model-verification-and-import.md)). |
| REQ-LOCAL-PAIR-COLLECTION | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R7 opt-in local pair collection and export. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-AI-PAIR-ATTRIBUTION | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R7 local AI pair-to-question attribution. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-GENERALIZATION-GUARD | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R7 personal fine-tuning generalization guard. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-PAID-AUTO-TRAINING | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R8 optional one-time paid automated personalized training. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-PAID-PARITY-OPEN-PIPELINE | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R8 paid/open pipeline parity. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-EPHEMERAL-TRAINING-TRANSFER | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R8 ephemeral training transfer. No release delivers it; the ID stays defined only so earlier records resolve. |
| REQ-CROSS-PLATFORM-LIMITS | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R4 non-Apple browser/OS limits study. Only iOS/iPadOS and macOS are product targets; the ID stays defined only so earlier records resolve. |
| REQ-PLATFORM-FLOOR | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R4 Windows/Linux/Android product hardware floors. Only iOS/iPadOS and macOS are product targets (`REQ-DEVICE-FLOOR`); the ID stays defined only so earlier records resolve. |
| REQ-MULTI-BROWSER-EXTENSION | **Withdrawn** ([ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)): Former R4 Chrome and Firefox desktop/Android extensions. Only Safari on iOS/iPadOS and macOS is targeted; the ID stays defined only so earlier records resolve. |
| REQ-ENGINE-OPT-CATALOG | In **R2** (research review [`R2-01`](r2-delivery/tasks/R2-01-open-source-inference-engines-review.md) and final report [`R2-02`](r2-delivery/tasks/R2-02-performance-research-report.md)) and **R3** (after [`R3-DEC-01`](r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md) selects Rust or `llama.cpp`), Apple-only (`iOS/iPadOS` ARM64 CPU + `macOS` Metal/CPU) optimizations informed by `github.com/bajor/open-source-inference-engines` cite their pinned analysis and commit SHAs, state a pre-run M1/M2/M3 prediction, screen correctness/allocations/microbenchmarks on `homelab`, adopt changes **only** after physical Apple (`floor-mobile` / `floor-mac`) measurements improve M1, M2, or M5 beyond noise without regressing active metrics, preserve `MODEL-05` (`M3 <= 0.01`) and `124 MiB` / `< 115 MiB` iOS limits, and record every rejected trial (`OPT-01`, [section 34](34-inference-optimization.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)). |

## 2.1 One free product

<a id="21-one-free-product"></a>
<a id="21-the-two-operating-modes"></a>

**[user requirement, 2026-12-21 UTC; amended 2027-01-01 UTC by ADR-0101]**
unpolar is permanently 100% free and open source (Apache-2.0), built from
`github.com/bajor/unpolar` and its pinned public open-source dependencies, for
**iOS/iPadOS and macOS Safari only**. R1 filters on the device with the user's
own filters and uniform removable site adapters. R2 researches inference
performance and produces an owner-approved optimization ranking and Rust engine
recommendation (zero product/engine changes). R3 decides the engine path in
`R3-DEC-01`, executes the ranked Apple optimizations, and adds compliant custom
dense model import (`BYOM`) and optional Core ML ANE (`ANE-01`) after
optimizations. No release has paid or Premium features, subscriptions, user
data collection or telemetry, iCloud sync, model training or fine-tuning, or
non-Apple product builds.

## 2.2 How models reach the app

<a id="22-the-boundary-that-lets-both-modes-share-one-app"></a>

**[design choice, amended by ADR-0081 and ADR-0101]** The app reads models from
two sources through one admission boundary (`ModelArtifactSource`, running the
same local security, dense-only, and qualification checks on each,
[section 36](36-custom-model-verification-and-import.md),
[section 32.4](32-secure-training-model-delivery.md#324-signed-release-and-trust)):
the bundled defaults (R1) and an external compliant dense model the user
imported manually in R3 after `O15` and `BYOM-01`. The app makes zero network
requests for a model in any release.

```text
Legend: --> a file or model moves; [ ] contract; { } where it runs.

{R1 app bundle} bundled defaults (basal-omni-pico / pico-t) -------+
                                                                   v
{device, R3 BYOM} file picker / AirDrop --> [ModelArtifactSource + checks]
                                                                   |
                                  inference <-- model choice on this device
```

## 2.3 What ships in which release

<a id="24-premium-orchestration-future-context-only"></a>

Release order is owned by
[section 25.4](25-roadmap.md#254-releases-after-bootstrap); this table only
names the product elements.

| Element | Release |
|---|---|
| Local inference on iOS/iPadOS and macOS Safari, user filters, dim/reveal, removable bundled site defaults with Restore defaults, user-pasted imported site documents with `(i)` AI instructions (`ADR-0098`), and bundled `basal` defaults (`pico-t` weight-preserving vocab trim + late-R1 Q4 quantization per `ADR-0077`) | R1 |
| Performance research, standalone `plimsoll` library docs, and doc-verification skills (`no_runtime_code_changes: true` — zero product or engine runtime code changes): baseline & cost model (`O01`), time profile (`O02`), bound analysis (`O03`), handler memory map (`O04`), cold-vs-warm diagnostic (`O13`), `open-source-inference-engines` review (`R2-01`), `plimsoll` deep-dive visual library docs + `optimizations/<NN>-<id>/` + 5 trajectory charts + `OPT-METRICS-01`/`DOCS-OPT-01`/`DOCS-SYNC-01`/`DOCS-VISUAL-01` skills (`R2-03`), and owner-approved final ranking + Rust engine recommendation (`R2-02`) | R2 |
| Engine decision (`R3-DEC-01`, ADR) and backlog reconciliation (`R3-DEC-02`); R2-ranked Apple inference optimization experiments (`O05`–`O08`, `O10`, `O11`, `O12a`–`O12d`, `O12`, `O14`, `O15`; plus `ENG-*`/`FV-01..03` strictly if `R3-DEC-01` chooses Rust, or upstreamable `llama.cpp` patches if `R3-DEC-01` chooses `llama.cpp`); followed after `O15` (non-blocking for the June 2027 DSS talk) by custom dense model import (`BYOM-01`..`BYOM-07`, `077`, `FV-04`) and optional Core ML ANE (`ANE-01`) | R3 |
| Premium / paid features, subscriptions, user data collection or telemetry, iCloud/CloudKit sync, model training or fine-tuning, CUDA/Windows/Linux/Android product builds, Chrome/Firefox extensions, or releases after R3 | None ([ADR-0081](adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)) |
