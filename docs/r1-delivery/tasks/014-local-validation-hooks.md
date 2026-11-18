---
id: "014"
trail: B
repository: et/unpolar/unpolar
depends_on: ["013"]
status: Planned
---
# 014. Install executable local validation hooks

**[design choice]** Hooks call maintained validation and preserve existing capture.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Validation layers](../../20-enforcement.md#202-layers)
- [Entire settings](../../17-entire-architecture.md#settings-to-preserve)

## Deliver

1. Inspect existing repository hooks and their ownership before installation.
   Chain supported Entire capture behavior instead of replacing it.
2. Install executable repository-local pre-commit/pre-push hooks through bootstrap,
   invoking the same real `make check-fast` and `make check` targets as CI.
3. Make repeated installation idempotent and document recovery from interrupted
   setup. Preserve exit statuses and unsupported existing-hook conflicts.
4. Require a performance scope outcome before publication; task 018 connects the
   real PERF-09 command when the app exists. Earlier no-app outcomes are explicit,
   not missing-command successes. App-affecting missing device results block push.

## Verification and evidence

In a disposable fixture repository, show a validation failure blocks commit/push,
capture hooks still run, and a second bootstrap does not duplicate execution.
Verify no global Git configuration or checkpoint-upload setting changes.

## Stop conditions

Do not overwrite unfamiliar hooks, use `--no-verify` or silently skip a check whose
prerequisite is absent. Report installation conflicts with the exact safe next step.

## Acceptance

Executable local hooks enforce maintained checks, retain capture behavior and
leave user/global settings untouched.
