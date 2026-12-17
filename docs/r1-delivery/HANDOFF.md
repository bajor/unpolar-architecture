# R1 Session Handoff

<!-- handoff-state
state: blocked
updated_at_utc: 2026-12-17
active_task: "066c"
active_repo: "github.com/bajor/unpolar-inference"
active_branch: "r1/066c-finalize-inference-pipeline"
last_completed: "P10"
-->

## Current Status

- **State:** `blocked` (soft human-approval gate; not `STOP`) — `066c` (*Create the inference repository and its pipeline*, [066c](tasks/066c-inference-repository.md) with inline [066c-bdd](tasks/066c-bdd-inference-repository.md)) is implemented, verified, and published on `github.com/bajor/unpolar-inference` branch `r1/066c-finalize-inference-pipeline` (`f8753447332de564cf21295b71c5a96b99968fda`, Trail `#73` <https://entire.com/gh/bajor/-/trails/73>, change <https://entire.com/gh/bajor/-/trails/73/changes/unpolar-inference/6>), awaiting maintainer `bajor` approval on GitHub Environment `protected-paths` for CI run <https://github.com/bajor/unpolar-inference/actions/runs/50146734678>.
- **Completed R1 implementation cards:** `29` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `017a`, `018`), `91` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** Owner approves `protected-paths` deployment on <https://github.com/bajor/unpolar-inference/actions/runs/50146734678>; next session then merges `unpolar-inference/6`, verifies `tag-contract-version` runs `success` on `main`, and marks `066c` `Done` (or an operator may explicitly override with an independent ready card such as `--id 015`).

## Last Completed Ticket

- **Ticket:** `P10` — *Add UX verification for each app* ([P10](tasks/P10-per-app-ux-verification.md), inline [P10-bdd](tasks/P10-bdd-per-app-ux-verification.md))
- **Repository:** `github.com/bajor/unpolar`
- **Completed at:** `2026-12-17`
- **Merged `main` commit:** `8b0e7b16faae292079a643a4f463a02f934f284a` (change <https://entire.com/gh/bajor/-/trails/70/changes/unpolar/17>)
- **Trail:** Trail `#70` (<https://entire.com/gh/bajor/-/trails/70>)
- **Verification summary:**
  - Generated per-app Apple UX verification skills following `create-verification-skill` structure at `platform/apple/ios/.agents/skills/ios-app-ux/` (Simulator + physical `iPad Air M3` `devicectl` route) and `platform/apple/macos/.agents/skills/macos-app-ux/` (macOS route), with per-app `UX-DECISIONS.md` and `.claude/skills -> ../.agents/skills` discovery links (`GEN-01`).
  - Registered both skills in `verification_skills` (`tools/repo/protected-paths.yaml`, `SKL-02`), added separate entries in `AGENTS.md` and `docs/agents-rules-catalog.yaml`, and scoped `tools/repo/agents_catalog.py` installed-skill scanning to registered module paths.
  - Implemented modular UX verification engine (`tools/repo/ux_runtime.py`, `tools/repo/ux_parser.py`, `tools/repo/ux_verify.py` — each < 900 lines) enforcing native-first controls with exact `(screen, element)` `UX-DECISIONS.md` matching, VoiceOver/keyboard focus preservation, visible labeled control discoverability across all hidden modifiers, single shared app+Safari extension interaction parity, platform conventions & usable defaults, R1 inference-only screen presence (`not_present` for unbuilt screens, zero R2 scope per `ADR-0055`/`ADR-0071`), privacy-safe sanitization, and canonical UUID-free XCUITest attachment export.
  - Added `UnpolarIOSUXAccessibilityTests.swift` and `UnpolarMacOSUXAccessibilityTests.swift` (XcodeGen synced), `Makefile` target `check-ux-reports` (running iOS & macOS independently), pinned `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` (`v7.0.2`) in `.github/workflows/ci.yml`, shared `DerivedData` between `check-apple` and `check-ux-reports`, and `-skip-testing` for `@device` XCTMetric benchmarks during Simulator/macOS `check-apple`.
  - Added native behavioral and regression suites `tools/repo/tests/test_p10_per_app_ux_verification.py` and `tools/repo/tests/test_p10_ux_scanner_regressions.py` covering `A1`, `A2`, `B1`–`B5`, all 3 seeded deviations, and scanner/sanitizer edge cases (8/8 OK; `ruff` 0 errors; `pyright` 0 errors/warnings).
  - Local full `pre-push` `make check` on exact pushed commit `4b9bccfeef0d23ca50e472265fba5776f8722564`: `TEST-01: 196/196`, `CHG-01: OK`, `BDD-01: OK (discovered=220, selected=196)`, `HYG-01: 0 leaks`, `ACTIONLINT OK`, `APPLE-01: OK`; local `make check-ux-reports` passed in 17.3s (`ios`: 7 pass / 0 fail / 7 `not_present` with live Simulator capture; `macos`: 6 pass / 0 fail / 7 `not_present`); `verify-r1-boundaries`: `PASS`; `verify-performance-sync --branch-safe`: `PASS`.
  - Live GitHub Actions CI (`unpolar/17`): <https://github.com/bajor/unpolar/actions/runs/50121498614> (**success**, all required jobs green including hosted `macos-26` `make check-apple`, `make check-ux-reports` with live Simulator + macOS XCUITest captures, `ux-verification-reports` artifact upload, `policy-gate`, `policy-approval`, `BDD-01`, `CHG-01`, `HYG-01`, `ACTIONLINT`, and `ci-gate`); fresh-session `claude -p` discovery + final independent reviews **VERDICT: PASS**; all 5 Round 1 findings resolved.
  - Note on physical route: physical `iPad Air M3` (`iPad15,3`) build, sign, install, and `devicectl` launch of `app.unpolar.ios` succeeded while `UnpolarIOSUITests-Runner` timed out enabling iPadOS UI Automation (`Timed out while enabling automation mode`); live iOS Simulator and macOS XCUITest captures both passed in hosted `macos-26` CI.

## Unfinished Work

- **Active blocked ticket (`066c` — `github.com/bajor/unpolar-inference`, branch `r1/066c-finalize-inference-pipeline`, HEAD `f8753447332de564cf21295b71c5a96b99968fda`):**
  - **Completed on branch & Trail `#73` (`unpolar-inference/6`):**
    - Fixed `tag-contract-version` skip bug in `.github/workflows/ci.yml` (`if: ${{ !cancelled() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}`) and added single-aspect B5 Swift Testing `@Test` coverage with shared `RepositoryFixture.parseWorkflowJobBlocks()`.
    - Hardened `PURE-01` in `tools/lib/source_checks.py` (single authoritative home; removed duplicate `pure_core_*` SwiftLint rules): strict per-target import allowlist (`DecisionContract` empty; `ModelAdmission` `DecisionContract` only), Swift 6.2-aware fail-closed lexer (comments, raw/multiline strings, nested interpolations, `#/.../#` extended regex escapes, SE-0451 backticked identifiers, newline/EOF unclosed fail-closed, bare `/.../` regex ban preserving division/operator `/`), word-boundary `IMPURE_API_PATTERNS`, and `dump-package` checks for pure dependencies and empty `settings`.
    - Local `make check` & `pre-push`: PASS (`check-fast-portable`, Python `unittest` `14/14 OK`, `check-hygiene`, `swift-format` 0 violations, `swiftlint` 0 violations, `swift build -warnings-as-errors`, `swift test -warnings-as-errors` `26/26` Swift Testing cases PASS); `make check-skills` PASS; `ruff check tools` 0 errors; `pyright tools` 0 errors/warnings.
    - All 4 `066c-bdd` seeded deviations verified failing on disposable copies; unauthenticated public HTTPS SwiftPM resolution (`swift package resolve` + `xcodebuild -scheme ConsumerCheck -resolvePackageDependencies`) verified (`ADR-0070` / `M06` retired `entire://`); ephemeral native `gh release` round-trip verified.
    - Exact-HEAD GitHub Actions CI run <https://github.com/bajor/unpolar-inference/actions/runs/50146734678>: all 6 automated jobs **success** (`plan affected checks`, `policy gate (POL-01 SKL-02)`, `actionlint`, `HYG-01`, `make check-fast-portable`, `make check-swift` on `macos-26`).
    - Fresh-session independent `claude -p` audit on exact HEAD `f8753447332de564cf21295b71c5a96b99968fda`: **`VERDICT: PASS`**; all findings on `unpolar-inference/6` resolved (`0` open findings).
  - **Remaining after owner approves `protected-paths`:**
    1. Confirm `ci-gate` completes with `success` on run <https://github.com/bajor/unpolar-inference/actions/runs/50146734678>.
    2. Run `entire trail merge --dry-run --json` then `entire trail merge --json` (omit `--delete-branch`) in `../unpolar-inference`, then `git checkout main && git pull --ff-only`.
    3. Watch the resulting `main` push GitHub Actions run to verify `tag-contract-version` completes with `success` (not `skipped`).
    4. Mark [066c](tasks/066c-inference-repository.md) `status: Done` with `completed_at`, `completed_commit`, `completed_ref`, and return this `HANDOFF.md` to `state: idle`.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.
- **Post-merge `unpolar-performance` sync note:** `../unpolar-performance` still has pre-existing local edits (`M .agents/skills/refresh-limits/SKILL.md`, `M AGENTS.md`), and `../unpolar-architecture` has pre-existing local edits (`M .agents/skills/implement-next-r1-ticket/SKILL.md`, `M docs/r1-delivery/agent-protocol.md`). Once `../unpolar-performance` is clean, run `refresh-limits` to sync `ADR-0073`, `PERF-R2-01`, and seed `source_commits.unpolar` (`8b0e7b16...`).

## Blockers

- **`066c` awaiting GitHub Environment `protected-paths` maintainer approval (`POL-01` / `SKL-02`):**
  - **Repository / Branch / Commit:** `github.com/bajor/unpolar-inference` / `r1/066c-finalize-inference-pipeline` / `f8753447332de564cf21295b71c5a96b99968fda`.
  - **Trail / Change:** Trail `#73` (<https://entire.com/gh/bajor/-/trails/73>), change `unpolar-inference/6` (<https://entire.com/gh/bajor/-/trails/73/changes/unpolar-inference/6>) — `conflictStatus: clean`, `0` open findings, `entire trail merge --dry-run --json` blocked solely on pending `checks`.
  - **CI Run requiring human approval:** <https://github.com/bajor/unpolar-inference/actions/runs/50146734678> (`maintainer approval for protected paths (POL-01 SKL-02)` is `waiting` for reviewer `bajor` because `.github/workflows/ci.yml`, `.swiftlint.yml`, and `tools/lib/source_checks.py` are protected paths).
  - **Required owner action:** Review and approve the `protected-paths` deployment on run `50146734678`, then run a fresh session to merge `unpolar-inference/6`, verify `tag-contract-version` on `main`, and mark `066c` `Done`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P10`, `P03c`, 2026-12-17):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `8b0e7b16...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active) |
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

**Unlocked R1 Backlog (`29` Done including `P10`):**

1. **`066c`** *(first ready + longest critical path, `owner_gate: false`)* — *Create the inference repository and its pipeline* (`github.com/bajor/unpolar-inference`, card [066c](tasks/066c-inference-repository.md)).
2. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
3. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
4. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run fresh-session independent reviews with `claude -p` first (no prior implementation context), falling back to Antigravity's built-in models (`claude-opus-5-5-medium`) only if `claude -p` is unavailable or quota-exhausted (never external `codex`).
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
