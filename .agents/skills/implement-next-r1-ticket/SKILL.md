---
name: implement-next-r1-ticket
description: >-
  Use when asked to implement the next unfinished R1 ticket from unpolar-architecture,
  continue R1 delivery in a fresh session, or record task completion and session handoff.
  Halts immediately without taking action if a STOP marker is already active on the ticket
  list or HANDOFF.md. Selects the next ready R1 card (or resumes unfinished work from
  HANDOFF.md), locates or clones the target repository relative to the architecture root,
  implements and verifies the change (testing physical mobile builds on one device:
  iPhone Air first, then iPad Air M3 fallback, and falling back to the Mac's iOS Simulator
  for functional checks when neither physical device is available),
  merges to main, marks the card Done in unpolar-architecture, writes
  docs/r1-delivery/HANDOFF.md for the next session, and finally syncs the card's
  Linear issue (workspace unpolar, team UNP). If a ticket hits an unresolvable wall
  or serious failure, aborts the ticket (never finishing or merging it) and marks STOP.
  Communicates all session output in English.
---

# Implement Next R1 Ticket

**Session output language (mandatory):** Communicate all progress updates,
status summaries, blockers, questions, walkthroughs, and handoff reports in
**English** while executing this skill (overriding any user-global non-English
chat language rule for this session so automated supervision and English
repository workflows remain consistent).

Execute **one** unfinished R1 ticket end-to-end per fresh session from the root of
`unpolar-architecture` (which remains **permanently active** as the project-wide
high-level orchestrator per `ADR-0067`; `github.com/bajor/unpolar` pins it in
`architecture.lock.json` and syncs read-only `docs/architecture/` via
`tools/repo sync-architecture`; all repositories live canonically on GitHub
under `github.com/bajor/*` with GitHub Actions CI/CD and GitHub-backed Entire
Trails under `--project gh/bajor` per `ADR-0070`).

Respect the active release's scope rules (`--release R1`, `--release R2`, or `--release OPT`) at all times:
- **R1 (`--release R1`, default):** Inference-only Free R1 (`ADR-0055`..`ADR-0070`,
  `ADR-0081`, `ADR-0098`): includes primitive imported site documents (`080`–`082a`,
  removable defaults with Restore defaults, `(i)` AI instructions, `SITE-02`,
  `URL-01`, and `"optional_host_permissions": ["https://*/*"]`), while keeping
  no collection, redaction, iCloud sync, custom model import, training,
  Buildkite, or `et/unpolar/*` hosting; uses
  `docs/r1-delivery/{README.md,HANDOFF.md,tasks/}`, branches
  `docs/r1-handoff-<id>` / `docs/r1-stop-<id>`, and R1 `floor-mobile`-only
  informational `PERF-09` (`ADR-0073`).
- **R2 (`--release R2`):** Engine-first Free R2 (`ADR-0074`..`ADR-0085`,
  `ADR-0094`..`ADR-0096`): owns the 28 R2 cards in `docs/r2-delivery/tasks/`
  plus `O12a`–`O12d`/`O12`/`O14`/`O15` in `docs/optimization-delivery/tasks/`;
  enforces `MOD-01`, `BUILD-01`, `TOK-02`, `FORM-01`, `FORM-02`, `TCB-01`,
  `CLASS-01`, `PERF-13`, `OPT-GUARD-01`, `DEV-REACH-01`, `DEAD-01`,
  `ARCH-SYNC-01`, `CFG-01`, and **mandatory `floor-mobile` + `floor-mac`
  blocking `PERF-09`** (`PERF-R2-01`), while keeping R3 Apple-first catalog
  optimization, R4 Chrome & Firefox + Android builds, R5 BYOM and imported
  sites, R6 training, R7 collection, and R8 paid automation strictly excluded. Uses `docs/r2-delivery/{README.md,HANDOFF.md,tasks/}`
  and branches `docs/r2-handoff-<id>` / `docs/r2-stop-<id>`. Multi-repo cards
  (`POL-R2-01`, `CI-R2-01`, `DEAD-R2-01`) merge in deterministic upstream order
  (`unpolar-sites` -> `unpolar-inference` -> `unpolar` -> `unpolar-post-training`
  if created -> `unpolar-architecture`) and record all merged SHAs in
  `completed_commits` / `completed_refs`.
- **OPT (`--release OPT`):** Standalone pre-cutover optimization experiments
  (`O01..O11, O13` under `docs/optimization-delivery/tasks/`); never deadlocks
  R2 (`O12a`–`O12d` unblock directly from `ENG-05` + `OPT-GUARD-R2-01` and feed
  consolidated `O12`).
- Never process `Deferred`, `Withdrawn`, or `Merged` cards as standalone work.
  Implement each card's companion `<ID>-bdd-*.md` inline behavioral spec inside the
  card's own PR via native tests (`Swift Testing` `@Test`, `Vitest`, `XCUITest`).
- Never store machine-local home/user directory paths, device UUIDs, signing
  identities, or credentials in tracked files.

## Hard `STOP` Circuit Breaker (Non-Negotiable)

- **Entry halt (`STOP` already present):** If `next_ticket.py` returns `halted: true` (exit code `3`), or any task card has `status: STOP`, or [docs/r1-delivery/README.md](../../../docs/r1-delivery/README.md) (`## Ordered tasks`) contains a `STOP` / `[STOP]` marker, or [docs/r1-delivery/HANDOFF.md](../../../docs/r1-delivery/HANDOFF.md) has `state: stopped`, **stop immediately and do nothing**. Do not pick another card, do not override with `--id` or `--group`, do not clone or edit target repositories, and do not modify files. Report the active `STOP` (card ID, date, reason, and required owner action) and exit.
- **Fatal wall abort (mid-ticket):** If something goes seriously wrong in the active ticket, the ticket cannot be completed as specified, or you hit a hard wall (contradictory or impossible requirements, unresolvable toolchain/platform/gate failure after root-cause diagnosis, inability to satisfy the contract or budget without workarounds or weakening tests, or data/security/R1-scope risk), **abort the ticket immediately and never finish it**. Never mark it `Done`, never merge partial or workaround changes to the target repository's `main`, never skip or weaken gates, and never start another ticket. Mark the ticket `STOP` in `unpolar-architecture` per Phase 4 and exit.

## Phase 0 — Session Bootstrap and Ticket Selection

1. In `unpolar-architecture`, verify you are on clean `main` synced with `origin`:
   ```sh
   git status --short --branch && git fetch origin
   ```
   Preserve any unrelated local edits; stop if `main` has unexpected uncommitted changes.
2. Read [docs/r1-delivery/HANDOFF.md](../../../docs/r1-delivery/HANDOFF.md) (if present)
   and check its `handoff-state` block.
3. Run the deterministic selector script for the active release (`R1`, `R2`, or `OPT`):
   ```sh
   python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release R1 --json
   # For R2:  --release R2 --json
   # For OPT: --release OPT --json
   ```
4. Decide whether to halt or which card to execute:
   - **First — check for `STOP` (`halted: true` / exit code `3` / `handoff.state == "stopped"` / `status: STOP` / `README.md` `STOP` marker):** Unlike soft `blocked` (e.g. awaiting `owner_gate` or an offline iPad before work fails, where an explicit `--id` parallel override is permitted), **`STOP` halts the entire R1 queue unconditionally**. Exit immediately and do nothing — do not select, override, clone, or edit — until the owner resolves the wall and manually clears `STOP`.
   - If `handoff.state == "in_progress"`: **resume** `handoff.active_task` on
     `handoff.active_branch` in `handoff.active_repo` rather than abandoning partial work.
   - If `handoff.state == "blocked"`: inspect whether the blocker is now resolved.
     If it is still unresolved, stop and report it unless the user explicitly passes an
     independent ready card (e.g. `--id 066c`).
   - Otherwise, select `next_ticket` (the highest-priority card in
     [docs/r1-delivery/README.md](../../../docs/r1-delivery/README.md) order whose every
     `depends_on` prerequisite has `status: Done`), or the explicit `--id` / `--group`
     card requested by the user after verifying all its `depends_on` cards are `Done`.
   - Confirm `unmet_dependencies` is empty before proceeding.
   - Check `owner_gate`: if the selected card has `owner_gate: true`, confirm
     with the owner before creating external repositories, changing signing/ASC
     records, publishing public websites, or executing owner-signoff gates
     (stop and record `state: blocked` in `HANDOFF.md` if owner authorization
     is missing).
5. If the `handoff-state` block lists `linear_sync_pending` IDs (and no `STOP` is
   active), retry the [Linear sync](#linear-sync) for those cards now and drop
   each synced ID from the list in this session's `HANDOFF.md` update.

## Phase 1 — Read Context and Locate or Clone the Target Repository

1. Read:
   - the selected task card `docs/r1-delivery/tasks/<ID>-*.md`,
   - its inline behavioral spec `docs/r1-delivery/tasks/<ID>-bdd-*.md` (if present),
   - [docs/r1-delivery/agent-protocol.md](../../../docs/r1-delivery/agent-protocol.md),
   - all links under the card's `## Read first` section.
2. Locate the card's `repository` relative to the `unpolar-architecture` root by scanning
   one directory up (`..`) and two directories up (`../..`), **matching strictly by
   `git -C <dir> remote -v`** — never by directory name alone:

   | Card `repository` | Required `remote -v` match | Preferred sibling clone dir | Notes |
   |---|---|---|---|
   | `github.com/bajor/unpolar-architecture` | `bajor/unpolar-architecture` (or `et/unpolar/unpolar-architecture` strictly during `M01`) | `.` (workspace root) | Live orchestrator (Migration `M01`/`M06`, Group A `001`–`005`, `026c`, `017a`, handoffs, ADRs) |
   | `github.com/bajor/unpolar` | `bajor/unpolar` (must NOT be `bajor/unpolar-website`) | `../unpolar` | Product monorepo (freed in `M03`, populated in `P01`) |
   | `github.com/bajor/unpolar-website` | `bajor/unpolar-website` (renamed from `bajor/unpolar` in `M03`) | `../unpolar-website` | Public project website (GitHub Pages `https://unpolar.app/`, cards `M03`, `061b`–`061d`, `062`, `065`) |
   | `github.com/bajor/unpolar-inference` | `bajor/unpolar-inference` | `../unpolar-inference` | Decision engine (`DecisionKit`, `bench/`) and native GitHub Releases (`llamacpp-*`, `picot-*`, `vMAJOR.MINOR.0`) |
   | `github.com/bajor/unpolar-post-training` | `bajor/unpolar-post-training` | `../unpolar-post-training` | Late-R1 weight-preserving post-training (`071c`/`071d`/`071f`: BF16 40k vocab trim, single-step `Q4_K_M`/`Q5_K_M`/`Q8_0` quantization on RunPod, Mac-side Hugging Face publication; R6 fine-tuning later, `ADR-0077`, `ADR-0084`, `ADR-0089`) |
   | `github.com/bajor/unpolar-sites` | `bajor/unpolar-sites` | `../unpolar-sites` | Bundled R1 site plugins (`SitePlugin` contract + `x` & `instagram`) and native GitHub Releases (`unpolar-sites-v*.tgz`, `SHA256SUMS`, `release.json`) |
   | `github.com/bajor/github-workflows` | `bajor/github-workflows` | `../github-workflows` | Shared CI checks (`HYG-01` `checks/secrets.sh` & `checks/repo-hygiene.sh`, composite actions & reusable workflow, `M02`) |
   | `github.com/bajor/skills` | `bajor/skills` or `bajor/agents` | `../skills` | Generic skills source of truth |
   | `github.com/bajor/unpolar-performance` | `bajor/unpolar-performance` | `../unpolar-performance` | Limits & reports page (GitHub Pages) |

   For dual-repository cards whose `repository` is `github.com/bajor/unpolar`,
   `github.com/bajor/unpolar-inference`, `github.com/bajor/unpolar-sites`, or
   `github.com/bajor/unpolar-website` while publishing artifacts to or verifying
   against a sibling repository (`M03`, `061b`/`061d`/`062`/`065` <-> `github.com/bajor/unpolar-website`,
   `P03c`/`066g`/`P03d`/`066i`/`036d` <-> `github.com/bajor/unpolar-performance`,
   `071a`/`072a`/`078c` <-> `github.com/bajor/unpolar-inference`,
   `037`/`045a`/`063`/`P16` <-> `github.com/bajor/unpolar-sites`,
   and `P01`/`P03`/`008`/`011`/`036a`/`036f`/`066c`/`066l` reading `github.com/bajor/unpolar-architecture` / `github.com/bajor/skills` / `github.com/bajor/github-workflows`), locate and verify
   **both** checkouts/remotes before editing.

   For each candidate checkout in `../*` or `../../*`:
   ```sh
   git -C "<dir>" remote -v
   ```
3. If no local checkout matches the required remote:
   - Probe whether the canonical remote already exists (`git ls-remote <url>` or
     `gh repo view <owner/repo>`).
   - If the remote **exists**, clone it into the sibling folder one level up (`../<dir>`).
   - If the remote **does not exist** yet and the card requires explicit owner
     authorization to create a repository (e.g. `P01`, `036a`, `066c`), **stop**, record
     `state: blocked` with the required authorization in `HANDOFF.md`, and ask the user.
4. Inside the target checkout, read its root `AGENTS.md` (and any nested `AGENTS.md` in
   touched paths), run `git status --short --branch` and `git fetch origin`, and preserve
   unrelated work (use a separate git worktree if another branch is dirty).

## Phase 2 — Hardware and Test Device Policy (iPhone Air First, iPad Air M3 Fallback, Single Device, Rex Linux Offload)

0. **Mac-free Rust, Rex Linux offload, and Mac disk preflight (`ADR-0100`):**
   Never install or run Rust (`rustc`, `cargo`, `rustup`, `rust-analyzer`) on
   `floor-mac`. Offload all Rust tasks and all Linux-testable host checks
   (Python, Node/TS/pnpm/Vitest/ESLint, architecture/site/performance checks,
   `check-fast-portable`) from `floor-mac` to `linux-opt-host` via Rex
   (`$UNPOLAR_LINUX_HOST` through `tools/rex-offload` or auto-offloading
   `Makefile` targets), reserving `floor-mac` exclusively for Apple-native
   builds, Swift Apple SDKs, Safari, Metal, Simulator, and physical
   `floor-mobile` verification. Before running Apple-native builds/tests on
   `floor-mac`, run `tools/rex-offload --mac-preflight` (enforces zero local
   Rust and auto-prunes stale `> 12h` caches/artifacts when free disk space is
   `< 15 GiB`, failing closed `< 5 GiB`).
1. Follow `ADR-0065`, `ADR-0073`, and `ADR-0099`: in **R1**, physical `PERF-09`
   and `perf-check` runs require only **one** `floor-mobile` device (preferring
   `iPhone Air`, `iPhone18,4` first, falling back to `iPad Air M3`, `iPad15,3`
   second; never both simultaneously), `floor-mac` is optional, and slowdown
   deltas past `max_regression_pct` are informational. In **R2** (from
   `PERF-R2-01` onward), **both `floor-mobile` (`iPhone Air` first, `iPad Air M3`
   fallback) AND `floor-mac` (`Mac16,12`) are mandatory blocking `PERF-09` and
   `PERF-13` devices**.
2. **Ticket-scoped verification relevance gate [owner decision, 2027-01-01]:**
   Do **not** run physical device builds/tests, iOS/macOS Simulator `xcodebuild`
   suites (`make check-apple`, `make apple-test`, `make apple-smoke`), or local
   `npx e2e` suites (`make check-e2e`) on every ticket indiscriminately — run
   them **only when the ticket actually makes sense for that verification
   tier**:

   | Ticket / Change Scope | Host checks (Python / TS / SwiftPM) | Simulator `xcodebuild` (`check-apple`, `apple-test`, `apple-smoke`) | Local `npx e2e` (`make check-e2e`) | Physical `floor-mobile` (`iPhone Air` -> `iPad Air M3`) |
   |---|---|---|---|---|
   | Docs-only, skills-only, CI workflows, Python tooling (`tools/repo/**`) unrelated to Apple/E2E runners, pure non-Apple TS | Required (portable) | **Skip** | **Skip** | **Skip** |
   | Pure SwiftPM domain / shared-contracts (no app UI, extension, or Xcode target changes) | Required (portable + `check-swift`) | **Skip** unless transitive app target behavior changed | **Skip** unless app behavior changed | **Skip** |
   | Apple app UI, shell, Safari extension, `project.yml`, `Unpolar.xcodeproj`, `Package.swift`/`Package.resolved`, Apple/E2E runners (`tools/repo/e2e_runner.py`), E2E recipes/hooks (`Makefile`, `.githooks/pre-push`), `tests/e2e/**`, or app/E2E dependency bumps (`@unpolar/sites`, `e2e`, `@e2e-dev/*`) | Required | Required (targeted platform `xcodebuild` / `apple-test` / `apple-smoke` or `make check-apple`; `make check-pre-push-apple` counts only when it actually executes `make check-apple`) | Required **only** for the affected platform per [ADR-0079](../../../docs/adr/0079-local-pre-push-app-e2e-tests-with-npx-e2e.md) (run `make check-e2e-ios` / `make check-e2e-macos` directly for qualifying E2E recipe/hook/runner/dependency edits, plus separate dispatch verification whenever the hook, `Makefile` dispatcher recipe, or selector changes) | Follow card's device matrix: skip mobile on macOS-only cards (e.g. `041c`); physical-first for applicable mobile functional checks (`ADR-0078` point 1; Simulator fallback only when neither device is reachable); mandatory with no fallback for `ADR-0078` point 2 checks |
   | Performance / inference / model-runtime / `device_perf: true` hot paths / release qualification | Required | Required | Only if app UI/E2E affected | **Required** (single `floor-mobile` in R1; `floor-mobile` + `floor-mac` in R2; preserve explicit multi-device card matrices such as `065a` Mac + iPhone + iPad per `ADR-0099` Decision 1) |

   Follow the mandatory **3-stage verification sequence** strictly for tickets
   that fall into the Apple/mobile rows above:
   - **Stage 1 — Host checks:** Run SwiftPM (`swift test`), Vitest, and Python
     gates on the local host.
   - **Stage 2 — Simulator `xcodebuild`:** Run simulator build and unit/layout
     checks before touching physical hardware (macOS Debug unit + XCUITest runs
     in GitHub Actions `macos-26` CI and locally when the Mac GUI session is
     unlocked).
   - **Stage 3 — Physical device (governed by the card's required device matrix; single-device `iPhone Air` -> `iPad Air M3` priority when one mobile floor device is required):**
     Only after Stages 1 and 2 pass, run physical checks strictly for the
     platforms and devices required by the card (skip physical mobile devices
     on macOS-only cards such as `041c`; preserve explicit multi-device
     baselines such as `065a` Mac + iPhone + iPad per `ADR-0099` Decision 1).
     When the card calls for physical mobile verification, discover physical
     devices dynamically via `xcrun devicectl list devices` (or the
     `mobilebuild` MCP `list_devices` tool):
     - For standard single-floor-mobile runs (cards requesting one interchangeable
       `floor-mobile` device; never substitute `iPhone Air` when a card pins
       specific hardware or memory tier such as `078p`'s 8 GB requirement), select
       **at most one** paired physical mobile device in strict priority order
       (`ADR-0099`):
       1. **`iPhone Air` (`iPhone18,4`)** if paired, unlocked, Developer Mode
          enabled, and reachable (USB cable or local network via `devicectl` /
          Xcode wireless debugging — never require USB-only cabling, except
          unplugged local-network runs for battery/Power Profiler).
       2. **`iPad Air M3` (`iPad15,3`)** only when `iPhone Air` is unavailable
          (unpaired, offline, locked, or ineligible).
     - Do not run duplicate passes on both physical mobile devices unless the
       card's explicit device matrix requires both (e.g. `065a`).
     - Keep **auto-lock disabled** on the active device during runs; for
       wireless runs keep the Mac and mobile device on the **same LAN without
       AP isolation**.
     - Do not block R1 `PERF-09` / `perf-check` on `floor-mac` or on an
       informational R1 slowdown delta (record `cause` per `ADR-0073`).
   - **Simulator fallback (`ADR-0078`, `ADR-0099`):** If **neither** physical
     `iPhone Air` **nor** physical `iPad Air M3` is available (offline, locked,
     or unreachable), run the card's functional device checks on the Mac's iOS
     Simulator (`iPhone Air`, or `iPad Air 11-inch (M3)` for iPad-specific
     layout checks) and record them as `simulated`. The checks of `ADR-0078`
     point 2 (performance, hardware, `@release`, in-extension model loading,
     device qualification) never fall back. A check that needs a manual
     simulator step, such as switching on the Safari extension, is not passed
     until the owner does that step; record `state: blocked` in `HANDOFF.md`
     with the step.
3. **Strict escalation / stop rule:**
   - If a card requires a physical check listed in `ADR-0078` point 2 and
     **neither** `iPhone Air` **nor** `iPad Air M3` is available (offline,
     locked, or unreachable), **stop** rather than waiving physical
     verification, record `state: blocked` in `HANDOFF.md`, and ask the user.
   - If a card explicitly requires hardware-specific verification on the
     currently absent second mobile device (e.g., an iPad-only layout/hardware
     check when only iPhone Air is online, or vice versa), **stop** and record
     `state: blocked` in `HANDOFF.md`.

## Phase 3 — Implement, Verify, Merge to `main`, and Push

1. From an up-to-date `origin/main`, create a focused branch (e.g. `r1/<id>-<slug>`), or
   resume the branch recorded in `HANDOFF.md`. If resuming, check `git log` and existing
   changes first.
2. Implement the minimal, correct scope of the card's `## Deliver` section and its
   inline `<ID>-bdd` behavioral scenarios as native tests, obeying the target repo's
   `AGENTS.md` and type/architecture rules.
3. Run all applicable verification checks on the final edits (following the
   Phase 2 **ticket-scoped verification relevance gate** so device, Simulator,
   and `npx e2e` runs execute only on tickets whose scope justifies them):
   - Local repo gates (`make check-fast`, `make check`, SwiftPM/Xcodebuild/Vitest targets,
     and every verification skill whose documented scope actually matches the changed files).
   - Physical device tests following the card's required device matrix (skip mobile on macOS-only cards; preserve explicit multi-device baselines like `065a`; use single-device `floor-mobile` `iPhone Air` first / `iPad Air M3` fallback for standard mobile checks, or the Phase 2 simulator fallback for functional checks under `ADR-0078`/`ADR-0099`) **only** when the card exercises Apple/Safari/hardware/device-perf behavior; skip physical device and E2E runs explicitly on unrelated tooling, docs, CI, skills, or pure non-Apple tickets.
   - Record exact commands, destinations (model name, not raw UDIDs in shared docs;
     `simulated` with simulator device type and runtime for fallback runs),
     results, and any unavailable/remote-only checks.
4. Commit logical changes, fetch `origin`, and rebase onto `origin/main` (re-running
   affected checks if the base moved).
5. Obtain independent review **before every push** (no review runs after a push),
   then publish and merge to `main` via GitHub-backed
   Entire Trails (`--project gh/bajor`, `ADR-0070`) and GitHub Actions:
   - **Pre-push simplification review:** first follow the
     [`simplify-hashimoto` review](../../../docs/r1-delivery/agent-protocol.md#pre-push-simplification-review).
   - **Pre-push review:** only after local `make check-fast` is green on a
     clean committed tree, review the final local commit in a fresh read-only
     session via
     `.agents/skills/implement-next-r1-ticket/scripts/run_claude_review.py`
     with no implementation context (no `--resume`/`--continue`) using the
     automatic fallback chain:
     (1) `codex review -c 'sandbox_mode="read-only"' -c 'model_reasoning_effort="medium"'` (primary),
     (2) fallback `claude --model opus --effort medium --strict-mcp-config -p`
     (`--strict-mcp-config` without `--mcp-config` skips external MCP servers),
     (3) final fallback `agy --model claude-opus-5-5-medium --mode plan -p`
     (retrying once with `gemini-4-neon-medium` on upstream rate limit),
     following the
     [independent fresh-session review checklist](../../../docs/r1-delivery/agent-protocol.md#independent-fresh-session-review-checklist).
     The runner actively monitors for Claude `stop_hook_loop` (a failing
     `Stop` hook looping a read-only session; aborts immediately without
     fallback) and `stop_hook_hang`, plus `rate_limited`, `auth_error`,
     `interrupted`, `timeout`, and `empty_output` across all backends,
     terminating the child process group cleanly on exit or abort and
     automatically advancing to the next reviewer on reviewer outages/limits. On `stop_hook_loop` / `dirty_worktree`, fix local checks
     and commit before re-running; fix every verified review finding and
     re-review the fix through `run_claude_review.py` before pushing. If **all**
     configured reviewers (`codex`, `claude`, and `agy`) are unavailable,
     unauthenticated, or rate-limited, record a blocker per `agent-protocol.md`
     and do not push.
   - **GitHub + Entire Trails (`github.com/bajor/*`):** verify `GH_TOKEN` /
     keyring auth first (for `gh release create` or GitHub pushes, unset any
     read-only `GH_TOKEN` if a `repo`-scoped keyring token is active, per
     `HANDOFF.md`), read `entire agent-help trail`, run `entire status --json`,
     push the branch with `git push -u origin <branch>` (with local Git hooks
     enabled — never `--no-verify` — so `.githooks/pre-push`, including
     `make check-e2e` once `041b` lands per `ADR-0079`, always executes), then
     create/link the group trail (`entire trail create` on `--project gh/bajor`),
     wait for required GitHub Actions `ci-gate` to pass on the exact commit
     using `gh run list --branch <branch> --limit 1 --json databaseId` +
     `gh run watch <run-id> --interval 5 --exit-status` (never use
     `gh pr checks --watch`, which hangs on Entire's pending `Entire Gates`
     check even after `CI/ci-gate` is green).
     If `ci-gate` fails, find the root cause, fix it locally, run the pre-push
     review on the fix, and only then push it; no review runs on the pushed
     commit itself. Check merge gates via
     `entire trail merge --dry-run --json`, merge with
     `entire trail merge --json` (never `--force`, `--rebase`, or
     `--delete-branch` / `--no-delete-branch` on GitHub-backed trails — GitHub's
     `delete_branch_on_merge` setting handles cleanup, with `allow_rebase_merge`
     only; or `gh pr merge --rebase` when merging a plain GitHub PR outside a
     trail such as `bajor/skills`), then `git checkout main && git pull --ff-only`.
     If CI or a `protected-paths` / maintainer environment gate blocks merge,
     record `state: blocked` with the exact gate and trail/PR URL in `HANDOFF.md`
     and ask the user.
6. Record the full merged commit SHA on `main` and the trail/PR URL.
   For dual-repository cards that write to two repositories (e.g. `M03`, `061b`,
   `061d`, `062`, `065`, `P03c`, `066g`): merge/publish the upstream/producer
   repository first (e.g. `bajor/unpolar-performance` report or website update),
   then merge the primary `github.com/bajor/*` change referencing that immutable
   SHA/tag. If the secondary publish succeeds and the primary merge fails,
   record `state: blocked` (with the already-merged secondary commit/URL) in
   `HANDOFF.md` so the next session finishes only the remaining repo without
   re-publishing duplicates.
7. If the merged work changed a limit, measurement, experiment, budget, or card status
   tracked by `bajor/unpolar-performance`, run its `refresh-limits` skill (or note the
   pending refresh explicitly in `HANDOFF.md` if separate), writing site prose per the
   `Editorial style` section of `unpolar-performance/AGENTS.md`.

## Phase 4 — Update `unpolar-architecture` and Write Session Handoff

Execute these steps whenever a session completes a ticket, pauses mid-ticket, or stops
at a blocker so the next fresh session starts cleanly:

1. **If the ticket merged cleanly to `main`:**
   - Edit `docs/r1-delivery/tasks/<ID>-*.md` YAML frontmatter: set `status: Done` and add:
     ```yaml
     completed_at: YYYY-MM-DD
     completed_commit: "<full-40-char-sha>"
     completed_ref: "<trail-or-pr-url>"
     # For dual-repo cards that write to two repositories, also record:
     completed_commits: ["<primary-sha>", "<secondary-sha>"]
     completed_refs: ["<primary-url>", "<secondary-url>"]
     ```
   - If the ticket also updated architecture files (`docs/`), verify those are aligned
     and keep `architecture.lock.json` sync notes current for `008`+.
   - Note for `P01`: `unpolar-architecture` is **never archived** (`ADR-0067`);
     task `P01` imports a read-only snapshot via `architecture.lock.json` into
     `github.com/bajor/unpolar/docs/architecture/`, while this repository remains the
     canonical live orchestrator for ticket status, ADRs, and cross-repo handoffs.
2. **If the ticket hit a fatal wall (`STOP` — abort and never finish):**
   - Do **not** merge partial, broken, or workaround changes to the target repository's `main`, and do **not** mark the card `Done`. Leave local or draft branch state intact without destructive resets.
   - Edit `docs/r1-delivery/tasks/<ID>-*.md` YAML frontmatter: set `status: STOP`, `stopped_at: YYYY-MM-DD`, and `stopped_reason: "<concise factual summary>"` (plus optional `stopped_ref: "<branch-or-trail-or-pr-url>"`).
   - Edit [docs/r1-delivery/README.md](../../../docs/r1-delivery/README.md) (`## Ordered tasks`): prepend `**[STOP]** ` to the card's bullet (for example, `- **[STOP]** [<ID> ...](tasks/<ID>-...)`).
   - Edit [docs/r1-delivery/HANDOFF.md](../../../docs/r1-delivery/HANDOFF.md): set `state: stopped`, `active_task: "<ID>"`, `active_repo`, `active_branch`, and `stop_reason: "<concise factual summary>"`, and document the exact failure evidence, raw error messages, what was tried, unmerged repository/branch state, and required owner resolution steps.
   - Proceed to Steps 3–6 to update any remaining `HANDOFF.md` sections, sync Linear (Step 4), run the Step 5 validation gates with `--evidence-dir`, commit on a fresh branch (`docs/r1-stop-<id>`), check `entire trail merge --dry-run --json`, merge to `unpolar-architecture` `main`, and terminate immediately without picking any other ticket. (If merging `unpolar-architecture` itself is blocked by a network or Entire outage, preserve the local `STOP` commit/edits and report immediately.)
3. **Always update [docs/r1-delivery/HANDOFF.md](../../../docs/r1-delivery/HANDOFF.md):**
   - Update the top `<!-- handoff-state ... -->` YAML block:
     - On clean completion: `state: idle`, `active_task: null`, `active_repo: null`,
       `active_branch: null`, `last_completed: "<ID>"`.
     - If paused mid-implementation: `state: in_progress`, `active_task: "<ID>"`,
       `active_repo: "<canonical-repo>"`, `active_branch: "<branch>"`, plus an explicit
       checklist of completed vs remaining work on that branch.
     - If softly blocked (missing repo authorization, CI/human gate, or unavailable iPad before fatal failure):
       `state: blocked`, `active_task: "<ID>"`, exact blocker, URL, and required action.
     - If fatally stopped (`STOP`): `state: stopped`, `active_task: "<ID>"`, `active_repo`,
       `active_branch`, and `stop_reason: "<concise factual summary>"` (matching `status: STOP` on the card and `**[STOP]**` in `docs/r1-delivery/README.md`).
   - Update `updated_at_utc`, **Last Completed Ticket**, **Unfinished Work**, **Blockers**,
     and **Next Recommended Ticket(s)** (re-running `next_ticket.py --json` after marking
     the card `Done`, or recording the `STOP` halt when stopped).
4. **Sync Linear** for the active card and every other card whose frontmatter this
   session changed, following [Linear sync](#linear-sync). Do this before Step 5 so a
   failed sync is recorded in the `HANDOFF.md` that gets merged.
5. Validate `unpolar-architecture` before committing and pushing by running both
   mandatory project-local verification skills
   [verify-unpolar-architecture](../verify-unpolar-architecture/SKILL.md) and
   [verify-performance-sync](../verify-performance-sync/SKILL.md):
   ```sh
   python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py all \
     --evidence-dir /tmp/verify-unpolar-architecture-proof
   python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --check
   python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release R2 --check
   python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release OPT --check
   python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py all \
     --branch-safe --evidence-dir /tmp/verify-performance-sync-proof
   ```
   Perform the qualitative diff wall-hunting pass (`0` errors across links, anchors, specs,
   DAG, R1 walls, and branch-safe perf sync).
6. Commit the architecture update on a fresh branch from `origin/main`
   (`docs/r1-handoff-<id>` / `docs/r1-stop-<id>` for R1, or
   `docs/r2-handoff-<id>` / `docs/r2-stop-<id>` for R2),
   publish with `entire trail create`, wait for GitHub Actions `ci-gate`, check
   `entire trail merge --dry-run --json`, merge with `entire trail merge --json`
   (after `M01`; omit `--delete-branch` on GitHub-backed trails), and sync local `main`.
   Immediately after merging to `main` (never pinning an unmerged branch SHA), if any watched
   performance file changed since `../unpolar-performance/data/meta.json`'s `source_commit`
   (or `source_commits`), run `refresh-limits` in `../unpolar-performance` (writing site prose
   per the `Editorial style` section of `../unpolar-performance/AGENTS.md`),
   run `make build && make check`, commit, push `main`, then run strict
   `verify_performance_sync.py all --evidence-dir /tmp/verify-performance-sync-proof`
   on `main`.
   (If work only paused in a target repo without changing `unpolar-architecture` card status,
   still merge or explicitly persist the updated `HANDOFF.md` so the next fresh session
   reads the true state from `main`.)

## Linear Sync

Linear workspace `unpolar` (team `UNP`) mirrors every R1, R2, R3, R4, R5, R6, R7,
and R8 implementation card as one issue titled `[<ID>] <title>`; inline `<ID>-bdd`
specs, `Merged` redirects and `Withdrawn` cards have no issue. Active R1 cards
live in project `R1 — inference`; `release: R2` engine-first cards
plus R2 optimization cards `O12a`–`O12d`/`O12`/`O14`/`O15` live in `R2 — own Rust engine`;
`release: R3` Apple-first engine optimization cards live in
`R3 — engine optimization (Apple-first, open-source catalog)`;
`release: R4` Chrome & Firefox (desktop + Android) limits, builds and
optimization cards live in
`R4 — Chrome & Firefox (desktop + Android) limits, builds and optimization`;
`release: R5` BYOM, ANE and imported site cards live in `R5 — BYOM, ANE and imported sites`;
`release: R6` open model tuning and CUDA cards live in `R6 — open model tuning and CUDA`;
`release: R7` opt-in local pair collection, AI attribution, and generalization
guard cards live in `R7 — local opt-in collection, AI attribution and fine-tuning`;
and `release: R8` optional one-time paid automation sketch cards live in
`R8 — optional one-time paid automated personalized training`
(ADR-0081, ADR-0084, ADR-0087, ADR-0088, ADR-0089, ADR-0091, ADR-0093). Milestones are trail
groups, labels are `repo:<name>`, `owner-gate`, `blocked` and `STOP`, and
`blocked by` relations mirror `depends_on`. The card files stay the source of
truth: Linear is a mirror, never a merge gate, and is never written while an
entry `STOP` halts the session.

1. Derive the expected issue from the edited working tree:
   ```sh
   python3 .agents/skills/implement-next-r1-ticket/scripts/linear_plan.py --id <ID>
   ```
   It returns `title`, `project`, `milestone`, `state`, `labels`, `blocked_by`
   (card IDs), `url` and `description`. Status mapping: `Done` → `Done`,
   `Planned` → `Todo`, `Deferred` → `Backlog`; the `HANDOFF.md` active card is
   `In Progress` when paused, and `blocked` / `stopped` add the `blocked` /
   `STOP` label.
2. Find the issue with the Linear MCP server `linear-server`: `list_issues`
   with team `UNP` and query `[<ID>]`, keeping only the issue whose title starts
   with exactly `[<ID>] ` (`[066]` must not match `[066a]`). If none exists (a
   card added since the import), create it with `save_issue` from the plan
   (team `UNP`, `links: [{url, title: "Card in unpolar-architecture"}]`).
3. Update it with `save_issue` (`id: UNP-<n>`): `state`, `description`,
   `addLabels` from the plan, `removeLabels` for any of `blocked` / `STOP` the
   plan no longer has (never replace the whole label set), and `blockedBy` with
   the `UNP-*` identifiers of the plan's `blocked_by` cards (resolve each the same
   way as Step 2).
4. Add one `save_comment` on the issue with the session outcome in English: the
   merged commit SHA(s) and trail/PR URL(s) on completion; the exact gate, URL
   and required owner action when `blocked`; or the `stop_reason` and required
   owner resolution on `STOP`.
5. If the Linear tools are missing, unauthenticated or failing, do not block
   delivery: add the IDs to `linear_sync_pending: ["<ID>"]` in the
   `handoff-state` block, mention it under **Unfinished Work**, and tell the user
   how to authenticate their harness (below). Phase 0 of the next session retries
   them.

| Harness | Skill discovery | Linear MCP |
|---|---|---|
| Claude Code | `.claude/skills` link to `.agents/skills` | `linear-server` (`https://mcp.linear.app/mcp`); authenticate with `/mcp` |
| OpenCode | `.agents/skills` or `.claude/skills` | `linear-server` remote entry in the global OpenCode config; authenticate with `opencode mcp auth linear-server` |
| Antigravity CLI (`agy`) | `.agents/skills` | `linear-server` entry in the Antigravity MCP config; authenticate through its MCP OAuth prompt |

## Stop Conditions

Distinguish **Hard `STOP`** (abort the active ticket permanently until owner intervention and halt the entire queue) from **Soft `blocked`** (pause before/during an external wait):

- **Hard `STOP` (abort ticket, never finish it, mark `status: STOP` + `**[STOP]**` in `README.md` + `state: stopped` in `HANDOFF.md`, and halt all subsequent sessions):**
  - Entry sees an active `STOP` (`next_ticket.py` exits `3` / `halted: true`, `status: STOP`, `README.md` `STOP` marker, or `HANDOFF.md` `state: stopped`) — exit immediately without doing anything.
  - Something goes seriously wrong mid-ticket, the ticket hits an unresolvable wall (contradictory/impossible spec, unresolvable toolchain/platform/gate failure after root-cause diagnosis, inability to meet contract/budget without workarounds or test weakening, or data/security/R1-scope violation), and the ticket cannot be completed cleanly.
- **Soft `blocked` (pause, record `state: blocked` in `HANDOFF.md`, and report to the user):**
  - `next_ticket.py --check` reports a DAG cycle, missing dependency, or inconsistent status.
  - Target repository identity (`git remote -v`) is ambiguous or target repository does not
    exist and lacks explicit owner repository-creation authorization (`owner_gate: true`).
  - Neither physical `iPhone Air` nor physical `iPad Air M3` is online/available when
    a physical measurement or hardware check is required (`ADR-0078` point 2, `ADR-0099`),
    or a simulated check waits for a manual owner step on the simulator.
  - A CI/review gate or protected-path maintainer approval is pending before merge.

## Acceptance Criteria

- Either:
  1. **Already halted (`STOP`):** saw active `STOP` on entry, took zero actions, modified zero files, and reported the active `STOP` state before exiting; or
  2. **Clean ticket completion:** selected ticket's full `Deliver` scope and inline `<ID>-bdd` native tests are implemented, verified locally (plus physical `floor-mobile` — `iPhone Air` first, `iPad Air M3` fallback — / Mac where applicable, or `simulated` functional checks under `ADR-0078`/`ADR-0099`), merged to target `main`, `docs/r1-delivery/tasks/<ID>-*.md` is marked `status: Done` with `completed_at`/`completed_commit`/`completed_ref`, and `docs/r1-delivery/HANDOFF.md` is updated and merged to `unpolar-architecture` `main`; or
  3. **Fatal wall (`STOP`):** ticket was aborted without merging partial/workaround changes to target `main` or marking `Done`, `status: STOP` + `**[STOP]**` in `docs/r1-delivery/README.md` + `state: stopped` in `docs/r1-delivery/HANDOFF.md` are recorded and merged to `unpolar-architecture` `main` (or preserved locally if Entire is unreachable), and the session exited without starting another ticket; or
  4. **Soft pause/block:** `docs/r1-delivery/HANDOFF.md` records `in_progress`/`blocked` cleanly.
- `verify_architecture.py all`, `next_ticket.py --check`, and `verify_performance_sync.py all` exit 0 with zero errors.
- Outside an entry `STOP`, the active card's Linear issue `[<ID>]` matches `linear_plan.py --id <ID>` (state, labels, description, `blocked by`) and carries a comment with the session outcome, or the ID is listed in `linear_sync_pending` in `HANDOFF.md`.
