# AGENTS.md: platform/apple/shared (shared, ios, macos)

Owned by `platform-apple` (`platform/apple/shared/`); sibling modules
`platform/apple/ios/` (`platform-apple-ios`) and `platform/apple/macos/`
(`platform-apple-macos`) keep disjoint ownership under `OWN-01` and inherit
these rules when composing features into the iOS, iPadOS and macOS apps
and the Safari Web Extension. It holds wiring only: no decisions, no persistence logic.
R1 wires local model preparation, inference, user filters, consent and bundled
sites (`x` and `instagram`; ADR-0055, ADR-0062, ADR-0064). Never add model
import to R1 (ADR-0055), and never add collection, `device-sync`, CloudKit,
an iCloud entitlement, training or `training-export` dependencies to any
release (ADR-0081, REL-01).

- Build and test with `make apple-test DESTINATION=ios-simulator` or
  `DESTINATION=macos`. Use the `apple-build-verify`, `apple-debug` and
  `apple-smoke-test` skills. Use Apple tooling only: `xcrun mcpbridge` for
  interactive Xcode work, `xcodebuild`, `simctl`, `devicectl`, `xcresulttool`
  and `xctrace` for scripted work. Do not add another Xcode MCP server or wrapper.
- Swift 6 language mode, complete strict concurrency, warnings are errors. Do
  not fix concurrency errors with blanket `@MainActor` or `@unchecked Sendable`.
- On iPhone and iPad the message path is content script, then background script,
  then the native app extension. The containing app is not running while the
  user browses. Do not route inference through it.
- Live inference runs only in the native extension handler, mapping bundled
  default weights read-only directly from the signed bundle after verifying
  the tiny `PreparationStamp` in the App Group container (never copying
  bundled weights into App Group or holding open SQLite WAL locks in the
  handler, ADR-0064). The handler never downloads, prepares or validates
  models. Load lazily (decoupled from per-post timeout), drop the result cache on `DispatchSource` `.warning` and unload on `DispatchSource` `.critical` or `os_proc_available_memory()` / cap pressure, and stay inside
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
