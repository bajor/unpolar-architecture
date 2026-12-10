---
name: implement-next-r1-ticket
description: >-
  Use when asked to implement the next unfinished R1 ticket from unpolar-architecture,
  continue R1 delivery in a fresh session, or record task completion and session handoff.
  Selects the next ready R1 card (or resumes unfinished work from HANDOFF.md), locates
  or clones the target repository relative to the architecture root, implements and
  verifies the change (testing physical mobile builds on iPad Air M3 only), merges to
  main, marks the card Done in unpolar-architecture, and writes docs/r1-delivery/HANDOFF.md
  for the next session.
---

# Implement Next R1 Ticket

Execute **one** unfinished R1 ticket end-to-end per fresh session from the root of
`unpolar-architecture` (which remains **permanently active** as the project-wide
high-level orchestrator per `ADR-0067`; `et/unpolar/unpolar` pins it in
`architecture.lock.json` and syncs read-only `docs/architecture/` via
`tools/repo sync-architecture`).

Respect R1 scope rules at all times:
- Inference-only Free R1 (`ADR-0055`, `ADR-0058`, `ADR-0062`, `ADR-0063`, `ADR-0064`,
  `ADR-0065`, `ADR-0066`, `ADR-0067`, `ADR-0068`): no collection, redaction,
  iCloud sync, imported sites, model import, training, or `optional_host_permissions`.
- Never process `Deferred`, `Withdrawn`, or `Merged` cards as standalone work.
  Implement each card's companion `<ID>-bdd-*.md` inline behavioral spec inside the
  card's own PR via native tests (`Swift Testing` `@Test`, `Vitest`, `XCUITest`).
- Never store machine-local home/user directory paths, device UUIDs, signing
  identities, or credentials in tracked files.

## Phase 0 — Session Bootstrap and Ticket Selection

1. In `unpolar-architecture`, verify you are on clean `main` synced with `origin`:
   ```sh
   git status --short --branch && git fetch origin
   ```
   Preserve any unrelated local edits; stop if `main` has unexpected uncommitted changes.
2. Read [docs/r1-delivery/HANDOFF.md](../../../docs/r1-delivery/HANDOFF.md) (if present)
   and check its `handoff-state` block.
3. Run the deterministic selector script:
   ```sh
   python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --json
   ```
4. Decide which card to execute:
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
   | `et/unpolar/unpolar-architecture` | `et/unpolar/unpolar-architecture` | `.` (workspace root) | Live orchestrator (Group A `001`–`005`, `026c`, Day-1 `017a`, handoffs, ADRs) |
   | `et/unpolar/unpolar` | `et/unpolar/unpolar` | `../unpolar-app` (if `../unpolar` is website) | Product monorepo; verify `entire://.../et/unpolar/unpolar` |
   | `et/unpolar/unpolar-inference` | `et/unpolar/unpolar-inference` | `../unpolar-inference` | Decision engine (`DecisionKit`, `bench/`) |
   | `et/unpolar/unpolar-sites` | `et/unpolar/unpolar-sites` | `../unpolar-sites` | Bundled R1 site plugins (`SitePlugin` contract + `x` & `instagram`) |
   | `github.com/bajor/skills` | `bajor/skills` or `bajor/agents` | `../skills` | Generic skills (GitHub PR workflow) |
   | `github.com/bajor/unpolar-inference-releases` | `bajor/unpolar-inference-releases` | `../unpolar-inference-releases` (or `gh release`) | Public GitHub Releases host for `llama.cpp` XCFrameworks and bundled R1 models |
   | `github.com/bajor/unpolar-site-releases` | `bajor/unpolar-site-releases` | `../unpolar-site-releases` (or `gh release`) | Public GitHub Releases host for immutable `@unpolar/sites` tarballs, `SHA256SUMS`, and `release.json` (singular `site`) |
   | `github.com/bajor/unpolar-performance` | `bajor/unpolar-performance` | `../unpolar-performance` | Limits & reports page (GitHub Pages) |
   | `github.com/bajor/unpolar` | `bajor/unpolar` | `../unpolar` | Public website (not the product monorepo!) |
   | `github.com/bajor/buildkite-pipelines` | `bajor/buildkite-pipelines` | `../buildkite-pipelines` | Shared CI pipeline checks |

   For dual-repository cards whose `repository` is `et/unpolar/unpolar`,
   `et/unpolar/unpolar-inference`, or `et/unpolar/unpolar-sites` while
   publishing artifacts to or verifying against a sibling repository (`061b`/`061d`/`062`/`065` <-> `github.com/bajor/unpolar`,
   `P03c`/`066g`/`P03d`/`066i`/`036d` <-> `github.com/bajor/unpolar-performance`,
   `066c`/`069`/`071`/`078`/`078b`/`071a` <-> `github.com/bajor/unpolar-inference-releases`,
   `036a`/`036g`/`045`/`037`/`045a`/`063`/`P16` <-> `github.com/bajor/unpolar-site-releases`,
   `072a`/`078c` <-> `et/unpolar/unpolar-inference`,
   and `P01`/`P03`/`008`/`011`/`036a`/`036f`/`066l` reading `et/unpolar/unpolar-architecture` / `github.com/bajor/skills` / `github.com/bajor/buildkite-pipelines`), locate and verify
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

## Phase 2 — Hardware and Test Device Policy (iPad Air M3 Only)

1. Follow `ADR-0065` (one mobile floor device + `floor-mac`).
2. Follow the mandatory **3-stage verification sequence** for Apple/iPad work:
   - **Stage 1 — Host checks:** Run SwiftPM (`swift test`), Vitest, and Python
     gates on `floor-mac`.
   - **Stage 2 — Simulator `xcodebuild`:** Run simulator build and unit/layout
     checks before touching physical hardware.
   - **Stage 3 — Physical device (`iPad Air M3` + `floor-mac`):** Only after
     Stages 1 and 2 pass, discover physical devices dynamically via
     `xcrun devicectl list devices` (or the `mobilebuild` MCP `list_devices`
     tool):
     - Use **only the paired iPad Air M3 (`iPad15,3`)**, connected **either over
       a USB cable or over the local network** (`devicectl` / Xcode wireless
       debugging — never require USB-only cabling, except unplugged local-network
       runs for battery/Power Profiler) for any physical iOS/iPadOS build,
       UI/Safari extension check, or device benchmark.
     - Keep **auto-lock disabled** on the iPad during device runs; for wireless
       runs keep the Mac and iPad on the **same LAN without AP isolation**.
     - **Do not run tests on an iPhone.**
     - Use the local Mac (`floor-mac`) for host Swift/TypeScript tests, macOS
       targets, and simulators (noting simulators never replace required
       physical evidence).
3. **Strict escalation / stop rule:**
   - If a card genuinely requires a physical iPhone measurement or iPhone-only verification
     that cannot be satisfied on iPad Air M3, **stop immediately** — explain exactly why
     the iPhone is required, record `state: blocked` in `HANDOFF.md`, and ask the user.
   - If physical iPad Air M3 verification is required by the card and the iPad is offline,
     locked, or unreachable, **stop** rather than waiving physical verification.

## Phase 3 — Implement, Verify, Merge to `main`, and Push

1. From an up-to-date `origin/main`, create a focused branch (e.g. `r1/<id>-<slug>`), or
   resume the branch recorded in `HANDOFF.md`. If resuming, check `git log` and existing
   changes first.
2. Implement the minimal, correct scope of the card's `## Deliver` section and its
   inline `<ID>-bdd` behavioral scenarios as native tests, obeying the target repo's
   `AGENTS.md` and type/architecture rules.
3. Run all applicable verification checks on the final edits:
   - Local repo gates (`make check-fast`, `make check`, SwiftPM/Xcodebuild/Vitest targets,
     and every applicable verification skill in the target repository).
   - Physical iPad Air M3 / Mac tests when the card exercises Apple/Safari/device behavior.
   - Record exact commands, destinations (model name, not raw UDIDs in shared docs),
     results, and any unavailable/remote-only checks.
4. Commit logical changes, fetch `origin`, and rebase onto `origin/main` (re-running
   affected checks if the base moved).
5. Publish, obtain independent review, and merge to `main` via the target host's workflow:
   - **Entire (`et/unpolar/*`):** read `entire agent-help trail`, run `entire status --json`,
     create/link the group trail (`entire trail create` or branch link), obtain
     independent code review on the published branch/trail URL following the
     [independent fresh-session review checklist](../../../docs/r1-delivery/agent-protocol.md#independent-fresh-session-review-checklist)
     and native `entire trail finding` (resolve verified findings after pushing fixes;
     report any reviewer/tool unavailability as a blocker per `agent-protocol.md`),
     check merge gates via `entire trail merge --dry-run --json`, merge with
     `entire trail merge --delete-branch --json` (never `--force` or `--rebase`),
     then `git checkout main && git pull --ff-only`.
     If CI or a maintainer gate blocks merge, record `state: blocked` with the exact gate
     and trail URL in `HANDOFF.md` and ask the user.
   - **GitHub (`github.com/bajor/*`):** verify `GH_TOKEN` / keyring auth first (for `gh release create` or GitHub pushes, unset any read-only `GH_TOKEN` if a `repo`-scoped keyring token is active, per `HANDOFF.md`), push branch, open a PR (`gh pr create`), pass
     required checks and independent review, and merge via `gh pr merge --rebase` (never squash/merge
     commit; or push `main` directly only when the repo uses direct `main` pushes such as
     `unpolar-performance` and local gates/hooks pass), then sync local `main`.
6. Record the full merged commit SHA on `main` and the trail/PR URL.
   For dual-repository cards that write to two repositories (e.g. `061b`,
   `061d`, `062`, `065`, `036a`, `036g`, `045`, `066c`, `071`, `078b`, `P03c`, `066g`): merge/publish
   the upstream/producer artifact repository first (e.g. GitHub Release to `bajor/unpolar-site-releases` / `bajor/unpolar-inference-releases` or
   `bajor/unpolar-performance` report), then merge the primary `et/unpolar/*`
   change referencing that immutable SHA/tag. If the secondary publish succeeds
   and the primary merge fails, record `state: blocked` (with the already-merged
   secondary commit/URL) in `HANDOFF.md` so the next session finishes only the
   remaining repo without re-publishing duplicates.
7. If the merged work changed a limit, measurement, experiment, budget, or card status
   tracked by `bajor/unpolar-performance`, run its `refresh-limits` skill (or note the
   pending refresh explicitly in `HANDOFF.md` if separate).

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
     `et/unpolar/unpolar/docs/architecture/`, while this repository remains the
     canonical live orchestrator for ticket status, ADRs, and cross-repo handoffs.
2. **Always update [docs/r1-delivery/HANDOFF.md](../../../docs/r1-delivery/HANDOFF.md):**
   - Update the top `<!-- handoff-state ... -->` YAML block:
     - On clean completion: `state: idle`, `active_task: null`, `active_repo: null`,
       `active_branch: null`, `last_completed: "<ID>"`.
     - If paused mid-implementation: `state: in_progress`, `active_task: "<ID>"`,
       `active_repo: "<canonical-repo>"`, `active_branch: "<branch>"`, plus an explicit
       checklist of completed vs remaining work on that branch.
     - If blocked (missing repo authorization, CI/human gate, or iPhone requirement):
       `state: blocked`, `active_task: "<ID>"`, exact blocker, URL, and required action.
   - Update `updated_at_utc`, **Last Completed Ticket**, **Unfinished Work**, **Blockers**,
     and **Next Recommended Ticket(s)** (re-running `next_ticket.py --json` after marking
     the card `Done`).
3. Validate `unpolar-architecture` before committing and pushing by running both
   mandatory project-local verification skills
   [verify-unpolar-architecture](../verify-unpolar-architecture/SKILL.md) and
   [verify-performance-sync](../verify-performance-sync/SKILL.md):
   ```sh
   python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py all \
     --evidence-dir /tmp/verify-unpolar-architecture-proof
   python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --check
   python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py all \
     --branch-safe --evidence-dir /tmp/verify-performance-sync-proof
   ```
   Perform the qualitative diff wall-hunting pass (`0` errors across links, anchors, specs,
   DAG, R1 walls, and branch-safe perf sync).
4. Commit the architecture update on a fresh branch from `origin/main` (`docs/r1-handoff-<id>`),
   publish with `entire trail create`, check `entire trail merge --dry-run --json`, merge
   with `entire trail merge --delete-branch --json`, and sync local `main`.
   Immediately after merging to `main` (never pinning an unmerged branch SHA), if any watched
   performance file changed since `../unpolar-performance/data/meta.json`'s `source_commit`
   (or `source_commits`), run `refresh-limits` in `../unpolar-performance` (`make build && make check`,
   commit, push `main`), then run strict `verify_performance_sync.py all --evidence-dir /tmp/verify-performance-sync-proof`
   on `main`.
   (If work only paused in a target repo without changing `unpolar-architecture` card status,
   still merge or explicitly persist the updated `HANDOFF.md` so the next fresh session
   reads the true state from `main`.)

## Stop Conditions

Stop, preserve state, record `HANDOFF.md`, and report to the user if:
- `next_ticket.py --check` reports a DAG cycle, missing dependency, or inconsistent status.
- Target repository identity (`git remote -v`) is ambiguous or target repository does not
  exist and lacks explicit owner repository-creation authorization.
- A ticket requires physical iPhone verification not satisfiable on iPad Air M3, or
  the iPad Air M3 is unavailable when physical evidence is required.
- Required gates fail twice, a protected path / maintainer unblock is needed, or a CI/review
  gate blocks merge.

## Acceptance Criteria

- Selected ticket's full `Deliver` scope and inline `<ID>-bdd` native tests are implemented,
  verified locally (plus iPad Air M3 / Mac where applicable), and merged to target `main`.
- `docs/r1-delivery/tasks/<ID>-*.md` is marked `status: Done` with `completed_at`,
  `completed_commit`, and `completed_ref` (or `HANDOFF.md` records `in_progress`/`blocked`).
- `docs/r1-delivery/HANDOFF.md` is updated, valid, and pushed/merged to `main` so a fresh
  session running `next_ticket.py --json` picks up seamlessly.
- `verify_architecture.py all`, `next_ticket.py --check`, and `verify_performance_sync.py all` exit 0 with zero errors.
