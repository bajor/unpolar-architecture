---
id: "041c"
trail: E
repository: github.com/bajor/unpolar
depends_on: ["041b"]
status: Planned
---
# 041c. Add local `npx e2e` macOS app E2E suite in `pre-push`

**[user requirement, 2026-12-20 UTC; ADR-0079]** Verify user-visible macOS
(`UnpolarMacOS.app`) behaviors end-to-end with `npx e2e` (`@e2e-dev/desktop`
over the macOS Accessibility tree) strictly locally on `pre-push` (never in
GitHub Actions CI).

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0079](../../adr/0079-local-pre-push-app-e2e-tests-with-npx-e2e.md)
- [Enforcement layers and SMK-02](../../20-enforcement.md#202-layers)
- [Apple smoke and E2E verification](../../22-apple-verification.md#223-debugging-and-observable-smoke-verification)
- [Task 041b](041b-ios-app-e2e-shell-and-pre-push-hook.md)

## Deliver

1. Pin `@e2e-dev/desktop` (Apache-2.0) as a dev-only dependency in
   `package.json` and `pnpm-lock.yaml`, register it in `licenses.yaml`
   (`LIC-01`, `OSS-01`), and verify zero desktop-driver or `e2e` code enters
   any built app, Safari extension, or release archive (`REL-01`).
2. Extend root `e2e.config.ts` with the `@e2e-dev/desktop` target pointing to
   the locally built `UnpolarMacOS.app` bundle.
3. Add `Makefile` target `make check-e2e-macos` and wire it into
   `make check-e2e` (gate `SMK-02`, Stage `P` only, called from
   `.githooks/pre-push` and never from `.github/workflows/*.yml`):
   - `make check-e2e` selects `make check-e2e-macos` via `tools/repo affected`
     whenever `platform-apple-macos`, any of its transitive dependencies, or
     `e2e.config.ts` changed, skipping cleanly on docs-only or iOS-only pushes.
   - `make check-e2e-macos` verifies `npx e2e doctor` including macOS
     Accessibility permission (`AX` API) and builds `UnpolarMacOS.app` before
     running `npx e2e run` on `platform/apple/macos/e2e/*.e2e.ts` with replay
     caching; missing Accessibility permission or host prerequisites fail
     closed with clear setup instructions.
4. Author behavioral E2E journeys under `platform/apple/macos/e2e/` covering
   all Group E macOS app capabilities (`040`, `041`, `041a`):
   - **Agreement gate (EN & PL):** fresh install starts with missing agreement;
     declining refuses use; accepting enters the main macOS shell.
   - **macOS Safari extension setup & empty-filter handoff:** onboarding screen
     surfaces Safari extension state (`SFSafariExtensionManager`), exposes the
     Safari extension preferences action, and hands off to the Filters empty
     state.
   - **Sites & `DecisionSettings`:** global filtering switch, `DecisionSettings`
     controls (timeout, window, cache + hover/keyboard info popovers), and
     per-site toggle behavior (using the `020a` fixture catalog configuration
     alongside the explicit empty-live-catalog state until task `045a` bundles
     X and Instagram) persist across app relaunch.
   - **Legal & About:** displays active agreement + version, consent summary,
     local-inference AI Notice, and generated Acknowledgements.
   - **Withdrawal & confirmed local reset:** withdrawing agreement refuses
     filtering while keeping local reset reachable; confirming local reset
     restores clean defaults across app relaunch.
   - **R1 scope guard:** zero collection, minus/undo, iCloud sync,
     imported-site, model-import, or Premium UI controls appear anywhere.

## Verification and evidence

Native unit/tooling tests (`@task-041c`, `@REQ-INFORMED-CONSENT`,
`@REQ-AGENCY`, `@REQ-SITE-CHOICE`, `@REQ-SENSITIVE-BY-DEFAULT`, `@REQ-FREE`,
`@REQ-CONFIG-SYNC`) plus real local `npx e2e` execution on `UnpolarMacOS.app`:
- **B1.** Given a fresh `UnpolarMacOS.app` launch, when the macOS `npx e2e`
  suite runs through decline, accept, Safari setup guide, Sites &
  `DecisionSettings` edits + info popovers across relaunch, Legal & About,
  withdrawal, and confirmed local reset, then every behavioral assertion passes
  with zero R2/Premium controls visible.
- **B2.** Given a `platform-apple-macos`-affecting change, when
  `.githooks/pre-push` runs `make check-e2e`, then `make check-e2e-macos`
  executes and blocks the push on a failing macOS E2E assertion; given an
  iOS-only or docs-only push, `make check-e2e-macos` is skipped cleanly.
- **B3.** Given missing macOS Accessibility (`AX`) permission or failing
  `npx e2e doctor`, when `make check-e2e-macos` runs, then it exits non-zero
  with actionable instructions rather than passing silently.
- **A1.** Given `.github/workflows/*.yml`, when audited, then zero CI workflows
  invoke `make check-e2e-macos`, `make check-e2e`, or `npx e2e` (`SMK-02`
  remains local `pre-push` Stage `P` only).

## Seeded deviations

- Break a Group E macOS behavior (for example drop persistence of a
  `DecisionSettings` edit across relaunch or omit Acknowledgements in Legal &
  About): **B1** and **B2** fail and block local `pre-push`.
- Invoke `make check-e2e-macos` in `.github/workflows/ci.yml`: **A1** fails.
- Let `make check-e2e-macos` exit `0` when `npx e2e doctor` reports missing
  Accessibility permission: **B3** fails.

## Stop conditions

Never add `make check-e2e-macos` or `npx e2e` to GitHub Actions CI. Never
commit credentials, personal accounts, or real user text (`HYG-01`). Never
weaken Accessibility assertions into launch-only or screenshot-only checks.

## Acceptance

`make check-e2e-macos` runs real `@e2e-dev/desktop` behavioral assertions
against `UnpolarMacOS.app` locally on `.githooks/pre-push` for macOS-affecting
pushes, blocks broken Group E behaviors, and stays excluded from CI workflows.
