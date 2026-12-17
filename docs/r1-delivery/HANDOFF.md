# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-17
active_task: null
active_repo: null
active_branch: null
last_completed: "P09"
-->

## Current Status

- **State:** `idle` — `P09` (*Record device performance history for perf-gated runs*, [P09](tasks/P09-device-performance-history.md) with inline [P09-bdd](tasks/P09-bdd-device-performance-history.md)) is merged on `github.com/bajor/unpolar` `main` (`a4d8a63bbbdfb7b405eb1c5faadde5d4f71b91ba`), governed by newly accepted [ADR-0073](../adr/0073-r1-informational-perf-regressions-and-ipad-only-perf-check.md) (iPad-only `floor-mobile` for R1 `PERF-09` / `perf-check`, informational R1 slowdown deltas, merge-blocking regression gate deferred to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md)).
- **Completed R1 implementation cards:** `27` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `017a`, `018`), `93` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** Pick the next ready R1 card (`P03c`, `P10`, `066c` [longest critical path], `015`, `005` [`owner_gate: true`], or `036a` [`owner_gate: true`]).

## Last Completed Ticket

- **Ticket:** `P09` — *Record device performance history for perf-gated runs* ([P09](tasks/P09-device-performance-history.md), inline [P09-bdd](tasks/P09-bdd-device-performance-history.md))
- **Repository:** `github.com/bajor/unpolar`
- **Completed at:** `2026-12-17`
- **Merged `main` commit (`github.com/bajor/unpolar`):** `a4d8a63bbbdfb7b405eb1c5faadde5d4f71b91ba`
- **Trail / Change:** Trail `#66` (<https://entire.com/gh/bajor/-/trails/66>), change <https://entire.com/gh/bajor/-/trails/66/changes/unpolar/15> (PR <https://github.com/bajor/unpolar/pull/15>); accompanied by architecture Trail `#65` (<https://entire.com/gh/bajor/-/trails/65>, `18eb1aabb36c7509bbe9e1fd22bbe75a325f16a1`, [ADR-0073](../adr/0073-r1-informational-perf-regressions-and-ipad-only-perf-check.md) & [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md)).
- **Verification summary:**
  - Registered single `docs` evidence module `id: performance` (`path: performance`, `kind: docs`, `device_perf: false`, exempt from `CHG-01`) with `performance/measurements/`, `performance/profiles/`, `performance/AGENTS.md` (cataloged in `docs/agents-rules-catalog.yaml`), and `performance/README.md`.
  - Delivered `tools/repo/perf_history.py`, `tools/repo/perf_runner.py` (`tools/repo perf-run` with shared per-device advisory locks, `--doctor`, `xcodebuild`/`xcresulttool` metric extraction, full app/`.appex`/framework `build_digest`, and `tools/repo perf-sanitize-profile` reconstructing sanitized leaf call paths), and extended `tools/repo/r1_performance.py` (`make check-r1-performance`) with `--live-ci` and `--check-committed-history` modes, `docs-only` `not-applicable` short-circuit, rebase-merge-safe `main` tree baseline lookup (`git ls-tree`), append-only history enforcement, tolerance-widening prevention on newly added/candidate records (safe under future budget tightening), mandatory `cause` on any past-threshold delta (slower or faster), `A1` identifier/path/hostname/Team-ID hygiene, and Task `018` legacy `RECORDS=` flat fixture compatibility.
  - Synced `docs/architecture/` in `github.com/bajor/unpolar` to `unpolar-architecture` `18eb1aabb36c7509bbe9e1fd22bbe75a325f16a1` (`architecture.lock.json`, picking up `ADR-0072`, `ADR-0073`, `PERF-R2-01`, and updated `P09`/`P09-bdd`).
  - Created root `.agents/skills/perf-check/` (`SKILL.md` + `features/{README,launch-idle-baseline,regression-and-cause,scope-and-history}.md`), registered in `tools/repo/protected-paths.yaml` (`verification_skills`, `SKL-02`) and `skills.lock.json` (`local_skills`, `SKL-01`).
  - Added warm-launch benchmark (`testApplicationWarmLaunchSmokeMetric`) and iPadOS 27.2.1 `XCTClockMetric` `[.manuallyStart, .manuallyStop]` cold-launch measurement in `perf/benchmarks/LaunchIdleSmokeBenchmarks.swift`, plus local screen-lock detection (`CGSSessionScreenIsLocked`) in `tools/repo/apple_verify.py` (while `CI=true` / hosted `macos-26` remains unconditional).
  - Captured and committed append-only physical `floor-mobile` (`iPad Air 11-inch (M3)`, `iPad15,3`, iPadOS `27.2.1` / `24B156`, Xcode `26.6`) baselines and repeat comparisons under `performance/measurements/` (`app_idle_memory_mib` `16.78–17.50 MiB`, `app_launch_cold_ms` `2504–2580 ms`, `app_launch_warm_ms` `2538–2570 ms`, repeat deltas within `-2.95%..+4.10%`, zero identifiers).
  - Qualified `.agents/skills/perf-check/` in fresh `claude -p` sessions: `B6` unavailable `floor-mobile` fixture reported `BLOCKED` (`exit 2`, refusing simulator/iPhone substitution or CI deferral); `B3`/`B8` physical seeded `+650 ms` `UnpolarIOSApp.init()` slowdown on `iPad Air M3` detected `+27.10%` cold / `+26.31%` warm regression, attributed the exact seeding commit in `cause`, verified recovery after revert with failing record preserved, and verified deleting the failing record fails `--check-committed-history`.
  - Added native `@task-P09` test suites (`tools/repo/tests/test_p09_device_performance_history.py`, `tools/repo/tests/test_p09_perf_guards.py`).
  - Local verification on exact pushed commit `366210ffb2ff7de6224b7396d397a91df5f80049`: `make check` (`TEST-01: 184/184`, `CHG-01: OK`, `BDD-01: OK (discovered=200, selected=184)`, `HYG-01: 0 leaks`, `ACTIONLINT OK`, `APPLE-01: OK`), `make check-r1-performance CHECK_COMMITTED_HISTORY=1 BASE_SHA=origin/main` (`PERF-09: OK, records=4, devices=floor-mobile`), `ruff` (`0 errors`), `pyright` (`0 errors, 0 warnings`), `verify-r1-boundaries` (`PASS`), `verify-performance-sync --branch-safe` (`PASS`).
  - Fresh-session independent `claude -p` review: Round 1 (`2e952ce`) caught Linux `FileNotFoundError: 'xcodebuild'` + tolerance/baseline/live-ci/call-path findings; Round 2 (`eba77da`) caught rebase-merge `main` SHA rewrite + historical budget tightening; Round 3 (`366210f`) returned **PASS** (0 open Blocker/Major findings).
  - Live GitHub Actions CI & Entire merge-gate evidence:
    - Exact-HEAD CI run (`366210f`): <https://github.com/bajor/unpolar/actions/runs/50006738231> (`success`, all required jobs green including `ubuntu-latest` `make check-fast-portable` + `make check-behavioral-coverage`, `policy-gate` + `maintainer approval`, and hosted `macos-26` `make check-apple`).
    - `entire trail merge unpolar/15 --project gh/bajor --dry-run --json` -> `mergeable: true`, `blockers: []`; merged without bypass as `a4d8a63bbbdfb7b405eb1c5faadde5d4f71b91ba`.

## Unfinished Work

- None.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.
- **Post-merge `unpolar-performance` sync note:** `../unpolar-performance` currently has pre-existing local edits (`M .agents/skills/refresh-limits/SKILL.md`, `M AGENTS.md`). Once `../unpolar-performance` is clean, run `refresh-limits` to sync `ADR-0073`, `PERF-R2-01`, and seed `source_commits.unpolar` (`a4d8a63b...`).
- **Note for `066c` (next `unpolar-inference` card):** Update `tag-contract-version`'s `if:` in `github.com/bajor/unpolar-inference/.github/workflows/ci.yml` to `if: ${{ always() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}` so `tag-contract-version` executes on every green `main` push.

## Blockers

- None. (Previous `P09` Apple Developer iOS provisioning block was resolved by the owner on 2026-12-17: Xcode Apple Developer account signed in, App Group `group.app.unpolar.shared` registered and attached to `app.unpolar.ios` and `app.unpolar.ios.safari`, UI Automation enabled on `iPad Air M3`, and macOS `automationmodetool` configured without interactive auth.)

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P09`, 2026-12-17):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `a4d8a63b...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04`, 2026-12-11):** public GitHub repo (`rebase`-only, live HTTP 200 at <https://bajor.github.io/unpolar-performance/>, Entire mirror + Trails + Merge Gates active) |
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

**Unlocked R1 Backlog (`27` Done including `P09`):**

1. **`P03c`** *(unlocked by `P09`, `owner_gate: false`)* — *Performance report skill for the product repository* (`github.com/bajor/unpolar`, card [P03c](tasks/P03c-product-performance-report-skill.md)).
2. **`P10`** *(unlocked by `P09`, `owner_gate: false`)* — *Add UX verification for each app* (`github.com/bajor/unpolar`, card [P10](tasks/P10-per-app-ux-verification.md)).
3. **`066c`** *(longest critical path, `owner_gate: false`)* — *Create the inference repository and its pipeline* (`github.com/bajor/unpolar-inference`, card [066c](tasks/066c-inference-repository.md)).
4. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
5. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
6. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Independent code review policy:** Run fresh-session independent reviews with `claude -p` first (no prior implementation context), falling back to Antigravity's built-in models (`claude-opus-5-5-medium`) only if `claude -p` is unavailable or quota-exhausted (never external `codex`).
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
