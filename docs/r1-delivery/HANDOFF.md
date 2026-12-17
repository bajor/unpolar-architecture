# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-17
active_task: null
active_repo: null
active_branch: null
last_completed: "P03c"
-->

## Current Status

- **State:** `idle` — `P03c` (*Performance report skill for the product repository*, [P03c](tasks/P03c-product-performance-report-skill.md) with inline [P03c-bdd](tasks/P03c-bdd-product-performance-report-skill.md)) is merged across `github.com/bajor/unpolar` `main` (`fcd0d6b92cb96917b238901db420dfe3d97b4ca0`) and `github.com/bajor/unpolar-performance` `main` (`02462db02c26127cb50bfe0e5772d9726e9f2e69` metric directions + `62ae2e749d2adc475263af04c9a536f431bf26d3` first `unpolar` report `root..fcd0d6b`).
- **Completed R1 implementation cards:** `28` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `017a`, `018`), `92` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** Pick the next ready R1 card (`P10`, `066c` [longest critical path], `015`, `005` [`owner_gate: true`], or `036a` [`owner_gate: true`]).

## Last Completed Ticket

- **Ticket:** `P03c` — *Performance report skill for the product repository* ([P03c](tasks/P03c-product-performance-report-skill.md), inline [P03c-bdd](tasks/P03c-bdd-product-performance-report-skill.md))
- **Repositories:** `github.com/bajor/unpolar` + `github.com/bajor/unpolar-performance`
- **Completed at:** `2026-12-17`
- **Merged `main` commits:**
  - `github.com/bajor/unpolar`: `fcd0d6b92cb96917b238901db420dfe3d97b4ca0` (change <https://entire.com/gh/bajor/-/trails/68/changes/unpolar/16>)
  - `github.com/bajor/unpolar-performance`: `02462db02c26127cb50bfe0e5772d9726e9f2e69` (metric directions & hook git-env isolation, change <https://entire.com/gh/bajor/-/trails/68/changes/unpolar-performance/5>) and `62ae2e749d2adc475263af04c9a536f431bf26d3` (first `unpolar` report `root..fcd0d6b`, change <https://entire.com/gh/bajor/-/trails/68/changes/unpolar-performance/6>)
- **Trail:** Trail `#68` (<https://entire.com/gh/bajor/-/trails/68>)
- **Verification summary:**
  - Aligned `METRIC_DIRECTIONS` in `github.com/bajor/unpolar-performance` (`scripts/report_schema.py` + `reports/README.md`) with `P09` `launch_idle` (`app_launch_cold_ms`, `app_launch_warm_ms`, `app_idle_memory_mib`) and `ADR-0072` MiB/headroom metrics, and isolated git subprocesses (`clean_git_env` / `GIT_LOCAL_ENV_VARS`) with regression test `F8` so `pre-commit` hooks never mutate parent checkouts; CI run <https://github.com/bajor/unpolar-performance/actions/runs/50036741777> (`success`), fresh-session `claude -p` Round 2 review **PASS**.
  - Delivered `.agents/skills/perf-report/SKILL.md` in `github.com/bajor/unpolar` (clones `unpolar-performance` once, resolves linked worktrees via `--git-common-dir`, stops on uncommitted/untracked changes or unpushed commits ahead of `origin/main`, calls `unpolar-performance` helpers directly with `--repo unpolar` without copying helpers, forbids benchmarking, cites every value of every `performance/measurements/` record including failing runs, notes `DecisionKit`/`@unpolar/sites` pin moves and budget-cited records in `## Path`, pushes only after `unpolar` is pushed).
  - Added manual/weekly advisory `make check-perf-reports` in `Makefile` (resolving default `HEAD` to full commit SHA, resolving linked worktrees via `--git-common-dir`, failing closed when `unpolar-performance` is missing, and remaining absent from `.githooks/*` and `.github/workflows/*.yml`), registered `.agents/skills/perf-report/**` in `tools/repo/protected-paths.yaml` (`verification_skills`, `SKL-02`) and `.agents/skills/perf-report` in `skills.lock.json` (`local_skills`, `SKL-01`), and updated `AGENTS.md` + `docs/agents-rules-catalog.yaml` (`DOCS-01`).
  - Added native `@task-P03c` / `@task-P03c @agent` test suite (`tools/repo/tests/test_p03c_product_performance_report_skill.py`) covering `A1`–`A3`, `B1`–`B7`, and all 6 seeded deviations (10/10 OK; `ruff` 0 errors; `pyright` 0 errors/warnings; `BDD-01 --tag @agent`: `discovered=210, selected=6`).
  - Live fresh-session `claude -p` qualifications: confirmed `A3` skill discovery (`perf-report` discovered at `.agents/skills/perf-report/SKILL.md` via `.claude/skills -> ../.agents/skills`), and ran a fresh `claude -p` session following `.agents/skills/perf-report/SKILL.md` end-to-end on a disposable 3-commit slowdown fixture (`make check-perf-reports` passed `exit 0` with zero benchmarks run, all 3 commits listed, `cause` + hunk verified).
  - Local full `pre-push` `make check` on exact pushed commit `d48d45d4f1a08708dd32352161662ec1573d711d`: `TEST-01: 188/188`, `CHG-01: OK`, `BDD-01: OK (discovered=210, selected=188)`, `HYG-01: 0 leaks`, `ACTIONLINT OK`, `APPLE-01: OK`, `verify-r1-boundaries`: `PASS`, `verify-performance-sync --branch-safe`: `PASS`.
  - Live GitHub Actions CI (`unpolar/16`): <https://github.com/bajor/unpolar/actions/runs/50042800081> (`success`, all required jobs green including hosted `macos-26` `make check-apple`, `policy-gate`, `policy-approval`, `BDD-01`, `CHG-01`, `HYG-01`, `ci-gate`); fresh-session `claude -p` Round 2 review **PASS** (6/6 mutation checks passed); merged cleanly as `fcd0d6b92cb96917b238901db420dfe3d97b4ca0`.
  - Published `unpolar`'s first `PERF-12` report (`reports/unpolar/2026-12-17-fcd0d6b.md`, `reports/metrics/unpolar.csv` with 12 rows from all 4 `P09` `floor-mobile` records, 3 black-and-white SVG charts under `reports/unpolar/charts/`, and rebuilt `site/raporty.html`) in `github.com/bajor/unpolar-performance` (`62ae2e749d2adc475263af04c9a536f431bf26d3`); CI run <https://github.com/bajor/unpolar-performance/actions/runs/50045667983> (`success`), fresh-session `claude -p` review **PASS**, and live `make -C ../unpolar check-perf-reports` on merged `main` returned `ok: unpolar covers fcd0d6b92cb96917b238901db420dfe3d97b4ca0 (1 report(s))`.

## Unfinished Work

- None.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.
- **Post-merge `unpolar-performance` sync note:** `../unpolar-performance` still has pre-existing local edits (`M .agents/skills/refresh-limits/SKILL.md`, `M AGENTS.md`), and `../unpolar-architecture` has pre-existing local edits (`M .agents/skills/implement-next-r1-ticket/SKILL.md`, `M docs/r1-delivery/agent-protocol.md`). Once `../unpolar-performance` is clean, run `refresh-limits` to sync `ADR-0073`, `PERF-R2-01`, and seed `source_commits.unpolar` (`fcd0d6b9...`).
- **Note for `066c` (next `unpolar-inference` card):** Update `tag-contract-version`'s `if:` in `github.com/bajor/unpolar-inference/.github/workflows/ci.yml` to `if: ${{ always() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}` so `tag-contract-version` executes on every green `main` push.

## Blockers

- None.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P09`, `P03c`, 2026-12-17):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `fcd0d6b9...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04` + `P01a` + `P03c`, 2026-12-17):** public GitHub repo (`62ae2e74...`, `rebase`-only, live HTTP 200 at <https://bajor.github.io/unpolar-performance/> including first `unpolar` report at <https://bajor.github.io/unpolar-performance/raporty.html>, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05`, 2026-12-11):** public GitHub repo (`rebase`-only, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11)** |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` and generic Apple skills merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, optional `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `P09`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | **iOS Development signing & `group.app.unpolar.shared` ready (2026-12-17):** `UnpolarIOS` + `UnpolarIOSSafariExtension` + `UnpolarIOSUITests` build, sign, install, and run on physical `iPad Air M3`. Still needed before `P17`/`062`/`065`: `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link ([ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018`, `P09` | **Ready (`017a` + `P09`, 2026-12-17):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed, `Swift 6.3.3`, `automationmodetool` enabled without auth, `iPad Air M3` (`iPad15,3`, iPadOS `27.2.1` `24B156`) paired with UI Automation ON |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`28` Done including `P03c`):**

1. **`P10`** *(first ready in README order, `owner_gate: false`)* — *Add UX verification for each app* (`github.com/bajor/unpolar`, card [P10](tasks/P10-per-app-ux-verification.md)).
2. **`066c`** *(longest critical path, `owner_gate: false`)* — *Create the inference repository and its pipeline* (`github.com/bajor/unpolar-inference`, card [066c](tasks/066c-inference-repository.md)).
3. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
4. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
5. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run fresh-session independent reviews with `claude -p` first (no prior implementation context), falling back to Antigravity's built-in models (`claude-opus-5-5-medium`) only if `claude -p` is unavailable or quota-exhausted (never external `codex`).
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
