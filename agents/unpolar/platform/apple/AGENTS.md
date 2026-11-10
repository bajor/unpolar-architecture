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
- Live inference runs only in the native extension handler, with the student
  model the containing app already verified and compiled into the App Group
  container. The handler never downloads, compiles or validates models. Load
  lazily, unload on memory warning, stay inside `perf/budgets.yaml`.
- Background script batches items; never send one native message per item.
- Do not change `UIRequiredDeviceCapabilities` or deployment targets. The device
  floor is a product decision in ADR-0021 and cannot be tightened after release.
- Signing, entitlements and App Group identifiers change only in release tasks.
