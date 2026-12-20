---
id: "074b"
trail: I
repository: github.com/bajor/unpolar
depends_on: ["074a", "072m"]
status: Planned
---
# 074b. Extend local `npx e2e` macOS app E2E suite for filters, starter library, Try it and model preparation

**[user requirement, 2026-12-20 UTC; ADR-0079]** Extend the local `pre-push`
macOS `npx e2e` suite (`041c`, gate `SMK-02`, never in CI) to verify every
Group I user-facing `UnpolarMacOS.app` capability end-to-end once task `074`
and the persistent macOS XPC inference service (`072m`) are in place.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0079](../../adr/0079-local-pre-push-app-e2e-tests-with-npx-e2e.md)
- [Task 041c](041c-macos-app-e2e-shell-pre-push.md)
- [Task 072m](072m-macos-persistent-xpc-inference-service.md)
- [Task 074](074-filter-editor-and-try-it.md) and [Task 074a](074a-ios-app-e2e-filters-and-try-it.md)
- [ADR-0060](../../adr/0060-summed-dim-probability-and-threshold-help.md) and [ADR-0066](../../adr/0066-three-ios-nine-macos-questions.md)

## Deliver

1. Extend `platform/apple/macos/e2e/` (executed solely by local `pre-push`
   `make check-e2e-macos` / `make check-e2e`, never in GitHub Actions CI) with
   `@e2e-dev/desktop` end-to-end behavioral journeys covering all Group I macOS
   app functionalities from tasks `074` and `072m`:
   - **`ModelPreparation` & provenance:** verify first-launch preparation
     progress/ready state, `NeedsPreparation` recovery banner (with "Try it"
     disabled until a valid `PreparationStamp` exists), and the read-only
     **Legal & About** active-model provenance row naming `basal-omni-pico-Q8_0`.
   - **Bundled X & Instagram site switches (`045a`):** verify both `x` and
     `instagram` appear in Sites & Settings enabled by default on fresh
     install, toggling either off persists across app relaunch, and global
     filtering disable/re-enable preserves explicit per-site off choices.
   - **Domain filter lifecycle:** create filters for `x.com` and
     `instagram.com`, verify `twitter.com` resolves to `x.com`'s single
     canonical slot (naming the held filter and offering confirmed replace),
     verify unmapped domains appear under "No site covers this domain", and
     verify enable/disable, edit, delete, and persistence across relaunch.
   - **macOS question, answer, dim-switch & threshold rules:** verify up to
     **9 questions** per domain filter on macOS (`ADR-0066`) and the
     hover/keyboard info popover explaining early exit and latency; verify
     2–5 answers per question, reorder preservation of dim switches, invalid
     all-on/all-off save refusal, and threshold editing (0.05–0.95 step 0.05)
     with its hover/keyboard ADR-0060 info popover.
   - **EN/PL charset & `PromptFitPort` counters/refusals:** verify live
     character and post-token allowance counters update while typing, verify a
     disallowed non-EN/PL character is refused by name, and verify an
     over-token-budget draft preserves the draft and displays the
     `PromptFitPort` counts and info popover.
   - **Starter library:** verify all three locked EN/PL starter templates are
     present and inactive by default, and can be added to or replace a domain's
     filter after confirmation.
   - **"Try it" preview over persistent XPC (`072m`):** run on synthetic
     typed/pasted text through `macos-decision`, assert answer probabilities
     render, confirm threshold or dim-switch tweaks re-apply probabilities
     without re-running inference, confirm question/answer edits re-run
     inference, confirm empty text prompts for input without invoking
     inference, and verify zero disk writes or network calls.
2. Refresh synthetic `e2e` replay caches cleanly (zero secrets or real user
   text) and keep local `pre-push` affected-closure selection accurate for
   `filter-settings`, `model-management`, `platform-apple`, and
   `platform-apple-macos`.

## Verification and evidence

Real local `make check-e2e-macos` run on `UnpolarMacOS.app` plus targeted tests
(`@task-074b`, `@REQ-USER-FILTERS`, `@REQ-MODEL-ATOMIC`,
`@REQ-LOCAL-INFERENCE`, `@REQ-RUNTIME-PROMPTS`, `@REQ-AGENCY`):
- **B1.** Given `UnpolarMacOS.app` with Group I and persistent XPC (`072m`)
  active, when `make check-e2e-macos` executes the full filter (up to 9
  questions), starter-library, `PromptFitPort`, `ModelPreparation`, and
  "Try it" journeys, then every behavioral assertion passes with zero network
  egress and zero leaked R2 controls.
- **B2.** Given a change to `filter-settings`, `model-management`, or
  `platform-apple-macos`, when local `.githooks/pre-push` runs
  `make check-e2e`, then `make check-e2e-macos` runs automatically and blocks
  the push if any Group I macOS behavioral journey fails.
- **A1.** Given `.github/workflows/*.yml`, when audited, then
  `make check-e2e-macos` and `npx e2e` remain strictly absent from GitHub
  Actions CI (`SMK-02` Stage `P` only).

## Seeded deviations

- Cap macOS filters at 3 questions instead of 9, or fail to show the ADR-0060
  threshold info popover on hover/keyboard focus: **B1** and **B2** fail and
  block local `pre-push`.
- Re-run inference when only the threshold slider moves in "Try it": **B1**
  fails.
- Allow `make check-e2e-macos` to run from `.github/workflows/ci.yml`: **A1**
  fails.

## Stop conditions

Never add `make check-e2e-macos` to GitHub Actions CI. Never use real user text
or personal accounts in "Try it" fixtures (`HYG-01`). Never treat local
`npx e2e` runs as `PERF-01`/`PERF-02` physical performance evidence.

## Acceptance

The local `pre-push` macOS `npx e2e` suite exercises and guards all R1 macOS
app functionalities end-to-end (shell + filters up to 9 questions + starter
library + "Try it" via XPC + model preparation) without entering CI.
