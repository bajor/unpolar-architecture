---
id: "P14"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P13-bdd"]
status: Planned
---
# P14. Share check scripts and install pre-commit and pre-push hooks

**[user requirement, 2026-11-18]** The same scripts run locally and in Buildkite,
including `visual-check`. Automate as many applicable `AGENTS.md` rules as
practical so failures are caught before a Buildkite run. This task absorbs task
014.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Validation layers](../../20-enforcement.md#202-layers)
- [Entire settings](../../17-entire-architecture.md#settings-to-preserve)
- [Shared pipeline code](../../24-buildkite-automation.md#245-shared-and-local-pipeline-code)

## Dependencies

- The checks of tasks P01 to P13, which this task runs from hooks.

## Deliver

1. Extend task P01's pre-commit and pre-push hooks, which already chain
   Entire's capture hooks: pre-push also runs the performance and verification
   checks for the pushed commit. A second `make bootstrap` changes nothing.
2. Every check is one script called through a `make` target. Hooks and
   Buildkite steps call the same targets; no check logic lives in hook files or
   pipeline YAML. The one hook-only target is `make check-perf-reports` (PERF-12,
   [section 20.2](../../20-enforcement.md#202-layers)).
3. List every rule in the root and nested `AGENTS.md` files in the gate catalog
   as: automated (gate, command, stage), automated by a named later task, or
   judgment (the skill that covers it). Automate now the practical ones no
   other task owns, such as no Mermaid blocks and text diagrams at most 80
   columns.
4. Check with the installed help and one observed run whether
   `entire trail create` runs Git pre-push hooks. If it does not, record the
   gap; task 015's harness safeguard and task P15's CI become the enforcement
   points.

## Verification and evidence

In a disposable fixture repository, show a failing check blocks commit and
push, capture hooks still run, and a second bootstrap does not run hooks twice.
Seed one violation per newly automated rule. Verify no global Git setting or
checkpoint-upload setting changed.

## Stop conditions

Do not overwrite unfamiliar hooks, use `--no-verify` or skip a check whose
prerequisite is missing. Report a hook conflict with the safe next step.

## Acceptance

- A seeded `visual-check` failure blocks the commit, and a missing device
  record blocks the push of an app change.
- Each newly automated rule fails on its seeded violation, locally and in CI.
- Every `AGENTS.md` rule appears in the catalog list with one classification.
- The trail-creation hook behavior is recorded from an observed run.
