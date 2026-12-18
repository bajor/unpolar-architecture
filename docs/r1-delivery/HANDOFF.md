# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-18
active_task: null
active_repo: null
active_branch: null
last_completed: "066k"
-->

## Current Status

- **State:** `idle` — `066k` (*Pre-push contract, purity, and envelope verification skill (`verify-inference-contract`) for the inference repository*, [066k](tasks/066k-inference-contract-verification-skill.md)) is merged on `github.com/bajor/unpolar-inference` `main` (`eb06adb0cfdbbad82e820f756843567ceb482647`).
- **Completed R1 implementation cards:** `32` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `017a`, `018`, `066c`, `066i`, `066k`), `88` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** Pick the next ready R1 card (`066l`, `066d`, `066g`, `015`, or `owner_gate: true` cards `005` / `036a`).

## Last Completed Ticket

- **Ticket:** `066k` — *Pre-push contract, purity, and envelope verification skill (`verify-inference-contract`) for the inference repository* ([066k](tasks/066k-inference-contract-verification-skill.md))
- **Repository:** `github.com/bajor/unpolar-inference`
- **Completed at:** `2026-12-18`
- **Merged `main` commit:** `eb06adb0cfdbbad82e820f756843567ceb482647` (change <https://entire.com/gh/bajor/-/trails/79/changes/unpolar-inference/8>)
- **Trail:** Trail `#79` (<https://entire.com/gh/bajor/-/trails/79>, PR `#8` <https://github.com/bajor/unpolar-inference/pull/8>)
- **Verification summary:**
  - Added `.agents/skills/verify-inference-contract/` (`SKILL.md` with 6 `create-verification-skill` sections, 5 four-H2 `features/*.md`, executable stdlib-only Python 3.9–3.14 `scripts/verify_inference_contract.py` [994 lines, `<= 1000` `SIZE-01`] + `scripts/contract_rules.py` [352 lines] reusing repo-local `tools/lib/{source_checks,git_utils,governance_checks}.py` as single source of truth; supports `doctor`, `contract-version`, `ios-no-metal`, `purity`, `envelope`, `isolation`, `all`, `--base`, `--repo-root`, `--evidence-dir`, and `--self-test`).
  - Enforces `MODEL-08` (`merge-base` vs `origin/main` parity across `HEAD` + working tree, graceful `not-yet-initialized` pre-`066a`), `PERF-08` (iOS Metal-free across `Package.swift`, shell/CMake/JSON/YAML/per-job workflow YAML, `Sources/**` `.metallib`, and `nm` on `HEAD` + WT Mach-O/archive slices), `PURE-01` (pure `DecisionContract` / `ModelAdmission`), `MODEL-03`/`PERF-08` (5-field `PreparationStamp` + `MMAP`/no-repack/no-`mlock`/single-seq `llama_decode` + mandatory `contract/profiles.yaml` keys), and `ADR-0052`/`ADR-0067`/`HYG-01`/`LINT-01` (consumer isolation including `Tests/` imports, `.gguf` in WT/`HEAD`/commit history, R1 HF upload commands/APIs, and inline suppressions + hook bypasses).
  - Hardened shared `tools/lib/source_checks.py`, updated root `AGENTS.md` (and synced `agents/unpolar-inference/AGENTS.md` here), and wired `.githooks/pre-push` to invoke `verify_inference_contract.py all --evidence-dir "$PROOF_BASE/verify-inference-contract-proof"` automatically.
  - Added 18 native behavioral/architecture tests in `tools/tests/test_066k_inference_contract_skill.py` (`@task-066k` B1, B2, A1): `make check` & `.githooks/pre-push` PASS (`86/86` Python 3.14 tests, `18/18` `066k` tests on macOS system `/usr/bin/python3` 3.9.6, `26/26` Swift Testing cases, `ruff` 0 errors, `pyright` 0 errors, live `verify_inference_contract.py all` & `--self-test` PASS [`guardrails=7, errors=0`], both `066k` seeded deviations verified failing on disposable copies).
  - Live GitHub Actions CI: PR run <https://github.com/bajor/unpolar-inference/actions/runs/50220246865> (**success**, including `protected-paths` maintainer approval and `ci-gate`); post-merge `main` push run <https://github.com/bajor/unpolar-inference/actions/runs/50221760505> (**success**, full `check-fast-portable`, `actionlint`, `HYG-01`, `macos-26` `make check-swift`, `ci-gate`, and `tag contract version on main`); 5 rounds of fresh-session independent `claude -p` audits (`22` findings resolved via `entire trail finding`, `0` open), final Round-5 audit **VERDICT: PASS** with zero blocking findings.

## Unfinished Work

- None.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.
- **Post-merge `unpolar-performance` sync note:** `../unpolar-performance` still has pre-existing local edits (`M .agents/skills/refresh-limits/SKILL.md`, `M AGENTS.md`), and `../unpolar-architecture` has pre-existing local edits (`M .agents/skills/implement-next-r1-ticket/SKILL.md`, `M docs/r1-delivery/agent-protocol.md`). Once `../unpolar-performance` is clean, run `refresh-limits` to sync `ADR-0073`, `PERF-R2-01`, and seed `source_commits.unpolar` (`8b0e7b16...`).

## Blockers

- None.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P10`, `P03c`, 2026-12-17):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `8b0e7b16...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04` + `P01a` + `P03c`, 2026-12-17):** public GitHub repo (`62ae2e74...`, `rebase`-only, live HTTP 200 at <https://bajor.github.io/unpolar-performance/> including first `unpolar` report at <https://bajor.github.io/unpolar-performance/raporty.html>, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05` + `066c` + `066i` + `066k`, 2026-12-18):** public GitHub repo (`eb06adb0...`, `rebase`-only, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, hardened `PURE-01`, verified `tag-contract-version` on `main`, pre-push `verify-inference-contract` & `verify-performance-sync` skills active, Entire mirror + Trails + Merge Gates active) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11)** |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` and generic Apple skills merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, optional `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `P09`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | **iOS Development signing & `group.app.unpolar.shared` ready (2026-12-17):** `UnpolarIOS` + `UnpolarIOSSafariExtension` + `UnpolarIOSUITests` build, sign, install, and run on physical `iPad Air M3`. Still needed before `P17`/`062`/`065`: `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link ([ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018`, `P09` | **Ready (`017a` + `P09`, 2026-12-17):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed, `Swift 6.3.3`, `automationmodetool` enabled without auth, `iPad Air M3` (`iPad15,3`, iPadOS `27.2.1` `24B156`) paired with UI Automation ON |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`32` Done including `066k`):**

1. **`066l`** *(`owner_gate: false`)* — *Lock simplicity-and-reuse and Apple skills in unpolar-inference* (`github.com/bajor/unpolar-inference`, card [066l](tasks/066l-inference-skills-sync.md)).
2. **`066d`** *(`owner_gate: false`)* — *Architecture-diagram verification skill for the inference repository* (`github.com/bajor/unpolar-inference`, card [066d](tasks/066d-inference-architecture-diagram-skill.md)).
3. **`066g`** *(`owner_gate: false`)* — *Performance report skill for the inference repository* (`github.com/bajor/unpolar-inference`, card [066g](tasks/066g-inference-performance-report-skill.md)).
4. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
5. **`069p`** *(`owner_gate: true`, newly unlocked by `066k`)* — *Sandboxed macOS XPC / `.appex` Metal residency-set and GPU-signal probe* (`github.com/bajor/unpolar-inference`, card [069p](tasks/069p-macos-appex-metal-probe.md)).
6. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
7. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run fresh-session independent reviews with `claude -p` first (no prior implementation context), falling back to Antigravity's built-in models (`claude-opus-5-5-medium`) only if `claude -p` is unavailable or quota-exhausted (never external `codex`).
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
