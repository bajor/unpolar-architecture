# AGENTS.md: platform/apple

This directory composes features into the iOS, iPadOS and macOS app and the
Safari Web Extension. It holds wiring only: no decisions, no persistence logic.
R1 wires local collection, model preparation, inference and import (ADR-0034).
R1 has no iCloud sync: never add `device-sync`, CloudKit or an iCloud entitlement to
R1, and from R2 only Premium capture sync of collected data uses CloudKit
(ADR-0063). Never add training or `training-export` dependencies before R2
(REL-01).

- Build and test with `make apple-test DESTINATION=ios-simulator` or
  `DESTINATION=macos`. Use the `apple-build-verify`, `apple-debug` and
  `apple-smoke-test` skills. Use Apple tooling only: `xcrun mcpbridge` for
  interactive Xcode work, `xcodebuild`, `simctl`, `devicectl`, `xcresulttool`
  and `xctrace` for scripted work. Do not add another Xcode MCP server or wrapper.
- Swift 6 language mode, complete strict concurrency, warnings are errors. Do
  not fix concurrency errors with blanket `@MainActor` or `@unchecked Sendable`.
- On iPhone and iPad the message path is content script, then background script,
  then the native app extension. The containing app is not running while the
  user browses. Do not route inference or capture through it.
- Live inference runs only in the native extension handler, with the
  platform's profile model that the containing app already verified and
  prepared in the App Group container. The handler never downloads, prepares
  or validates models. Load lazily, unload on memory warning, stay inside
  `perf/budgets.yaml` and `perf/memory-ledger.yaml`.
- Background script batches items; never send one native message per item.
- Devices are restricted only by store settings (ADR-0026): capability keys,
  arm64-only macOS and deployment targets come from `distribution` in
  `perf/budgets.yaml`, a protected file; changing them needs a new device
  measurement. Never add an in-app device check, a device allowlist or a
  not-supported screen (DEV-01); a slower admitted device gets the governor's
  step-down and fails open.
- Both profiles run basal models through the pinned DecisionKit engine,
  `BasalRuntime` on llama.cpp, and must meet their budgets there. R1 builds it
  with Metal on the Mac and without it on iPhone and iPad (ADR-0037); the
  engine owns its settings, so never configure llama.cpp or link another
  runtime from this directory (architecture section 30.2).
- One serial executor owns each loaded model: one load or item at a time.
  Write the in-flight marker before each item and step down when a new process
  finds a stale one (architecture section 30.6).
- Signing, entitlements and App Group identifiers change only in release tasks.
