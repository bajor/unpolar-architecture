---
type: Architecture View
status: Proposed
---
# 6. Site plugins and site choice

**[design choice]** unpolar acts on a website only through a site plugin
written for that website: one plugin for X, one for YouTube and, later, one
for each further site. The user chooses which plugins run and turns each one
on or off in the extension popup or in the app (REQ-SITE-CHOICE). Plugins live
under `features/content-filtering/sites/<site>` ([layout](05-monorepo.md#53-layout)),
are owned by the `content-filtering` module and are listed in the `sites`
field of its registry entry ([section 5.4](05-monorepo.md#54-module-registry)).
They are reviewed code bundled in the signed extension, not separate
repositories or remotely installed code. Decision record:
[ADR-0028](adr/0028-site-plugins-and-site-choice.md).

## Official platform constraints

**[verified]** Safari Web Extensions have a containing app and native extension.
The supported message path is content script, background/extension page, then
native app extension. The containing iOS app is not an arbitrary RPC server.
[Apple messaging](https://developer.apple.com/documentation/safariservices/messaging-between-the-app-and-javascript-in-a-safari-web-extension).

**[verified]** iOS backgrounds are nonpersistent; restart-safe listeners and
storage are necessary. [Apple lifecycle guidance](https://developer.apple.com/documentation/safariservices/optimizing-your-web-extension-for-safari).

**[verified, Apple documentation, 2026-11-13]** Safari asks the user for access
per website. A content script's `matches` patterns and the manifest's
`host_permissions` request access to the matching sites. On a site without
access Safari shows a badge; the user grants access once, for the day or for
all websites, or denies it. Later the user sets each website to Ask, Allow or
Deny in Safari's settings on macOS or in the Settings app on iOS. From Safari
17, access granted to a site applies in every profile and in private browsing.
[Apple permissions](https://developer.apple.com/documentation/safariservices/managing-safari-web-extension-permissions).

**[verified, Apple documentation, 2026-11-13]** `scripting.registerContentScripts`
and its companion methods, and `storage.session`, are supported from Safari
16.4, below the 26.0 deployment target.
[Apple compatibility](https://developer.apple.com/documentation/safariservices/assessing-your-safari-web-extension-s-browser-compatibility).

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

## Site plugins

| Plugin | Matches | Items it reads | Release |
|---|---|---|---|
| `x` | `https://x.com/*`, `https://twitter.com/*` | Post text | R1, built first |
| `youtube` | `https://www.youtube.com/*`, `https://m.youtube.com/*` | Video titles and comment text | R1, built second |
| Each later site | Declared in its `sites` entry | Declared in its `sites` entry | After R1, one at a time |

**[design choice]** The match patterns and item lists above are proposals that
each plugin's own PR confirms against its fixtures. A plugin is one directory
of TypeScript and fixtures: extraction, presentation and the minus/undo
control for its site, synthetic DOM fixtures and Safari journeys. It
implements the [SitePlugin contract](#siteplugin-contract) and makes no
decisions: no inference, policy, persistence or settings logic.

The `sites` entry is the only place a plugin's identity is written.
`tools/repo gen-sites` generates two files from it, and GEN-01 fails when
either differs from the registry:

1. `shared/contracts/sites/catalog.json`: each plugin's `SiteId`, display
   name, match patterns and the items it reads. The popup, the app's Settings
   and the `filter-settings` domain read this catalog; none keeps its own list.
2. The extension manifest's `content_scripts`: one entry per plugin, matching
   only that plugin's patterns. The manifest has no `<all_urls>` and no host
   outside the catalog (SITE-01).

Adding a site is one PR: the plugin directory, its `sites` entry, its fixtures
and journeys, and the regenerated files. `sites` is a protected registry field
([section 20.4](20-enforcement.md#204-protected-paths)) because it widens what
the extension can read. A new plugin starts off for every user, so an app
update never starts reading a site the user did not turn on.

## Choosing sites

Four conditions must hold before a plugin does anything on a page. The first
three are unpolar settings; the fourth belongs to Safari.

```text
Legend: --> checked next, only when the previous condition holds
        [ ] condition; below it, where the user changes it

[agreement accepted] --> [filtering on] --> [site on] --> [Safari allows site]
 app, first launch       popup or app      popup or app     Safari settings
                                                                   |
                                                                   v
                                                  plugin reads the page, dims
                                                  and shows the minus control
```

1. **Where the user chooses.** The extension popup shows the current tab's
   site first with one switch, then every plugin in the catalog with its
   switch, its status and the items it reads, and a switch for all filtering.
   The app's Settings shows the same list. After the agreement
   ([section 31.5](31-privacy-consent-and-legal-notices.md#315-notices-and-consent-before-first-use)),
   onboarding shows the list with every site off, asks the user to turn on the
   sites they want, and then explains how to allow exactly those sites in
   Safari.
2. **Default.** **[design choice]** Every site starts off, including a plugin
   added by a later update; the popup and the app mark it as new until the
   user has seen it in the list.
3. **Ownership.** `filter-settings` owns the choices: one on/off value for all
   filtering and one per `SiteId`, inside the immutable preferences revision
   ([section 7](07-module-catalog-contracts.md#important-boundaries)). A switch
   sends `SetSiteFiltering(siteId, on | off, expectedRevision)` from the popup
   through the background script to the native extension, which commits the
   new revision to the App Group store. The popup and the background display
   and relay that revision; they keep no second copy that could disagree.
4. **Sync.** With iCloud sync on (R2), site choices sync with the other
   settings. Safari's website access is set per device, so a site turned on
   from another device runs on this device only where Safari already allows
   it; otherwise its status is `NeedsSafariAccess`.
5. **Status.** The native extension computes one `SiteStatus` per plugin with
   a pure function in `filter-settings`; the popup and the app only display
   it. `SiteStatus` is `Paused(agreementMissing | filteringOff)`, `Off`,
   `NeedsSafariAccess`, `Degraded(reason)` or `On`, decided in that order.
   `Degraded` means the plugin reported broken extraction on the current page;
   it dims nothing there.

### Activation on a page

1. A plugin's content script starts inert. Its first act is one message
   asking the background for its site's state; until the answer is `on`, it
   does not read the page, observe changes, dim anything or show the minus
   control.
2. The background answers from the site states it reads from the native
   extension when it starts and after every change, so an unloaded background
   loses nothing.
3. Turning a site off or filtering off in the popup makes the background send `SiteStateChanged` to every open tab of the affected
   sites. The plugin reveals everything it dimmed, stops observing and drops
   pending requests; the new preferences revision makes every older
   presentation command stale (REQ-REVEAL-PRECEDENCE). Turning a site on
   starts a new page session.
4. **Switches and withdrawal made in the app.** The extension cannot be told that the app
   wrote the store: the containing iOS app is not an RPC server and the
   background is nonpersistent (see the platform constraints above). The user
   leaves Safari to reach the app, so every open page becomes hidden and then
   visible again. When a page becomes visible, its plugin sends the
   background the preferences revision and consent record version it holds
   (withdrawing the agreement is also done in the app). The background asks
   the native extension for the current pair, one small message, and answers
   `SiteStateChanged` if it differs. Until that answer arrives, a returning
   page applies no new dimming and captures nothing, and items already dimmed
   stay as they are. The check runs once per visibility change, never per
   item.
5. On a site that is off, the cost per page load is one small script, within
   its PERF-04 byte cap, and one message to the background. No native message
   is sent once the background holds the site states, except the one revision
   check per visibility change in step 4 (PERF-06).

**[assumption]** Apple's pages do not state the following Safari behaviors.
PR [5/8] checks each on the simulator and one device before the first plugin
merges ([section 25.2](25-roadmap.md#252-prs)):

- The popup (`action.default_popup`) opens from Safari's extensions menu on
  iOS and iPadOS, as on macOS.
- `permissions.contains` reports Safari's per-site grant. If it does not, the
  popup shows `NeedsSafariAccess` for the current tab only when the plugin's
  content script did not report there, and links to Safari's settings.
- `optional_host_permissions` with `permissions.request` lets the popup ask
  for a site's access when the user turns it on. If it does, hosts move there
  and Safari never asks about a site that is off. If not, Safari may show its
  badge on a site that is off, and the popup explains that the user can set
  that site to Deny.
- Safari fires `visibilitychange` on every open tab when the user returns to
  Safari from another app, on iPhone and iPad. If it does not, the plugin
  also listens to `pageshow` and `focus`; if none fires reliably, the app
  switch applies at the next page load and REQ-SITE-CHOICE is reworded again.
- Content scripts registered with `scripting.registerContentScripts` stay
  registered after Safari restarts. If they do, the background registers only
  the sites that are on and re-registers from the site states on every start,
  so a site that is off loads no unpolar code at all.

## SitePlugin contract

The owning contract package exposes capability/version, page matching, bounded
text-source extraction, identity/revision, lifecycle events, presentation, and
minus/undo capture requests, each minus with one OK sample. A request names page session, content revision,
request ID, deadline, preferences revision and inference/policy generations. No
method exposes arbitrary native invocation, storage access or a model loader to
page code.

- Send visible items to native code in bounded batches, one message per batch,
  never one message per item ([section 30.3](30-inference-placement.md#302-shared-design)).
- Snapshot marked content before a virtualized element can be reused.
- **OK sample [user requirement, 2026-11-14].** An item is scrolled past when
  it entered the viewport and left it without a mark. The plugin keeps a
  bounded in-memory list of scrolled-past items of the current page session,
  each snapshotted within the item text byte cap. On minus it picks one item
  from that list uniformly at random and sends it with the mark; the marked
  item itself and any marked item are never picked. If the list is empty, the
  mark is stored with its OK sample pending, and the next item scrolled past
  on that site fills it. The list is memory only and is dropped with the page
  session.
- **Item hash [user requirement, 2026-11-14].** Every marked item and OK
  sample carries `item_hash`: SHA-256 over the site ID and the item's text
  normalized (Unicode NFC, whitespace collapsed) and bounded by the item text
  byte cap, computed in memory before redaction and before the cut, so the
  same item gives the same hash whichever way it is captured and whatever
  model is active. The plugin never picks an OK sample whose hash matches a
  stored marked row. When the user marks an item whose hash matches a stored
  OK sample, that OK sample is retired and its pair's OK sample becomes
  pending, filled by the next item scrolled past on that site, so marks and
  OK samples stay one to one **[design choice]**.
- Reject delayed results after navigation, text edits, reveal, turning the
  site or all filtering off, or a model/policy generation change. Reveal and
  disable take precedence.
- Render dim/reveal without deleting content or breaking keyboard/accessibility
  access. Assert behavior rather than a particular color or DOM structure.
- Missing/ambiguous text yields an explicit unsupported representation. A video's
  available captions/title are text evidence, not audiovisual classification.
- Bound extraction to the item text byte cap ([section 30.10.3](30-inference-placement.md#30103-the-request-the-cut-and-the-stored-text)) before constructing a large page string. Apply cross-language
  Unicode and UTF-8 fixtures and the complete formatted request against the model's request
  token limit separately (BUDGET-01).
- A broken site plugin reports degraded extraction and dims nothing. Other site
  plugins continue. Do not infer that an empty extraction means the page is safe.

## Compatibility and resilience

A new enum case or optional field is not automatically compatible. Test old and
new producers/consumers and capability negotiation with real generated bindings.
Unknown required capability means unsupported, not guessed behavior. A site ID
this app version does not know follows the rule in
[section 7](07-module-catalog-contracts.md#common-contract-vocabulary). Platform
permission loss, private browsing/profile separation, service-worker unload,
request cancellation, app-not-running and native extension termination are required
scenarios, alongside each site's captured synthetic DOM fixtures.

**Acceptance:** delayed inference cannot re-dim manually revealed or replaced
content; bridge retries do not duplicate capture; no model/network/persistence
logic exists in a site plugin; on a site that is off, a plugin reads, sends,
dims and captures nothing; turning a site off on an open page reveals its
dimmed items and no late result re-dims them; adding a site changes only its
plugin directory, its `sites` entry, its fixtures and journeys, and the
generated catalog and manifest, without a new global implementation directory.
