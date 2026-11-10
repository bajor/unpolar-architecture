---
type: Architecture View
title: Apple tooling and reproducible native verification
status: proposed
timestamp: 2026-11-09
---

# 22. Apple tooling and reproducible native verification

**[design choice]** Every iOS, iPadOS, macOS or Safari-native target uses Apple's
official tooling wherever it supplies the required capability. These are workflow
specifications, not native execution results: this executor is Linux without
`xcrun`. No Xcode build, simulator/device run, MCP handshake or profile passed here.
Shared-skill selection, licenses and distribution belong in
[section 21](21-shared-skills-and-distribution.md); the mandatory rule-to-gate
matrix belongs in [section 20](20-enforcement-matrix.md). The
[functional-core specification](27-functional-core-verification.md) owns purity,
explicit effect/state ownership, property testing and mutation-testing rules.

## 22.1 Official interactive integration and deterministic CI

**[verified]** Apple documents `xcrun mcpbridge` for external agents, Xcode access
permission in Intelligence settings, and opening the project before prompting.
Its [external-agent documentation](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode)
provides these Claude/Codex examples. Installed Pi 1.5.0 and OpenCode 2.2.0 help
support the analogous stdio command syntax; this establishes syntax, not a Mac
connection. See [Pi's pinned MCP documentation](https://github.com/badlogic/pi-mono/blob/c9dd2c530160a2c698959771955a682b2b0c5161/packages/coding-agent/docs/mcp.md)
and [OpenCode MCP documentation](https://opencode.ai/docs/mcp-servers/).

```sh
claude mcp add --transport stdio xcode -- xcrun mcpbridge
codex mcp add xcode -- xcrun mcpbridge
pi mcp add --local xcode -- xcrun mcpbridge
opencode mcp add xcode -- xcrun mcpbridge
```

**[design choice]** Bootstrap selects the approved harness version/configuration
schema, preserving other MCP settings. These setup examples do not authorize
personal setting changes. Record the effective server executable, Xcode build,
project/destination and negotiated MCP `tools/list` schemas before an interactive
workflow. Validate actions against those schemas; never translate third-party
tool names into invented Apple tool calls. A configured server is not evidence
of a successful connection. Detect same-name server/skill or Pi-extension overrides.

**[verified]** [Xcode 27 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes)
describe simulator launch/install, touch synthesis, screenshots and new MCP
debugger/run-state, scheme/destination and build-setting capabilities. These
release-level statements do not establish every external client's exact tools
or parameters. A pinned Mac capability canary must demonstrate what is available.

**[design choice]** Prefer supported official MCP capabilities for interactive
work. Buildkite invokes native CLI commands without an interactive MCP/IDE
dependency. Do not enable the preview unattended MCP service or unsafe permission
mode as a substitute. No redundant Xcode server/general CLI wrapper is introduced.
If official tooling lacks an actual required action, record the gap and require
a narrow capability/risk decision before selecting a third-party alternative.

```text
Legend: --> invokes or produces; each run records its source identity.

[feature scenario] --> [interactive: official Xcode MCP] --> [evidence]
       |
       +-------------> [unattended: native Apple CLI] ---> [evidence]
```

```mermaid
flowchart LR
  S[Feature scenario] --> M[Interactive: official Xcode MCP]
  S --> C[Unattended: native Apple CLI]
  M --> E[Evidence]
  C --> E
```

## 22.2 Native preflight, builds and result inspection

**[verified]** Apple's [CLI reference](https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference)
documents `xcodebuild`, `simctl`, `devicectl`, `xcresulttool`, `xctrace` and
`xcdebug`, their help/manual discovery, and the requirement for full Xcode.
[Apple testing documentation](https://developer.apple.com/documentation/xcode/testing)
distinguishes Swift Testing, XCTest and UI testing.

**[design choice]** `apple-build-verify` records source/dirty status, approved
worker image and `DEVELOPER_DIR`, `xcode-select --print-path`,
`xcodebuild -version`, `xcodebuild -showsdks`, simulator/runtime inventory and
`xcrun --find` results for required tools. Inspect installed native help before
version-dependent commands; tool presence alone does not establish functionality.
Missing SDKs, destinations or incompatible pins block the applicable gate.

The following are command recipes requiring Mac qualification. Variables come
from reviewed target/scenario metadata; paths are unique to the run. Build and
test use the same workspace, scheme, configuration and explicit destination:

```sh
xcodebuild -workspace "$APPLE_WORKSPACE" -scheme "$APPLE_SCHEME" \
  -configuration "$APPLE_CONFIGURATION" -destination "$APPLE_DESTINATION" \
  -derivedDataPath "$APPLE_DERIVED_DATA" build
xcodebuild -workspace "$APPLE_WORKSPACE" -scheme "$APPLE_SCHEME" \
  -configuration "$APPLE_CONFIGURATION" -destination "$APPLE_DESTINATION" \
  -testPlan "$APPLE_TEST_PLAN" -derivedDataPath "$APPLE_DERIVED_DATA" \
  -resultBundlePath "$APPLE_RESULT_BUNDLE" test
xcrun xcresulttool help
```

Use `-project` instead of `-workspace` only for the declared project layout.
Preserve command exit statuses and raw output; parse `.xcresult` using installed
help-confirmed subcommands. Require expected test identities/counts, failures and
attachments, including mandatory property/mutation checks from section 27.
An empty/filtered test selection, ignored warnings or a saved bundle alone fails.

## 22.3 Debugging and observable smoke verification

**[design choice]** `apple-debug` records the failing scenario and exact failing
revision before repair. Confirm scheme, bundle identity and a recorded destination:

```sh
xcrun simctl list devices --json
xcrun simctl install "$APPLE_UDID" "$APPLE_APP_BUNDLE"
xcrun simctl launch "$APPLE_UDID" "$APPLE_BUNDLE_ID"
xcrun simctl io "$APPLE_UDID" screenshot "$APPLE_SCREENSHOT"
```

After checking native help, capture scoped OSLog/process output, time-correlated
crash reports and symbolicated stacks with matched symbols. LLDB and `xcdebug`
require actual availability/debug permissions; inspect help before attach/run
operations. Use Instruments for hangs/main-thread blocking and allocations;
run applicable sanitizer checks for memory/race defects. Inspect actor isolation,
explicit effect owners and cancellation ordering. Blanket `@MainActor`, unproven
`@unchecked Sendable` or weakened checks are not repairs. Reproduce the fixed
scenario and affected regressions at the candidate revision; retain both runs.

`apple-smoke-test` uses the feature map's independently specified access path,
fixtures and expected behavior. XCUITest journeys run through `xcodebuild`; assert
visible outcomes and relevant persisted transitions, including required denial,
cancellation and relaunch paths. Interactive exploration may use advertised
official MCP UI actions. `simctl` is not a generic tap/accessibility-tree API.
Screenshots and process launch are supporting artifacts, not behavioral assertions.

**[verified]** [Safari native messaging](https://developer.apple.com/documentation/safariservices/messaging-between-the-app-and-javascript-in-a-safari-web-extension)
separates browser JavaScript, native app extension and containing app into distinct
sandboxes. Content scripts cannot send native messages directly; a background
script/extension page mediates them. Containing-iOS-app push to JavaScript is
unavailable. [Safari lifecycle guidance](https://developer.apple.com/documentation/safariservices/optimizing-your-web-extension-for-safari)
requires nonpersistent iOS backgrounds or service workers.

**[design choice]** Safari smoke scenarios verify enablement/host permissions,
message validation, background unload/restart, stale replies and containing app
not running. Persist required state; do not assume a continuously running companion
inference process. Native-extension model-load, memory and execution-lifetime
feasibility remains a physical-device acceptance experiment, not a promise.

## 22.4 Compatibility matrix and performance decisions

**[design choice]** `apple-device-matrix` compares explicit repository metadata
with actual targets/entitlements/packages. Record simulator devices/runtimes and
help-confirmed `devicectl` physical-device inventory. Never substitute latest OS
or a simulator for a required physical row. PRs run approved fast simulator and
Mac scenarios. Scheduled/release tiers cover minimum/current supported OS,
small/large screens, relevant iPhone/iPad orientations, macOS/Safari combinations,
accessibility/languages and required hardware. Missing required rows block that
tier. Pairing, Developer Mode, signing and supported host/runtime combinations
are prerequisites. macOS UI tests need an appropriate GUI session. Serialize
exclusive devices and isolate fixtures/simulators.

**[design choice]** `apple-performance` captures CPU, memory/allocations, cold/warm
startup, UI hitches/rendering/main-thread blocking, model load/inference, and
relevant disk/network activity. Measure energy/thermal behavior only through
supported hardware/instruments. Discover approved templates/devices and inspect
`man xctrace` and installed record/export help before using this recording recipe:

```sh
xcrun xctrace record --template "$APPLE_TRACE_TEMPLATE" \
  --device "$APPLE_TRACE_DEVICE" --attach "$APPLE_PID" \
  --time-limit "$APPLE_TRACE_DURATION" --output "$APPLE_TRACE_PATH"
```

Select a source-matched process and supported duration units; export nonempty
tables against the captured installed schema. Preserve traces and symbols when
human Instruments interpretation is necessary. [XCTest metrics](https://developer.apple.com/documentation/xctest/performance-tests)
provide timing, CPU, memory, hitch, launch, storage and signpost measurements.
**[verified]** [Apple's simulator guidance](https://developer.apple.com/documentation/metal/developing-metal-apps-that-run-in-simulator)
explains that simulator GPU behavior differs from hardware.

**[design choice]** Performance claims require physical target devices. Compare
baseline/candidate using repeated, interleaved samples on the same hardware/OS,
toolchain, configuration, fixtures/model, power/thermal state and workload.
Record warmups, raw values/units, variability and approved comparison method.
Budgets, sample counts and noise/rerun limits remain TBD before gate activation;
no benchmark results or universal regression percentage is invented. A confirmed
budget violation fails; unresolved noise or missing measurements is inconclusive
and blocks the applicable gate. Simulator diagnosis cannot establish battery,
thermal, hardware inference throughput or physical UI-performance guarantees.

## 22.5 Release, evidence and acceptance

**[design choice]** `apple-release-verify` checks the exact Release candidate's
archive/export, bundle IDs, nested signatures, provisioning and entitlements
against its approved App Store/iOS or Developer ID route. Official `codesign`,
applicable Gatekeeper assessment and `stapler` validation follow installed help.
A valid signature alone does not prove correct App Groups/Safari permissions.
Require release journeys and physical matrix/performance evidence; publishing
or signing-configuration changes require their own authorization.

Every run records source/build/policy/skill/scenario identities, device/OS/Xcode,
model/fixture digests, command arguments, test assertions/results, CI run ID and
artifact hashes. Retain `.xcresult`, logs/crashes, screenshots, raw samples,
`.trace` exports and symbols as applicable; redact private inputs/signing data.
Clean only run-owned resources after collection; quarantine failed cleanup.
The [Buildkite collector](24-buildkite-automation.md) binds evidence to the exact
merge candidate and links its manifest to Entire. Transcripts/configuration cannot prove tool
usage or correctness; independent native CI remains required.

Acceptance requires Mac capability canaries, successful expected native tests,
observable smoke journeys, applicable physical measurements and deliberate-failure
demonstrations: wrong destination, empty tests, crash, stale screenshot, empty
trace export and a seeded performance defect must produce nonpassing results.
All missing native demonstrations remain explicitly outstanding; see the
[executed-evidence audit](26-audit-and-evidence.md).
