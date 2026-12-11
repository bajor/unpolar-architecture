# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "P01a"
-->

## Current Status

- **State:** `idle` — Buildkite blocker on `066c` superseded by **[ADR-0070](../adr/0070-github-hosting-and-github-actions-cicd.md)** (2026-12-11 UTC). All project repositories are moving to canonical GitHub hosting (`github.com/bajor/*`) with GitHub Actions CI/CD, native GitHub Releases consolidated directly into `unpolar-inference` and `unpolar-sites` (zero Buildkite, zero `*-releases` mirror repos), website moved to `github.com/bajor/unpolar-website`, and daily development continuing on GitHub-backed Entire Trails (`--project gh/bajor`).
- **Completed R1 implementation cards:** `6` `Done` (`P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `001`, `003`), `110` `Planned` (including new migration track `M01`–`M06` gating the rest of R1), `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority (Migration Track `M01`–`M06`):** Execute `M01` -> (`M02` || `M03` -> `M04`) -> `M05` -> `M06` before resuming `P01`, `005`, `017a`, `036a`, and `066c`.

## Last Completed Ticket

- **Ticket:** `P01a` — *Let unpolar-performance hold each repository's performance reports* ([P01a](tasks/P01a-performance-reports-for-every-repository.md), inline spec [P01a-bdd](tasks/P01a-bdd-performance-reports-for-every-repository.md))
- **Repository:** `github.com/bajor/unpolar-performance`
- **Completed at:** `2026-12-11`
- **Merged `main` commit:** `059cc75a4920b9d6f13cb5ff56ce84fcdcc8d1d7`
- **PR:** `https://github.com/bajor/unpolar-performance/pull/2` (rebased and merged via `gh pr merge --rebase --delete-branch`)
- **Verification summary:** Delivered authoritative `reports/README.md`, zero-dependency stdlib Python helpers, `scripts/check_reports.py`, chart linking for `raporty.html`, optional `source_commits` map in `data/meta.json`, and native `@task-P01a @agent` tests; all `make check`, `pytest`, `ruff`, `pyright`, GitHub Actions CI, 7/7 seeded deviations, and two rounds of independent code review passed.

## Preserved Partial Work Ready for Migration (`M05` / `066c`)

- **Preserved reviewed `066c` commit (`77d6064870356d9d0b8f9e62bf7b03bec46af1f9`) in local `../unpolar-inference`:**
  - Full `066c` Swift 6 `DecisionKit` skeleton (`DecisionContract`, `ModelAdmission`, `BasalRuntime` + `PrivacyInfo.xcprivacy`, `ModelPreparation`, `decisions`, `bench/Sources`), `licenses.yaml`, `skills.lock.json`, `Makefile`, `tools/inference`, `17/17` `@Test` cases, 4/4 seeded deviations, and 4 rounds of fresh-session adversarial review (`APPROVED`, 0 findings) are already committed on `77d60648...`.
  - **Do NOT re-implement from scratch:** `M05` pushes `77d60648...` to new `github.com/bajor/unpolar-inference`, replaces `.buildkite/pipeline.yml` with `.github/workflows/ci.yml` (`bajor/github-workflows@v1.0.0`, `protected-paths` environment, `macos-26`, `ci-gate`), and qualifies unauthenticated HTTPS SwiftPM + native `gh release`; `066c` then verifies `066c-bdd` on GitHub Actions and closes `Done`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Create in `M01` (`owner_gate: true`):** create public repo (`rebase`-only, `delete_branch_on_merge: true`), push full `main` history, add `.github/workflows/ci.yml`, configure Branch Ruleset requiring `ci-gate`, switch local `origin` |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Create in `M02` (`owner_gate: true`):** create public repo with portable `HYG-01` scripts (`checks/secrets.sh`, `checks/repo-hygiene.sh`), composite actions, `.github/workflows/hygiene.yml`, and release tag `v1.0.0` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `061b`–`061d`, `062`, `065` | **Rename & create in `M03` (`owner_gate: true`):** rename existing website repo `github.com/bajor/unpolar` -> `github.com/bajor/unpolar-website` (GitHub Pages at <https://bajor.github.io/unpolar-website/>, preserve local `demo-select-answers-to-see` branch), then create empty public product monorepo `github.com/bajor/unpolar` (`rebase`-only + `protected-paths` environment) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Ready:** public repo exists (`../unpolar-performance`); `M04` updates architecture links from `entire.com/et/unpolar/...` to `github.com/bajor/unpolar-architecture/blob/main/...` and enables `entire` |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Create in `M05` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment), push reviewed `77d60648...`, replace `.buildkite/` with `.github/workflows/ci.yml`, publish native GitHub Releases via `GITHUB_TOKEN` |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Decommission in `M06` (`owner_gate: true`):** archive/delete `bajor/unpolar-inference-releases`, `bajor/unpolar-site-releases`, Buildkite pipelines (`bajor/unpolar`, `bajor/unpolar-inference`), `et/unpolar/*` git origins, and empty `../unpolar-app` |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` (`f5e4018a...`, PR #11) and generic Apple skills (`5dfc34ff...`, PR #13) merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `018`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | `Apple Development` cert + configured `<TeamID>` + paired `iPad Air M3` (USB or LAN) ready; register `app.unpolar.*` App IDs, App Groups, `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link (`065`, [ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) before `018`/`P17`/`062`/`065` |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `066c`, `010`, `017`, `018` | **Ready:** `apple-dev check` passes on external APFS volume, `Xcode 26.6`, `Swift 6.3.3`, `xcrun swift-format 6.3.0`, `swiftlint 0.65.1`, `ruff 0.17.6`, `ninja 1.13.2`, `xcodegen`, `cmake`, `node v25.8.2`, `pnpm 11.9.0`, `uv 0.11.7`, `pyright 1.1.414` |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Migration Sequence First (ADR-0070):**

1. **`M01`** — *Migrate `unpolar-architecture` to GitHub with GitHub Actions CI and `gh/bajor` Entire Trails* (`github.com/bajor/unpolar-architecture`, `owner_gate: true`, card [M01](tasks/M01-migrate-architecture-to-github.md))
2. After `M01`: **`M02`** (`github.com/bajor/github-workflows`) and **`M03`** (`github.com/bajor/unpolar-website` + empty `github.com/bajor/unpolar`)
3. After `M03`: **`M04`** (`github.com/bajor/unpolar-performance` link & `refresh-limits` update)
4. After `M02` + `M04`: **`M05`** (`github.com/bajor/unpolar-inference` migration + GitHub Actions CI)
5. After `M02`–`M05`: **`M06`** (decommission Buildkite, `et/unpolar/*`, and `*-releases` mirrors; unlocks `P01`, `005`, `017a`, `036a`, `066c`).

## Repository & Hardware Notes for Next Session

- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. After `M03`, `../unpolar` points to `github.com/bajor/unpolar` (product monorepo) and `../unpolar-website` points to `github.com/bajor/unpolar-website` (public website).
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
