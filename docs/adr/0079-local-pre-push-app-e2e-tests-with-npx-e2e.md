---
type: ADR
status: Accepted
amends: "0064 and 0078 (adds local-only pre-push app E2E verification gate SMK-02 with npx e2e)"
---
# ADR-0079: Local pre-push iOS and macOS app E2E tests with `npx e2e`

## Context

`SMK-01` runs native `XCUITest` smoke journeys through `xcodebuild`, and
`P10`/`P12` verify native component usage and visual tokens. Those checks
exercise structural contracts and scripted UI trees, but do not yet drive the
complete user-visible iOS and macOS app flows end-to-end the way a person uses
the apps across fresh install, agreement, onboarding, settings, filter editing,
starter templates, "Try it" preview, withdrawal, and local reset.

On 2026-12-20 UTC the owner decided to add behavioral end-to-end tests for both
the iOS/iPadOS app and the macOS app using `npx e2e` (`e2e`), placed at the
points in R1 where those app behaviors land, and executed **only locally on
`pre-push`** (never in GitHub Actions CI).

**[verified]** Package metadata queried from npm on 2026-12-20:

- `e2e` (`0.26.1`, `Apache-2.0`, `https://e2e.com`,
  `https://github.com/e2e-inc/e2e`): SDK, runner, and CLI for agentic
  end-to-end testing combining natural-language agent actions with
  deterministic assertions and replay caching (`npx e2e run`, `npx e2e doctor`,
  `npx e2e cache`).
- `@e2e-dev/mobile` (`0.13.1`, `Apache-2.0`): mobile engine for iOS built on
  `agent-device`.
- `@e2e-dev/desktop` (`0.1.1`, `Apache-2.0`): desktop engine driving native
  macOS apps through the macOS Accessibility tree (`AX` API).

## Decision

1. **Adopt `npx e2e` for local behavioral app E2E verification (`SMK-02`) [owner decision, 2026-12-20].**
   Pin `e2e`, `@e2e-dev/mobile`, and `@e2e-dev/desktop` as dev-only dependencies
   in `github.com/bajor/unpolar`'s `package.json`, `pnpm-lock.yaml`, and
   `licenses.yaml` (`LIC-01`, `OSS-01`). None of these packages may enter any
   built app, Safari extension, or release archive (`REL-01`).
   Keep root `e2e.config.ts` and `tests/e2e/**` in `modules.yaml` `root_set`
   (with `e2e.config.ts` in `tools/repo/protected-paths.yaml`, `POL-01`), so
   `platform-apple-ios` and `platform-apple-macos` remain purely
   `languages: [swift]`. Store platform suites under `tests/e2e/ios/` and
   `tests/e2e/macos/`.
   **[assumption]** `@e2e-dev/desktop` (`0.1.1`, in-process Rust AX driver)
   compatibility with signed macOS hardened-runtime Debug builds of
   `UnpolarMacOS.app` is unverified until card `041c` qualifies it locally.
2. **Run strictly locally on `pre-push`, never in CI [owner decision, 2026-12-20].**
   - Define gate **`SMK-02`** in [section 20.3](../20-enforcement.md#203-gate-catalog)
     with command `make check-e2e` and **Stage `P` only** (never Stage `B`, `N`,
     or `R`).
   - `.githooks/pre-push` invokes `make check-e2e` alongside `make check`,
     preserving `GEN-01` make-target delegation (`check-hooks-and-ci`).
   - No GitHub Actions workflow (`.github/workflows/ci.yml`, `nightly.yml`,
     `release.yml`) may invoke `make check-e2e`, `make check-e2e-ios`,
     `make check-e2e-macos`, or `npx e2e`.
   - `make check-e2e` queries `tools/repo affected` to run only the affected
     platform suite(s) (`make check-e2e-ios` for `platform-apple-ios`, its
     transitive dependencies, or `tests/e2e/ios/**`; `make check-e2e-macos` for
     `platform-apple-macos`, its transitive dependencies, or
     `tests/e2e/macos/**`; both on `e2e.config.ts` changes).
     Docs-only and non-app pushes skip cleanly with an explicit notice.
   - When an app suite is selected on macOS, missing local prerequisites
     (`npx e2e doctor`, iOS Simulator/device per
     [ADR-0078](0078-simulator-fallback-for-functional-device-checks.md), or
     macOS Accessibility permission for `@e2e-dev/desktop`) fail closed rather
     than passing silently.
3. **Place four R1 tickets at the two natural app-capability milestones [design choice].**
   - Group E (after `041a`, parallel to `074` so `@e2e-dev/desktop` `0.1.1`
     qualification never stalls filter/inference delivery):
     [`041b`](../r1-delivery/tasks/041b-ios-app-e2e-shell-and-pre-push-hook.md)
     (iOS harness, `pre-push` hook, `GEN-01` CI-exclusion guard, and shell E2E)
     and [`041c`](../r1-delivery/tasks/041c-macos-app-e2e-shell-pre-push.md)
     (macOS `@e2e-dev/desktop` qualification and shell E2E).
   - Group I (after `074` + `041b` for iOS, and `074a` + `041c` + `072m` for
     macOS, joining into `061` before release):
     [`074a`](../r1-delivery/tasks/074a-ios-app-e2e-filters-and-try-it.md)
     (iOS bundled sites, filters, starter library, "Try it", and
     `ModelPreparation` E2E) and
     [`074b`](../r1-delivery/tasks/074b-macos-app-e2e-filters-and-try-it.md)
     (macOS equivalent over the persistent XPC service `072m`).
4. **Privacy and credential hygiene.**
   All `npx e2e` fixtures use synthetic text only, never personal accounts or
   real user content. Model-provider credentials stay outside git (`HYG-01`),
   and any committed replay cache stores only synthetic test steps.

## Enforcement

- `GEN-01` (`check-hooks-and-ci`) confirms `.githooks/pre-push` delegates to
  `make check-e2e` (`SMK-02`, Stage `P` only) and no `.github/workflows/*.yml`
  file invokes `check-e2e*`.
- `LIC-01`, `OSS-01`, `REL-01`, and `HYG-01` enforce Apache-2.0 dev-only
  pinning, zero bundle leakage, and zero committed credentials.

## Trade-offs and consequences

- **Earlier behavioral confidence on real app binaries:** every local push
  touching iOS or macOS app code exercises user-visible journeys before code
  reaches GitHub Actions.
- **Accepted trade-off (local-only authority):** because `SMK-02` runs only on
  local `pre-push` and not in CI, GitHub Actions merge authority remains on
  `APL-01`, `SMK-01`, `BDD-01`, and `TEST-01` ([section 20.2](../20-enforcement.md#202-layers)).
  This keeps CI free of third-party LLM credentials, interactive macOS GUI/AX
  permissions, and extra macOS runner minutes.
- **Host and GUI session requirement:** pushing app-affecting changes from a
  developer Mac requires local Xcode Simulator availability (`ADR-0078`),
  configured `e2e` replay cache or local provider login (`npx e2e doctor`),
  and — for macOS-affecting pushes — an unlocked local macOS GUI session with
  Accessibility permission (as previously noted in `ADR-0073` for
  `UnpolarMacOSUITests`). Pushing macOS-affecting changes while the Mac screen
  is locked fails closed in `.githooks/pre-push`; unlock the session and push
  again rather than bypassing hooks with `--no-verify`.
