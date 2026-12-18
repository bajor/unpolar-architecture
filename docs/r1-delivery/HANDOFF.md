# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-18
active_task: null
active_repo: null
active_branch: null
last_completed: "066g"
-->

## Current Status

- **State:** `idle` — `066g` (*Performance report skill for the inference repository*, [066g](tasks/066g-inference-performance-report-skill.md)) is merged on `github.com/bajor/unpolar-inference` `main` (`a6a29010ba4700de8fac8e06366aedca643e4915`) and its initial `PERF-12` report (`root..a6a2901`) is published on `github.com/bajor/unpolar-performance` `main` (`a8c10e035abf33ad0ba3357f6441ef2c4aeaa839`).
- **Completed R1 implementation cards:** `35` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `017a`, `018`, `066c`, `066d`, `066g`, `066i`, `066k`, `066l`), `85` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** Pick the next ready R1 card (`015`, or `owner_gate: true` cards `005` / `069p` / `036a`).

## Last Completed Ticket

- **Ticket:** `066g` — *Performance report skill for the inference repository* ([066g](tasks/066g-inference-performance-report-skill.md), Linear `UNP-85`)
- **Repositories:** `github.com/bajor/unpolar-inference` (primary) and `github.com/bajor/unpolar-performance` (initial `PERF-12` report)
- **Completed at:** `2026-12-18`
- **Merged `main` commits:**
  - `github.com/bajor/unpolar-inference`: `a6a29010ba4700de8fac8e06366aedca643e4915` (Trail `#89` <https://entire.com/gh/bajor/-/trails/89/changes/unpolar-inference/11>, PR `#11` <https://github.com/bajor/unpolar-inference/pull/11>, CI run <https://github.com/bajor/unpolar-inference/actions/runs/50252281235> **success**)
  - `github.com/bajor/unpolar-performance`: `a8c10e035abf33ad0ba3357f6441ef2c4aeaa839` (Trail `#91` <https://entire.com/gh/bajor/-/trails/91/changes/unpolar-performance/7>, PR `#9` <https://github.com/bajor/unpolar-performance/pull/9>)
- **Verification summary:**
  - Added project-local advisory skill `.agents/skills/perf-report/SKILL.md` (`PERF-12`, `ADR-0064` decision 16; worktree-safe `--git-common-dir` discovery, single clone of `github.com/bajor/unpolar-performance`, fail-closed on non-`main`/dirty/ahead checkout, non-FF-safe Doctor dry-run push, `--repo unpolar-inference` helper invocations with zero local helper copies, `docs/measurements/history/` + `contract/profiles.yaml` `BUDGET-03` rules, `no metrics history yet` default pre-`069a`, post-push publish ordering), advisory `Makefile` target `make check-perf-reports` (with `set -eu`, `PERF_REPO`/`UNPOLAR_PERFORMANCE_REPO`/linked-worktree resolution, kept out of `check-fast`, `check`, `.githooks/*`, and `.github/workflows/*`), `AGENTS.md` & `README.md` updates (synced `agents/unpolar-inference/AGENTS.md` here), and 9 native inline tests (`@task-066g` `A1`–`A3`, `B1`–`B7`, and all 6 `066g-bdd` seeded deviations in `tools/tests/test_066g_performance_report_skill.py`).
  - Full `.githooks/pre-push` (`make check`) PASS (`116/116` Python 3.14 tests, `26/26` Swift Testing cases, `swift-format`, `swiftlint` 0 violations, `HYG-01` PASS), `9/9` `066g` tests on macOS `/usr/bin/python3` 3.9.6 PASS, `ruff --ignore-noqa` 0 errors, `pyright --pythonversion 3.9` 0 errors, `verify_inference_contract.py all` PASS, `verify_performance_sync.py all --branch-safe` PASS, `make check-arch-diagram` PASS, fresh-session subagent discovery (`A3`) PASS, and pre-push independent reviews passed (Round 2 `VERDICT: PASS` for `unpolar-inference`; `VERDICT: PASS` for `unpolar-performance` initial report).
  - Published `unpolar-inference`'s initial `PERF-12` report (`reports/unpolar-inference/2026-12-18-a6a2901.md`, `reports/metrics/unpolar-inference.csv` row `unpolar-inference:a6a2901:1` `no record: no metrics history yet`, rebuilt `site/raporty.html`); `make check-perf-reports` on `unpolar-inference` `main` passes (`ok: unpolar-inference covers a6a29010ba4700de8fac8e06366aedca643e4915 (1 report(s))`) and `make check` in `unpolar-performance` passes (`40/40` tests, 2 reports across 2 repos, 16 pages).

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
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P10`, `P03c`, 2026-12-17):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `8b0e7b16...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active) |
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

**Unlocked R1 Backlog (`35` Done including `066g`):**

1. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
2. **`069p`** *(`owner_gate: true`)* — *Sandboxed macOS XPC / `.appex` Metal residency-set and GPU-signal probe* (`github.com/bajor/unpolar-inference`, card [069p](tasks/069p-macos-appex-metal-probe.md)).
3. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
4. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `066g`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run the independent review before every push in a fresh subagent (no prior implementation context); no review after a push, and never external `claude -p`, `agy -p` or `codex`. A red CI is fixed locally, the fix is reviewed, then pushed.
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
