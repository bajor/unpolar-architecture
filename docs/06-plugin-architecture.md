---
type: Architecture View
status: Proposed
---
# 6. Browser and Safari adapters

**[design choice]** Site-specific extraction, fixtures, UI and presentation
adapters are colocated under `features/content-filtering/adapters/sites/<site>`.
They are modules inside the product repository, not separate repositories or
remotely installed code. Native/browser composition manifests enumerate supported
platforms and sites from the approved feature registry.

## Official platform constraints

**[verified]** Safari Web Extensions have a containing app and native extension.
The supported message path is content script, background/extension page, then
native app extension. The containing iOS app is not an arbitrary RPC server.
[Apple messaging](https://developer.apple.com/documentation/safariservices/messaging-between-the-app-and-javascript-in-a-safari-web-extension).

**[verified]** iOS backgrounds are nonpersistent; restart-safe listeners and
storage are necessary. [Apple lifecycle guidance](https://developer.apple.com/documentation/safariservices/optimizing-your-web-extension-for-safari).

**[design choice]** Bundle reviewed site code in the signed extension. Do not
fetch executable plugin updates. Distribution review must apply the actual current
[App Store guidelines](https://developer.apple.com/app-store/review/guidelines/)
and platform-specific packaging rules, rather than assume that a model weight
or downloaded data is automatically approved executable functionality.

```text
Legend: --> bounded typed message; [ ] adapter or process

[site DOM] --> [content script] --> [background] --> [native extension]
     ^                ^                                  |
     |                +--- current-generation result ----+
     +--- dim/reveal only after identity and generation checks
```

```mermaid
flowchart LR
  DOM[Site DOM] --> CS[Content script]
  CS --> BG[Background]
  BG --> NE[Native extension]
  NE -->|Typed current-generation result| CS
  CS -->|Validated dim or reveal| DOM
```

## SitePlugin contract

The owning contract package exposes capability/version, page matching, bounded
text-source extraction, identity/revision, lifecycle events, presentation, and
minus/undo capture requests. A request names page session, content revision,
request ID, deadline and inference/policy generations. No method exposes arbitrary
native invocation, storage access or a model loader to page code.

- Snapshot marked content before a virtualized element can be reused.
- Reject delayed results after navigation, text edits, reveal, disablement or
  a model/policy generation change. Reveal and disable take precedence.
- Render dim/reveal without deleting content or breaking keyboard/accessibility
  access. Assert behavior rather than a particular color or DOM structure.
- Missing/ambiguous text yields an explicit unsupported representation. A video's
  available captions/title are text evidence, not audiovisual classification.
- Bound extraction before constructing a large page string. Apply cross-language
  Unicode and UTF-8 fixtures and the full formatted model-token budget separately.
- A broken site adapter reports degraded extraction and dims nothing. Other site
  adapters continue. Do not infer that an empty extraction means the page is safe.

## Compatibility and resilience

A new enum case or optional field is not automatically compatible. Test old and
new producers/consumers and capability negotiation with real generated bindings.
Unknown required capability means unsupported, not guessed behavior. Platform
permission loss, private browsing/profile separation, service-worker unload,
request cancellation, app-not-running and native extension termination are required
scenarios, alongside each site's captured synthetic DOM fixtures.

**Acceptance:** delayed inference cannot re-dim manually revealed or replaced
content; bridge retries do not duplicate capture; no model/network/persistence
logic exists in a site adapter; adding a site updates its owning feature registry,
fixtures, contracts and map without a new global implementation directory.
