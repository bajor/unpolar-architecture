# AGENTS.md: platform/apple

This directory composes features into the iOS, iPadOS and macOS app and the
Safari Web Extension. It holds wiring only: no decisions, no persistence logic.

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
  compiled into the App Group container. The handler never downloads, compiles
  or validates models. Load lazily, unload on memory warning, stay inside
  `perf/budgets.yaml` and `perf/memory-ledger.yaml`.
- Background script batches items; never send one native message per item.
- unpolar runs only on devices at or above the tested floor (ADR-0026).
  Check `DeviceFloor` before any model load and show the unsupported screen
  below the floor; never add a fallback that runs models there. Capability
  keys, macOS architectures and deployment targets come from `device_floor`
  in `perf/budgets.yaml`, a protected file; changing them needs a new
  device measurement.
- The iOS model runs on Core ML `cpuOnly` by default and must meet its budget
  there: iOS 27 restricts background Neural Engine use. The Neural Engine stays
  off until the energy run enables it; GPU compute units are forbidden
  (they used up to 187 MB and lost the handler in M-2026-11-11).
- One serial executor owns each loaded model: one load or batch at a time.
  Write the in-flight marker before each batch and step down when a new process
  finds a stale one (architecture section 30.6).
- Signing, entitlements and App Group identifiers change only in release tasks.
