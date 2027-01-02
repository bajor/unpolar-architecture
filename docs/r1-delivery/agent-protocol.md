# Agent execution protocol

**[user requirement, 2026-12-06 UTC; amended 2027-01-01 UTC by ADR-0101]**
R1 is inference-only plus primitive imported site documents ([ADR-0055](../adr/0055-inference-only.md),
[ADR-0098](../adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)):
a `Deferred` card cannot run in R1. **R2** is performance research (reports
only, zero product or engine code changes, starting after R1 `065` and `065a`;
[ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
**R3** is decision and optimizations (`R3-DEC-01` owner decision on Rust vs
`llama.cpp`, `R3-DEC-02` backlog reconciliation, R2-ranked Apple optimization
experiments `O05`–`O15`), followed after `O15` by compliant custom dense model
import (`BYOM-01`..`BYOM-07`, `077`, `FV-04`) and optional Core ML `ANE-01`
without blocking the June 2027 DSS talk. No releases exist after R3. No release
has paid/Premium features, subscriptions, user data collection/telemetry,
CloudKit/iCloud sync, model training/fine-tuning, or non-Apple product builds.
Older deferred steps never authorize R2–R3 capabilities inside R1.

**Release parameterization (`--release R1|R2|R3|OPT`):** This protocol governs
R1 (`docs/r1-delivery/{README,HANDOFF,tasks}`), R2 (`docs/r2-delivery/` +
`O01`–`O04`, `O13` under [`r2-delivery-contract.yaml`](../specs/r2-delivery-contract.yaml)),
R3 (`docs/r2-delivery/` + `O05`–`O15`), and optimization cards (`--release OPT`).
When executing an **R2** research card, make zero product or engine code
changes. When executing an **R3** card, apply the active branch guardrails
locked by `R3-DEC-01`/`R3-DEC-02` while preserving R1 imported site documents.


**[design choice]** Apply this protocol to one task at a time. It describes how
to deliver the backlog; it does not define new product requirements or override
the repository's AGENTS.md. The [index](README.md) owns task order and grouping.

## Authority and scope

- Read [product intent](../02-product-business-architecture.md#20-product-intent-and-user-control),
  the [release matrix](../25-roadmap.md#254-releases-after-bootstrap) and the
  task's source sections. Link to their rules; do not redefine REQ IDs.
- Implement only R1 functionality. Since
  [ADR-0055](../adr/0055-inference-only.md) (2026-12-06) and
  [ADR-0062](../adr/0062-r1-bundles-x-and-instagram.md) (2026-12-08), R1 is
  inference only plus primitive imported site documents (`ADR-0098`): the
  agreement, uniform removable X and Instagram defaults with Restore defaults,
  user-pasted declarative site documents with `(i)` AI authoring instructions
  (`SITE-02`, `URL-01`), inference, dimming and reveal, user filters with "Try
  it" on typed text, and the scheduled prebuilt defaults as its only model
  assets. Do not run a card whose status is `Deferred` or `Withdrawn`, and
  leave out the steps of a kept card that build or verify custom model import.
  Keep `feedback-collection`, `device-sync`, `training-export`, `local-collection`,
  `paid-training`, `StoreKit`/billing, training, distillation, and CloudKit out
  of the app and its dependency closure in every release, and add no other model
  asset or invalid `optional_host_permissions` entry (R1 requires exact
  `"optional_host_permissions": ["https://*/*"]` per
  [ADR-0098](../adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md))
  in R1 (`REL-01`, `SITE-01`, `SITE-02`,
  [ADR-0064](../adr/0064-architecture-review-hardening.md),
  [ADR-0081](../adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
  [ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
- Use [feature ownership and allowed dependencies](../05-monorepo.md#56-allowed-dependencies).
  Keep decisions in their authoritative feature; use composition for wiring.
- Prefer native platform capabilities, existing code and maintained dependencies.
  Do not build generic event sourcing, a scraping framework, a mutation runner,
  a trusted evidence service or anticipated R2 adapters.
- Gaps in mandatory rules need a gate in the
  [catalog](../20-enforcement.md#203-gate-catalog) before implementation relies
  on them. Proposed task checks are not executed evidence.
- Behavioral acceptance scenarios (`BDD-01`, [follow-up protocol](bdd-follow-ups.md))
  are written as native Swift Testing (`@Test`), Vitest and XCUITest tests
  inside each implementation PR rather than blocking on a separate Swift 6
  Gherkin `.feature` runner ([ADR-0064](../adr/0064-architecture-review-hardening.md)).

## Start a task

1. Verify the target repository, current source, `git status --short --branch`
   and remotes. Preserve existing work. Task metadata names the eventual target,
   not a claim that the product repository exists.
2. Run `entire agent-help` and `entire status --json`. Retrieve scoped intent and
   use Entire Graph before structural source hunting. Read current source after
   graph results; historical findings do not establish current behavior.
3. Resolve `depends_on` through the index. Require accepted, merged prerequisite
   revisions and their evidence; record their full commit IDs in the handoff.
   Verify existing repository/remotes first (`github.com/bajor/unpolar` and
   `github.com/bajor/unpolar-inference` already exist per `HANDOFF.md`); authorize
   repository creation only if a target repo is missing (`036a` for
   `github.com/bajor/unpolar-sites`, late-R1 `071c` for
   `github.com/bajor/unpolar-post-training`, or R6 `066b` which extends it),
   and authorize P01 import.
4. Read nested instructions and inspect CI and maintained check entry points.
   Run the applicable baseline. Before `make` exists, use the task's direct
   documented checks; creating a target belongs to its infrastructure task.
5. State the approach, trade-offs and exact exclusions. Split work that cannot
   be understood completely in 15 minutes before coding, updating task links.
6. Apply [R1 performance scope and baseline selection](../29-device-performance.md#2981-r1-pre-publication-regression-check)
   before editing. Once task P09 qualifies the root `perf-check` skill,
   use it; before then the same authoritative procedure and native commands apply.

## Bootstrap without false passes

Task 001 settles this sequence in the authoritative architecture
([r1-delivery-contract.md](r1-delivery-contract.md#bootstrap-gate-introduction),
[r1-delivery-contract.yaml](../specs/r1-delivery-contract.yaml)). Introduce
checks against real fixture or module behavior before a consuming feature merges.
The live registry claims only delivered portions. A bootstrap build may validate
the implemented foundation, but may not claim a complete R1 release pass.

An applicable empty selector, unsupported source form, exhausted generator or
missing required device result fails. Future model/training cases are not run
or called passing in R1. The final release gate requires the complete R1 scope,
not just the subset currently present in the registry. Do not use an environment
override, optional gate or fake success command to escape this distinction.

Task P01 establishes the real foundation pipeline, required host check and
POL-01/PKG-01 maintainer block before the first product merge. Later foundation
tasks extend those same mechanisms. Architecture Group A tasks 001 to 005 and
026c run directly in `github.com/bajor/unpolar-architecture` starting on Day 1 under
`verify-unpolar-architecture` and `verify-performance-sync`
([ADR-0067](../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)),
and task 008 synchronizes `architecture.lock.json` into `github.com/bajor/unpolar`.

## Implementation and checks

1. Use the smallest correct change. Preserve one owner for each rule and store;
   do not add an abstraction until the current use requires it.
2. Keep domain decisions pure and inputs immutable. Pass clock values, IDs and
   random draws explicitly. Keep source free of inline lint/type suppressions
   (`LINT-01`, superseding `CMT-01` per ADR-0064); normal docstrings, `ponytail`
   markers and concise FFI/safety notes are allowed, and non-obvious design
   decisions belong in Markdown and tests.
3. Treat page messages as hostile data. Raw sensitive text never
   enters logs, exceptions, screenshots, CI uploads or Entire transcripts. Use
   synthetic fixtures and privacy-safe errors.
4. Add the smallest meaningful behavioral coverage at the failure's boundary.
   Use property tests for state transitions, integration tests for transactions
   and process boundaries, and smoke tests for actual user journeys. Follow the
   selected test-unit-review skill for new tests; avoid repeated assertions.
5. Seed a representative failure for a new gate. Record why the original case
   fails, why the corrected case passes, and which exact inputs were checked.
6. Run the maintained relevant local CI gate, not just a smoke test. Once present,
   this includes `make check-fast`, `make check`, and the task's native, fixture
   or performance commands. Every native command uses an explicit destination.
7. **Mac-free Rust, Rex Linux offload, and Mac disk preflight (`ADR-0100`):**
   Never install or run a local Rust toolchain (`rustc`, `cargo`, `rustup`,
   `rust-analyzer`) on `floor-mac`. Offload all Rust workloads and all
   Linux-testable checks (Python, Node/TypeScript/pnpm/Vitest/ESLint,
   architecture/contract checks, static site builds, `check-fast-portable`) to
   `linux-opt-host` via Rex (`$UNPOLAR_LINUX_HOST`, `tools/rex-offload`, and
   auto-offloading `Makefile` targets) so `floor-mac` stays dedicated to
   Apple-native builds, Safari, Metal, Simulator, and physical `floor-mobile`
   runs. Before executing Apple-native builds/tests on `floor-mac`, run
   `tools/rex-offload --mac-preflight` to enforce zero local Rust and
   auto-prune stale `> 12h` artifacts/caches whenever disk space is low
   (`< 15 GiB`, hard fail `< 5 GiB`).
8. **Ticket-scoped verification relevance gate [owner decision, 2027-01-01]:**
   Run Simulator `xcodebuild` (`check-apple`, `apple-test`, `apple-smoke`),
   local `npx e2e` (`make check-e2e`), and physical `floor-mobile` / `floor-mac`
   tests **only on tickets where they make sense** — i.e. changes that affect
   Apple app UI, shell, Safari Web Extension, Xcode project/Swift dependencies,
   `tests/e2e/**`, Apple/E2E verification runners (`tools/repo/e2e_runner.py`),
   app/E2E package dependencies (`@unpolar/sites`, `e2e`, `@e2e-dev/*`),
   model/inference runtime, or `device_perf: true` hot paths.
   Skip physical device runs, Simulator builds, and `npx e2e` completely on
   docs-only, skills-only, CI workflow, unrelated Python tooling
   (`tools/repo/**` outside Apple/E2E runners), or pure non-Apple TypeScript
   tickets (in `github.com/bajor/unpolar`, local `.githooks/pre-commit` keeps
   `check-apple --staged` strictly to fast `project.yml`/`Unpolar.xcodeproj`
   drift checks, and `.githooks/pre-push` scopes `check-pre-push-apple` and
   `make check-e2e` strictly to affected targets).
   For Apple and Safari tasks that *do* require runtime verification, follow
   the mandatory 3-stage verification sequence scoped to the card's required
   platforms and device matrix: (1) run fast host checks (SwiftPM, Vitest,
   Python), then (2) run simulator/local `xcodebuild` build and unit/layout
   checks (targeted platform commands for single-platform iteration, or
   `make check-apple`; `make check-pre-push-apple` counts for Stage 2 only when
   it actually executes `make check-apple`, otherwise run `make check-apple` or
   the required platform command directly), then (3) run physical
   verification strictly for the platforms and devices required by the card —
   skipping physical mobile devices on macOS-only cards (e.g. `041c`),
   preserving explicit multi-device baseline matrices where required (e.g.
   `065a` Mac + iPhone + iPad per
   [ADR-0099](../adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md)
   Decision 1), and following
   [`implement-next-r1-ticket`](../../.agents/skills/implement-next-r1-ticket/SKILL.md)
   Phase 2 Stage 3 for interchangeable single-`floor-mobile` device selection
   (never substituting `iPhone Air` when a card pins specific hardware or a
   memory tier such as `078p`'s 8 GB requirement), plus `floor-mac` when
   required by the task. Do not spend physical device cycles before stages 1
   and 2 pass, and do not run physical hardware tests on tickets that only need
   host or Simulator checks. Record unavailable and documented remote-only
   checks separately. When a mobile check is required and neither physical
   `iPhone Air` nor physical `iPad Air M3` is available, run the task's
   functional device checks on the Mac's iOS Simulator (`iPhone Air`, or `iPad
   Air 11-inch (M3)` for iPad-specific layout checks) and record them as
   `simulated`; the checks listed in point 2 of
   [ADR-0078](../adr/0078-simulator-fallback-for-functional-device-checks.md)
   never fall back.

## Verification and publication

1. Inspect the actual complete diff. Every changed line must trace to this task.
   Update the feature verification runbook when its access path changes.
2. Commit each verified logical change. Fetch and rebase onto the updated base;
   rerun affected checks when validated inputs change. Do not bypass hooks or
   push a known local failure hoping CI will fix it.
3. Publish with the repository host's workflow. Run `git push -u origin <branch>`
   with local Git hooks enabled (never `--no-verify`) before running
   `entire trail create`, so `.githooks/pre-push` (including local-only
   `make check-e2e` once `041b` lands per
   [ADR-0079](../adr/0079-local-pre-push-app-e2e-tests-with-npx-e2e.md)) always
   runs even if `entire trail create` bypasses Git hooks. Reuse the group's
   intent trail and create one small branch change per implementation task.
   Shared GitHub repositories keep their own PR workflow and canonical remotes.
   For `main`, nightly, release and explicit perf/engine branches, record
   PERF-09's outcome on `floor-mobile` + `floor-mac` under section 29.8.1
   (ADR-0064 and ADR-0065; never blocking local `pre-push` or docs-only commits,
   and `P13` two-commit `verification/history/` files are retired in favor of
   CI/trail evidence).
4. Obtain independent review of the final local commit **before every push**,
   in a fresh read-only session with no implementation context (no `--resume`
   or `--continue`), invoked through the health-checked runner
   `.agents/skills/implement-next-r1-ticket/scripts/run_claude_review.py`
   (after `make check-fast` is green on a clean committed tree) using the
   automatic fallback priority:
   1. **Primary (`codex`):** `codex review -c 'sandbox_mode="read-only"' -c 'model_reasoning_effort="medium"'` (host flagship Codex model from `~/.codex/config.toml`).
   2. **Fallback 1 (`claude`):** `claude --model opus --effort medium --strict-mcp-config -p` (when `codex` is missing, unauthenticated, interrupted, rate/usage-limited, or fails; `--strict-mcp-config` without `--mcp-config` skips external MCP servers while keeping built-in file, grep, and git tools).
   3. **Fallback 2 (`agy`):** `agy --model claude-opus-5-5-medium --mode plan -p` (retrying once with `gemini-4-neon-medium` on upstream rate limit when both `codex` and `claude` are unavailable or rate-limited).
   The watchdog monitors for `stop_hook_loop` (a failing local `make check-fast`
   blocking read-only exit — aborts immediately without falling back),
   `stop_hook_hang`, `rate_limited`, `auth_error`, `interrupted`, `empty_output`,
   and wall-clock `timeout`, terminating the process group cleanly on abort and
   recording every attempt and the winning backend in the health report. No
   review runs after a push. If CI fails after a push, find the root cause, fix
   it locally, review the fix via `run_claude_review.py`, and only then push
   it. Fix verified findings before pushing and re-review the fix via
   `run_claude_review.py`. Findings on a trail from other reviewers use
   `entire trail finding`, not comments. A rate limit, auth failure,
   Stop-hook loop, timeout, or inaccessible reviewer is not a review pass; do
   not change spending or external providers to bypass it. For
   `stop_hook_loop` / `dirty_worktree`, fix local `make check-fast` and commit
   first before re-running; only when **all three** backends (`codex`,
   `claude`, and `agy`) fail or are rate-limited, record the blocker and do not
   push.
5. Merge only when authorized, through installed-help-confirmed host operations
   and its required gates. No force, merge commit or squash workaround.

### Pre-push simplification review

Once before each push, ahead of the independent review of step 4 (and only
after `make check-fast` passes on a clean committed tree so the project `Stop`
hook cannot loop a read-only session), run this fresh session via
`run_claude_review.py` against the target repository root to review the branch
diff with the
[`simplify-hashimoto`](https://github.com/bajor/agents/blob/main/skills/simplify-hashimoto/SKILL.md)
skill (install it into your harness from that link if it is missing):

```text
python3 ../unpolar-architecture/.agents/skills/implement-next-r1-ticket/\
scripts/run_claude_review.py --cwd . --prompt "Use the simplify-hashimoto
skill on git diff origin/main...HEAD: list each candidate with file, line
and lines saved, and edit no files."
```

(The runner executes the automatic fallback chain `codex review` ->
`claude --model opus --effort medium --strict-mcp-config -p` ->
`agy --model claude-opus-5-5-medium --mode plan -p` with active watchdog checks
for `stop_hook_loop`, `stop_hook_hang`, `rate_limited`, `auth_error`,
`interrupted`, `timeout`, and `empty_output`.)

Apply each candidate that keeps behavior and readability, rerun the affected
checks and verification skills, commit, and then run the independent review on
that final commit.

### Independent fresh-session review checklist

Run independent code review before every push, in a fresh read-only session via
`run_claude_review.py` with no implementation context (no `--resume`/`--continue`;
default fallback order `codex review` -> `claude --model opus --effort medium --strict-mcp-config -p` -> `agy --model claude-opus-5-5-medium --mode plan -p`;
always run after `make check-fast` is green on a clean commit), using this
standard audit prompt checklist against the local branch and the exact final
local commit SHA:

1. **Card parity:** Verify the diff 1:1 against `<ID>.md` (`Deliver`,
   `Stop conditions`, and `Acceptance`); reject unrequested refactors or missing
   deliverables.
2. **Behavioral spec parity:** Verify every `B*`/`A*` scenario in
   `<ID>-bdd-*.md` (or inline in `<ID>.md` for newer cards without a separate
   `-bdd` file) is covered by native tests (`@Test`, `Vitest`, `XCUITest`)
   and every `Seeded deviations` case is verified to fail as specified.
3. **Hard Release Guardrails and `AGENTS.md`:** Confirm zero future-release
   scope leaks (in R1: no R2–R3 features, `local-collection`, `paid-training`,
   or billing/StoreKit, while preserving exact `"optional_host_permissions":
   ["https://*/*"]` per `ADR-0098`; in R2: zero product or engine code changes;
   in R3: follow `R3-DEC-01`/`R3-DEC-02` branch guardrails) and zero scope no
   release has (Premium/paid features, subscriptions, user data collection,
   CloudKit/iCloud sync, model training/fine-tuning, or non-Apple product builds),
   zero local `features/content-filtering/sites/` plugin code in
   `github.com/bajor/unpolar`, zero `LINT-01` inline suppressions, no unapproved
   protected-path changes, and
   no raw user text or machine-local paths in logs, fixtures, or commits.
4. **Exact-HEAD verification skills:** Confirm all applicable verification
   skills and local gates ran on the final local commit SHA and match recorded
   evidence.
5. **Findings channel:** Report every defect to the implementer in the review
   result and fix it before pushing; require zero unresolved findings before
   the push. Findings that other reviewers post on a trail use
   `entire trail finding` (not plain comments) and must be resolved before merge.

## Handoff evidence

Attach to the task's PR or trail change:

- Task ID, scope, owner/module, applicable REQ portions and gate IDs.
- Prerequisite revisions, current full source SHA, change URL and exact-head CI URL.
  For architecture-only work without CI, state that fact instead of inventing a URL.
- Executed commands, tool versions, destinations, results and unavailable checks.
- Focused failure reproduction or seeded violation and privacy-safe evidence links.
- Measurement/payload digests when applicable, review findings and their status.
- PERF-09 scope outcome, baseline/candidate comparisons and indirect-risk evidence
  under section 29.8.1; a pre-app/docs-only exclusion includes its actual reason.
- Changelog entry IDs with their linked native behavioral tests (tasks P07,
  P08) and GitHub Actions/trail evidence URLs.
- Remaining blockers, required owner actions and the next permitted task.

Keep machine paths, signing identities, credentials and device identifiers outside
shared task records. Completion means the task's acceptance is demonstrated and
its required review/merge is recorded, not merely that a branch was pushed.

## Stop rather than guess

Stop the affected work for contradictory requirements, missing approval, unavailable
required hardware/tooling, unsupported Safari behavior, storage-safety uncertainty
or an unmeasured applicable budget. State the evidence, concrete risk and smallest
effective control: a source decision, qualified existing tool, focused integration
or maintained check. Do not silently add a new system, drop a requirement, wipe
data, change permissions or expand scope. A block is a valid handoff outcome.

When a ticket hits an unresolvable wall or serious failure that prevents clean
completion, abort it immediately without finishing or merging partial work and
record a hard `STOP` (`status: STOP` on the card, `**[STOP]**` in
`docs/r1-delivery/README.md` for R1, `docs/r2-delivery/README.md` for R2, or
`docs/optimization-delivery/README.md` for OPT, and `state: stopped` in the
active release's `HANDOFF.md`). Any subsequent session seeing `STOP` must exit
immediately without selecting or modifying any ticket until the owner clears it.
