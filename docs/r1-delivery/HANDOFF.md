# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-18
active_task: null
active_repo: null
active_branch: null
last_completed: "015"
-->

## Current Status

- **State:** `idle` — `015` (*Qualify agent-harness safeguards*, [015](tasks/015-skills-and-harness-safeguards.md)) is merged on `github.com/bajor/unpolar` `main` (`bee139010bfb514092f7452f30b2b25f717356f7`).
- **Completed R1 implementation cards:** `36` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `015`, `017a`, `018`, `066c`, `066d`, `066g`, `066i`, `066k`, `066l`), `84` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** All remaining ready R1 cards carry `owner_gate: true` (`005`, `069p`, `036a`). Owner action / approval is required before picking the next R1 card.

## Last Completed Ticket

- **Ticket:** `015` — *Qualify agent-harness safeguards* ([015](tasks/015-skills-and-harness-safeguards.md), inline spec [015-bdd](tasks/015-bdd-skills-and-harness-safeguards.md), Linear `UNP-29`)
- **Repository:** `github.com/bajor/unpolar`
- **Completed at:** `2026-12-18`
- **Merged `main` commit:** `bee139010bfb514092f7452f30b2b25f717356f7` (Trail `#93` <https://entire.com/gh/bajor/-/trails/93/changes/unpolar/18>, PR `#18` <https://github.com/bajor/unpolar/pull/18>, CI run <https://github.com/bajor/unpolar/actions/runs/50278526169> **success**)
- **Verification summary:**
  - Added single authoritative runtime hook (`tools/repo/harness_hooks.py`) and static `GEN-01` validator (`tools/repo/harness_check.py`) wired into `tools/repo` CLI (`harness-hook`, `check-harness-safeguards`) and `Makefile` (`check-harness-safeguards` inside `check-fast-portable` and `check-fast-staged`, stages `C`, `P`, `B`).
  - Qualified project-local `PreToolUse` and `Stop` safeguards for `Claude Code` (`.claude/settings.json`, preserving all existing Entire CLI hooks), `Codex CLI` (`.codex/hooks.json`), and `Antigravity CLI` (`.agents/hooks.json`): denies `git commit`/`git push` bypasses (`B1`), runs `make check-fast` on `Stop` for dirty worktrees (`B2`), and gates `entire trail create` on `make check-fast` (`B3`, resolving P14's recorded gap).
  - Documented qualification of all 6 installed harnesses (recording explicit limitations for `OpenCode`, `Pi`, `Gemini CLI`, Codex interactive trust requirement, and nested `agy -p` timeout per `B5`), read-only `xcrun mcpbridge` availability/gap check (`Xcode 26.6`), and local R1 verification guidance naming only existing commands (`18` `make` targets, `9` `tools/repo` commands, `A2`) in `docs/harness-safeguards-and-verification.md` (protected under `POL-01` alongside `.codex/hooks.json` and `.agents/hooks.json`, `A1`), updated `docs/agents-rules-catalog.yaml` (`root-done-04` -> `automated`, gate `GEN-01`), `modules.yaml` (`.codex/**`), `docs/hooks-and-checks.md`, and added 8 native `@task-015` tests (`tools/repo/tests/test_015_harness_safeguards.py`).
  - Full local `.git/hooks/pre-push` (`make check`) PASS (`203/203` Python tests, `BDD-01` `discovered=228 selected=203`, `HYG-01`, `ACTIONLINT`, `APPLE-01` macOS + iOS Simulator Debug/Release + Swift Testing + XCUITest + `Unpolar.app` launch smoke), `verify-r1-boundaries` PASS, strict `verify-performance-sync` PASS on `main` (no performance-watched files changed), `ruff --ignore-noqa` & `pyright` 0 errors, all 3 `015-bdd` seeded deviations verified to fail (`rc=1`), live `@agent` `B4` Claude Code (`2.1.311`) session passed, 100% before/after SHA-256 parity across all 10 external personal config paths (`~/.claude/settings.json`, `~/.codex/config.toml`, `~/.codex/hooks.json`, `~/.gemini/settings.json`, `~/.pi/agent/settings.json`, `~/.gitconfig`, plus 4 absent files), and Round 7 fresh-session pre-push code review `VERDICT: PASS`.
  - Operational note: `entire trail create`'s internal `git push` enforces a 10m timeout whereas full `unpolar` `.githooks/pre-push` (`make check`) takes ~13.5m; pushing first via normal `git push -u origin <branch>` (running full `pre-push` without bypass) and then linking with `entire trail create --project gh/bajor --repo gh/bajor/unpolar --branch <branch>` avoids the 10m kill while keeping `pre-push` intact.

## Unfinished Work

- None.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.

## Blockers

- None.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P16`, `015`, 2026-12-18):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `bee13901...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active, `Claude Code`/`Codex`/`Antigravity` project-local safeguards active) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04` + `P01a` + `P03c` + `066g`, 2026-12-18):** public GitHub repo (`a8c10e03...`, `rebase`-only, live HTTP 200 at <https://bajor.github.io/unpolar-performance/> including initial `unpolar` and `unpolar-inference` reports at <https://bajor.github.io/unpolar-performance/raporty.html>, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05` + `066c` + `066d` + `066g` + `066i` + `066k` + `066l`, 2026-12-18):** public GitHub repo (`a6a29010...`, `rebase`-only, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, hardened `PURE-01`, verified `tag-contract-version` on `main`, pre-push `verify-inference-contract` & `verify-performance-sync` skills + advisory `architecture-diagram` (`DIAG-01`) and `perf-report` (`PERF-12`) skills active, `simplicity-and-reuse` & 4 generic Apple skills locked in `skills.lock.json` with upstream `main`-ancestry verification, Entire mirror + Trails + Merge Gates active) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11)** |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`/`P03`/`066l`:** `simplicity-and-reuse` and generic Apple skills merged on `main` and locked in `unpolar` and `unpolar-inference` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, optional `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `P09`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | **iOS Development signing & `group.app.unpolar.shared` ready (2026-12-17):** `UnpolarIOS` + `UnpolarIOSSafariExtension` + `UnpolarIOSUITests` build, sign, install, and run on physical `iPad Air M3`. Still needed before `P17`/`062`/`065`: `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link ([ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018`, `P09` | **Ready (`017a` + `P09`, 2026-12-17):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed, `Swift 6.3.3`, `automationmodetool` enabled without auth, `iPad Air M3` (`iPad15,3`, iPadOS `27.2.1` `24B156`) paired with UI Automation ON |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`36` Done including `015`; all remaining ready cards carry `owner_gate: true`):**

1. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
2. **`069p`** *(`owner_gate: true`)* — *Sandboxed macOS XPC / `.appex` Metal residency-set and GPU-signal probe* (`github.com/bajor/unpolar-inference`, card [069p](tasks/069p-macos-appex-metal-probe.md)).
3. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `066g`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run the independent review before every push in a fresh subagent (no prior implementation context); no review after a push, and never external `claude -p`, `agy -p` or `codex`. A red CI is fixed locally, the fix is reviewed, then pushed.
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
