# R1 Session Handoff

<!-- handoff-state
state: blocked
updated_at_utc: 2026-12-17
active_task: "066i"
active_repo: "github.com/bajor/unpolar-inference"
active_branch: "r1/066i-verify-performance-sync"
last_completed: "066c"
-->

## Current Status

- **State:** `blocked` — `066i` (*Pre-push performance-sync verification skill (`verify-performance-sync`) for the inference repository*, [066i](tasks/066i-inference-performance-sync-skill.md)) is implemented, verified, and passed independent fresh-session review (`VERDICT: PASS`, `0` open findings) on `github.com/bajor/unpolar-inference` branch `r1/066i-verify-performance-sync` (`fc9e114aaef401136a13802154b864ebae89402b`, Trail `#76` <https://entire.com/gh/bajor/-/trails/76/changes/unpolar-inference/7>, PR `#7` <https://github.com/bajor/unpolar-inference/pull/7>), waiting solely on human maintainer `bajor` approval for GitHub Environment `protected-paths` (`POL-01`/`SKL-02`) on CI run <https://github.com/bajor/unpolar-inference/actions/runs/50170167339>.
- **Completed R1 implementation cards:** `30` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `017a`, `018`, `066c`), `90` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** Approve `protected-paths` deployment on <https://github.com/bajor/unpolar-inference/actions/runs/50170167339>, then merge Trail `#76` (`unpolar-inference/7`) and mark `066i` `Done`.

## Last Completed Ticket

- **Ticket:** `066c` — *Create the inference repository and its pipeline* ([066c](tasks/066c-inference-repository.md), inline [066c-bdd](tasks/066c-bdd-inference-repository.md))
- **Repository:** `github.com/bajor/unpolar-inference`
- **Completed at:** `2026-12-17`
- **Merged `main` commit:** `26fdb87e1a49835f5a3201255a69d217122d6f1b` (change <https://entire.com/gh/bajor/-/trails/73/changes/unpolar-inference/6>)
- **Trail:** Trail `#73` (<https://entire.com/gh/bajor/-/trails/73>)
- **Verification summary:**
  - Verified `github.com/bajor/unpolar-inference` (`public`, Apache-2.0, `allow_rebase_merge: true`, `delete_branch_on_merge: true`, Branch Ruleset `#29281093` requiring `ci-gate` + linear history, Environment `protected-paths` with required reviewer `bajor`, `AGENTS.md`/`CLAUDE.md`, `Package.swift` with `DecisionContract`/`ModelAdmission`/`BasalRuntime`+`PrivacyInfo.xcprivacy`/`ModelPreparation`/`decisions`/`bench`, `licenses.yaml`, `skills.lock.json`, `.githooks/*` + `.git/hooks/*` with `core.hooksPath` unset).
  - Fixed `tag-contract-version` skip bug in `.github/workflows/ci.yml` (`if: ${{ !cancelled() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}`) and added split single-aspect B5 Swift Testing `@Test` coverage with shared `RepositoryFixture.parseWorkflowJobBlocks()`.
  - Hardened `PURE-01` in one authoritative home (`tools/lib/source_checks.py`; removed duplicate `pure_core_*` SwiftLint rules in `.swiftlint.yml`): strict per-target import allowlist (`DecisionContract` empty; `ModelAdmission` `DecisionContract` only), Swift 6.2-aware fail-closed lexer (comments, raw/multiline strings with nested interpolations, `#/.../#` extended regex escapes, SE-0451 backticked identifiers, newline/EOF unclosed rejection, bare `/.../` regex ban preserving division/operator `/`), word-boundary `IMPURE_API_PATTERNS`, `dump-package` checks for pure dependencies and empty `settings`, and 14 focused true-unit Python tests (`tools/tests/test_inference_tools.py`).
  - Local `make check` & `pre-push`: PASS (`check-fast-portable`, Python `unittest` `14/14 OK`, `check-hygiene`, `swift-format` 0 violations, `swiftlint` 0 violations, `swift build -warnings-as-errors`, `swift test -warnings-as-errors` `26/26` Swift Testing cases PASS); `make check-skills` PASS; `ruff check tools` 0 errors; `pyright tools` 0 errors/warnings.
  - All 4 `066c-bdd` seeded deviations verified failing on disposable copies (`B2` PURE-01, `B5` tagging, `B1` `swiftlint:disable`, `OSS-01`/`A1` product dependency); unauthenticated public HTTPS SwiftPM resolution (`swift package resolve` + `xcodebuild -scheme ConsumerCheck -resolvePackageDependencies` against `https://github.com/bajor/unpolar-inference.git`) verified (`ADR-0070` / `M06` retired `entire://`); ephemeral native `gh release` round-trip verified.
  - Live GitHub Actions CI: PR run <https://github.com/bajor/unpolar-inference/actions/runs/50146734678> (**success**, including `policy-approval`, `make check-fast-portable`, `make check-swift` on `macos-26`, `actionlint`, `HYG-01`, and `ci-gate`); post-merge `main` push run <https://github.com/bajor/unpolar-inference/actions/runs/50152144929> (**success**, confirming `tag contract version on main (MODEL-08)` executed with `success`, not `skipped`); fresh-session independent `claude -p` audit **VERDICT: PASS** with `0` open findings.

## Unfinished Work

- **`066i` awaiting `protected-paths` approval and merge (`github.com/bajor/unpolar-inference`):**
  - Branch: `r1/066i-verify-performance-sync`, exact HEAD `fc9e114aaef401136a13802154b864ebae89402b`.
  - Trail / PR: Trail `#76` (<https://entire.com/gh/bajor/-/trails/76/changes/unpolar-inference/7>), PR `#7` (<https://github.com/bajor/unpolar-inference/pull/7>).
  - Verification completed on exact HEAD: `make check` & `.githooks/pre-push` PASS (`68/68` Python 3.14 tests [`54` `066i` + `14` `066c`/`M05`], `54/54` `066i` tests on macOS system `/usr/bin/python3` 3.9.6, `26/26` Swift Testing cases, `ruff` 0 errors, `pyright` 0 errors, both `066i` seeded deviations verified failing, `verify_performance_sync.py all --branch-safe` PASS); all 4 automated GitHub Actions CI jobs on <https://github.com/bajor/unpolar-inference/actions/runs/50170167339> (`plan affected checks`, `make check-fast-portable`, `policy gate`, `HYG-01`) **success**; final fresh-session `claude -p` audit returned **`VERDICT: PASS`** with `0` open findings (`19` findings across 5 rounds resolved).
  - Remaining after owner approval: wait for `ci-gate` green on `50170167339`, merge via `entire trail merge 76 --project gh/bajor --json`, verify post-merge `main` push CI passes, mark `066i` `status: Done` in `unpolar-architecture`, and return `HANDOFF.md` to `state: idle`.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.
- **Post-merge `unpolar-performance` sync note:** `../unpolar-performance` still has pre-existing local edits (`M .agents/skills/refresh-limits/SKILL.md`, `M AGENTS.md`), and `../unpolar-architecture` has pre-existing local edits (`M .agents/skills/implement-next-r1-ticket/SKILL.md`, `M docs/r1-delivery/agent-protocol.md`). Once `../unpolar-performance` is clean, run `refresh-limits` to sync `ADR-0073`, `PERF-R2-01`, and seed `source_commits.unpolar` (`8b0e7b16...`).

## Blockers

- **Maintainer approval required (`POL-01` / `SKL-02`) for `066i`:** Approve the pending `protected-paths` environment deployment (`bajor`) on GitHub Actions run <https://github.com/bajor/unpolar-inference/actions/runs/50170167339> (PR `#7` <https://github.com/bajor/unpolar-inference/pull/7>, Trail `#76` <https://entire.com/gh/bajor/-/trails/76/changes/unpolar-inference/7>) because `066i` creates `.agents/skills/verify-performance-sync/**` and updates `AGENTS.md`, `.githooks/pre-push`, and `tools/tests/test_066i_performance_sync_skill.py`. Once approved and `ci-gate` passes, resume `066i` to merge Trail `#76` and mark the card `Done`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P10`, `P03c`, 2026-12-17):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `8b0e7b16...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04` + `P01a` + `P03c`, 2026-12-17):** public GitHub repo (`62ae2e74...`, `rebase`-only, live HTTP 200 at <https://bajor.github.io/unpolar-performance/> including first `unpolar` report at <https://bajor.github.io/unpolar-performance/raporty.html>, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05` + `066c`, 2026-12-17):** public GitHub repo (`26fdb87e...`, `rebase`-only, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, hardened `PURE-01`, verified `tag-contract-version` on `main`, Entire mirror + Trails + Merge Gates active) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11)** |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` and generic Apple skills merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, optional `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `P09`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | **iOS Development signing & `group.app.unpolar.shared` ready (2026-12-17):** `UnpolarIOS` + `UnpolarIOSSafariExtension` + `UnpolarIOSUITests` build, sign, install, and run on physical `iPad Air M3`. Still needed before `P17`/`062`/`065`: `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link ([ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018`, `P09` | **Ready (`017a` + `P09`, 2026-12-17):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed, `Swift 6.3.3`, `automationmodetool` enabled without auth, `iPad Air M3` (`iPad15,3`, iPadOS `27.2.1` `24B156`) paired with UI Automation ON |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`30` Done including `066c`):**

1. **`066i`** *(`owner_gate: false`)* — *Pre-push performance-sync verification skill (`verify-performance-sync`) for the inference repository* (`github.com/bajor/unpolar-inference`, card [066i](tasks/066i-inference-performance-sync-skill.md)).
2. **`066k`** *(`owner_gate: false`)* — *Pre-push contract, purity, and envelope verification skill (`verify-inference-contract`) for the inference repository* (`github.com/bajor/unpolar-inference`, card [066k](tasks/066k-inference-contract-verification-skill.md)).
3. **`066l`** *(`owner_gate: false`)* — *Lock simplicity-and-reuse and Apple skills in unpolar-inference* (`github.com/bajor/unpolar-inference`, card [066l](tasks/066l-inference-skills-sync.md)).
4. **`066d`** *(`owner_gate: false`)* — *Architecture-diagram verification skill for the inference repository* (`github.com/bajor/unpolar-inference`, card [066d](tasks/066d-inference-architecture-diagram-skill.md)).
5. **`066g`** *(`owner_gate: false`)* — *Performance report skill for the inference repository* (`github.com/bajor/unpolar-inference`, card [066g](tasks/066g-inference-performance-report-skill.md)).
6. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
7. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
8. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run fresh-session independent reviews with `claude -p` first (no prior implementation context), falling back to Antigravity's built-in models (`claude-opus-5-5-medium`) only if `claude -p` is unavailable or quota-exhausted (never external `codex`).
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
