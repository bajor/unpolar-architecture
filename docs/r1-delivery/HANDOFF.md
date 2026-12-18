# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-18
active_task: null
active_repo: null
active_branch: null
last_completed: "036a"
-->

## Current Status

- **State:** `idle` — `036a` (*Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI*, [036a](tasks/036a-sites-repository.md)) is merged on `github.com/bajor/unpolar-sites` `main` (`a206834074e822920935b5f7c82680277621e5d9`).
- **Completed R1 implementation cards:** `37` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `015`, `017a`, `018`, `036a`, `066c`, `066d`, `066g`, `066i`, `066k`, `066l`), `83` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** `036a` unlocked 4 non-`owner_gate` cards in `github.com/bajor/unpolar-sites` (`036b`, `036d`, `036e`, `036f`), while `005` and `069p` remain ready on the critical path with `owner_gate: true`.

## Last Completed Ticket

- **Ticket:** `036a` — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* ([036a](tasks/036a-sites-repository.md), inline spec [036a-bdd](tasks/036a-bdd-sites-repository.md), Linear `UNP-140`)
- **Repository:** `github.com/bajor/unpolar-sites`
- **Completed at:** `2026-12-18`
- **Merged `main` commit:** `a206834074e822920935b5f7c82680277621e5d9` (Trail `#95` <https://entire.com/gh/bajor/-/trails/95/changes/unpolar-sites/1>, PR `#1` <https://github.com/bajor/unpolar-sites/pull/1> [`ef300987...`, CI run <https://github.com/bajor/unpolar-sites/actions/runs/50293637003> **9/9 success**]; follow-up `main` CI env-isolation fix Trail `#96` <https://entire.com/gh/bajor/-/trails/96/changes/unpolar-sites/2>, PR `#2` <https://github.com/bajor/unpolar-sites/pull/2>, green `main` CI run <https://github.com/bajor/unpolar-sites/actions/runs/50299084179> **success**)
- **Verification summary:**
  - Created public Apache-2.0 repository `github.com/bajor/unpolar-sites` (`allow_rebase_merge: true`, `delete_branch_on_merge: true`, Environment `protected-paths` with required reviewer `bajor`, Branch Ruleset `#29900521` requiring `ci-gate` + linear history, Entire mirror on `aws-eu-central-1.entire.io` with Trails + Merge Gates enabled).
  - Delivered root `AGENTS.md` (matching `agents/unpolar-sites/AGENTS.md`) & `CLAUDE.md`, strict pnpm TypeScript workspace (`strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`), ESLint `strictTypeChecked` (`noInlineConfig: true`, `@typescript-eslint/ban-ts-comment`), Prettier (`FMT-01`), Vitest (`BDD-01`), `fast-check` (`PROP-01`), untracked `.git/hooks/{pre-commit,pre-push}` wrappers (`core.hooksPath` unset), `Makefile`, `licenses.yaml` (`LIC-01`), and `skills.lock.json` locking the initial 7 generic skills from `github.com/bajor/skills` `main` (`5649496095ee393fa3290ceab3e774edd319df10`; `simplicity-and-reuse` deferred to `036f`) with `.claude/skills -> ../.agents/skills`.
  - Delivered `packages/contract/` (`@unpolar/sites-contract`, `packages/contract/VERSION = 1`, `CONTRACT_VERSION = 1`, `EXTRACTION_BOUNDS = { maxChars: 1200, maxUtf8Bytes: 2400 }`, `boundExtractedText`, `SitePlugin` with `EmptyText` vs `Degraded`, `packages/contract/schema/plugin.schema.json`), `tools/sites/` Stage-`S` enforcement (`SITE-01`, `PURE-01`, `DEP-01`, `LINT-01`, `SIZE-01`, `SKL-01`, `SKL-02`, `LIC-01`, `OSS-01`, `HYG-01` via SHA-pinned `bajor/github-workflows@v1.0.0`, `POL-01`, `PKG-01`, `REL-02`), fail-fast diff-scoped `.github/workflows/ci.yml` on `ubuntu-latest`, and 9 native Vitest `@task-036a` tests (`B1`–`B5`, `A1`–`A3`, `PROP-01`/`BUDGET-04`) plus 6 Python unit tests.
  - All local gates passed on final commit (`make check`, `make check-skills --verify-source`, `ruff check --ignore-noqa tools/` 0 errors, all 3 `036a-bdd` seeded deviations + `ESLint noInlineConfig` + `HYG-01` `.gguf` verified failing), Round 1 pre-push subagent review caught 4 blocking + 6 non-blocking items (all fixed), Round 2 pre-push subagent review returned `VERDICT: PASS` (0 blocking findings), and owner-authorized `gh pr merge 1 --rebase` landed after `ci-gate` + `protected-paths` passed (Entire's `findings` gate showed 0 open findings but remained `pending` for the pre-Trails PR).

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
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Done (`036a`, 2026-12-18):** public Apache-2.0 repo (`a2068340...`, `rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29900521` requiring `ci-gate` + linear history, `@unpolar/sites-contract` `VERSION = 1`, `plugin.json` `SITE-01` validator, green Stage-`S` CI on `ubuntu-latest` `main`, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`/`P03`/`066l`:** `simplicity-and-reuse` and generic Apple skills merged on `main` and locked in `unpolar` and `unpolar-inference`; `036f` locks `simplicity-and-reuse` in `unpolar-sites` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, optional `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `P09`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | **iOS Development signing & `group.app.unpolar.shared` ready (2026-12-17):** `UnpolarIOS` + `UnpolarIOSSafariExtension` + `UnpolarIOSUITests` build, sign, install, and run on physical `iPad Air M3`. Still needed before `P17`/`062`/`065`: `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link ([ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018`, `P09` | **Ready (`017a` + `P09`, 2026-12-17):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed, `Swift 6.3.3`, `automationmodetool` enabled without auth, `iPad Air M3` (`iPad15,3`, iPadOS `27.2.1` `24B156`) paired with UI Automation ON |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`37` Done including `036a`; `4` non-`owner_gate` cards ready in `unpolar-sites` plus `2` `owner_gate` critical-path cards):**

1. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
2. **`069p`** *(`owner_gate: true`)* — *Sandboxed macOS XPC / `.appex` Metal residency-set and GPU-signal probe* (`github.com/bajor/unpolar-inference`, card [069p](tasks/069p-macos-appex-metal-probe.md)).
3. **`036d`** — *Pre-push performance-sync verification skill (`verify-performance-sync`) for the sites repository* (`github.com/bajor/unpolar-sites`, card [036d](tasks/036d-sites-performance-sync-skill.md)).
4. **`036e`** — *Pre-push contract, manifest, purity, and R1-scope verification skill (`verify-sites-contract`) for the sites repository* (`github.com/bajor/unpolar-sites`, card [036e](tasks/036e-sites-contract-verification-skill.md)).
5. **`036f`** — *Lock simplicity-and-reuse skill in unpolar-sites* (`github.com/bajor/unpolar-sites`, card [036f](tasks/036f-sites-skills-sync.md)).
6. **`036b`** — *Architecture-diagram verification skill for the sites repository* (`github.com/bajor/unpolar-sites`, card [036b](tasks/036b-sites-architecture-diagram-skill.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `066g`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run the independent review before every push in a fresh subagent (no prior implementation context); no review after a push, and never external `claude -p`, `agy -p` or `codex`. A red CI is fixed locally, the fix is reviewed, then pushed.
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** All active R1 `github.com/bajor/*` repositories (`unpolar-architecture`, `github-workflows`, `unpolar-website`, `unpolar`, `unpolar-performance`, `unpolar-inference`, `unpolar-sites`) now have Entire mirrors (`aws-eu-central-1.entire.io`), Trails, and Merge Gates (`checks`, `findings`, `up_to_date`) active.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-sites`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
