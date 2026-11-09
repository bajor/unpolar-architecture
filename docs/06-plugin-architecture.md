# 6. Plugin Architecture

## 6.1 Apple / Safari reality check (verified)

Design claims about Safari are verified against Apple documentation. Where a claim
needs an experiment, it is marked **[assumption]**.

- **Safari Web Extensions ship inside a native app.** On iOS, iPadOS, and macOS a
  Safari Web Extension is packaged and distributed **inside a containing app**
  through the App Store; there is no standalone remote extension install.
  [verified] https://developer.apple.com/documentation/safariservices/safari-web-extensions
- **No arbitrary remote code.** App Store Review Guideline 2.5.2 forbids
  downloading and executing code that changes the app's features or introduces
  behavior inconsistent with review. So a plugin **cannot** be an arbitrary remote
  JavaScript bundle fetched at runtime. [verified]
  https://developer.apple.com/app-store/review/guidelines/
- **Content scripts** run in the page and manipulate the DOM; **native messaging**
  bridges the extension to the containing app. This is the standard WebExtension
  model Safari supports. [verified]
  https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Content_scripts
- **Native messaging cost/availability is not guaranteed cheap on iOS.** Treat the
  content-script ↔ native round-trip as a metered resource (batch, not per-item).
  [assumption — measure]

### Consequence for packaging

Independent **repositories/modules do not imply independent runtime installation.**
All site modules are **bundled into the one signed extension** shipped with the
app. The public repo/module separation reflects **architectural** separation and
development independence, not a remote plugin-install mechanism. New sites arrive
by shipping an app update that includes the new module, not by side-loading code.
(See ADR-0004.)

## 6.2 The extensibility model

`unpolar-plugins` is a single repo with a **Plugin SDK** and one **module
per site**. A site module implements the versioned `SitePlugin` contract (owned by
`unpolar-contracts`) and registers itself. Adding a site = adding a module;
no core change.

```text
Legend: [ ] module   =impl=> implements   =reg=> registers with

   unpolar-contracts:  [SitePlugin contract vN]
                                      ^  =impl=>
          +---------------+-----------+-----------+
          |               |                       |
     [youtube]        [reddit]                   [x]       <- site modules
          |               |                       |
          +------- =reg=> [Plugin SDK registry] <=+
                              ^
                              | one API, consumed by the app's Plugin Host
                     [SDK base: extractor, observer,
                      presentation applier, feedback UI]
```

```mermaid
flowchart TB
  CT[SitePlugin contract vN\n in contracts repo]
  subgraph PL[unpolar-plugins]
    SDK[Plugin SDK\nbase extractor, DOM observer,\npresentation applier, feedback UI,\nregistry]
    YT[youtube] -->|implements| CT
    RD[reddit] -->|implements| CT
    X[x] -->|implements| CT
    YT --> SDK
    RD --> SDK
    X --> SDK
  end
  SDK --> Host[app Plugin Host]
```

## 6.3 The SitePlugin contract (shape)

Owned and versioned by `unpolar-contracts`. The contract is intentionally
small and stable. Shapes, not code:

| Element | Meaning |
|---|---|
| **Capabilities + version** | which content types and UI ops this module supports; contract version implemented |
| **Page match** | predicate: is this URL/page supported |
| **Content identity** | stable `ContentId` per block (platform + native id or content hash) |
| **Source platform** | `youtube` / `reddit` / `x` |
| **Content type** | post / comment / reply |
| **Extracted text** | normalized text + the windowing hint (first N chars; N configurable) |
| **Contextual metadata** | parent id, author-handle presence, language hint, quoted/replied text flag (no PII beyond what the page shows) |
| **Lifecycle events** | content appeared / changed / removed (infinite scroll, virtualization) |
| **Presentation commands** | apply dim level / reveal / reset (never remove) |
| **Feedback events** | `+` / `-` raised from a content block, with content identity |

### Compatibility rules

- **Additive = minor.** New optional fields, new capability flags, new content
  types a plugin may ignore → backward compatible.
- **Breaking = major.** Removing/renaming a field, changing identity semantics, or
  changing a command's meaning → requires the cross-repo change protocol (docs/15)
  and a coordinated Trail.
- The app **negotiates**: it reads each module's declared contract version and
  capabilities and degrades gracefully (a module that predates a capability simply
  does not offer it).
- A broken module can be **disabled** at runtime; other sites keep working.

## 6.4 Responsibilities

A site module **is** responsible for: recognizing pages; extracting posts,
comments, replies; extracting text + relevant metadata; tracking dynamically
inserted content; handling infinite scroll and DOM virtualization; mapping content
to elements; rendering feedback controls via shared UI contracts; applying
presentation instructions.

A site module **is not** responsible for (and must not contain): model training;
model selection; inference business logic; cloud sync; global filtering policy;
user-preference storage. The **core must contain no site-specific DOM code**, and
a plugin must contain none of the core's logic. This separation is what makes a
plugin independently developable, testable, releasable (at module level),
replaceable, and disable-able.

## 6.5 Resilience to third-party site changes

Websites change markup without notice. The design treats extraction as the most
volatile layer:

- Each module ships with **captured DOM fixtures** and a resilience test suite.
- Extraction failures are **contained**: a module that can no longer find content
  degrades to "no items" (fail-open: nothing is dimmed), not a crash.
- A **plugin extraction reliability** metric (docs/19, docs/18) is tracked so
  breakage is visible.
- Because modules are isolated, a YouTube markup change cannot break Reddit.

[assumption] The exact selectors and extraction tactics per site must be built and
maintained empirically; this document fixes the **contract and boundaries**, not
the selectors.
