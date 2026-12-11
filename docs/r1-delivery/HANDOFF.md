# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "M01"
-->

## Current Status

- **State:** `idle` — `M01` is complete and `github.com/bajor/unpolar-architecture` is now the live canonical GitHub orchestrator with fail-fast GitHub Actions CI (`ci-gate`), active GitHub Branch Ruleset (`main-protection`, `#29269934`), and verified GitHub-backed Entire Trails (`--project gh/bajor`, [ADR-0070](../adr/0070-github-hosting-and-github-actions-cicd.md)).
- **Completed R1 implementation cards:** `7` `Done` (`M01`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `001`, `003`), `109` `Planned` (including remaining migration track `M02`–`M06` gating the rest of R1), `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority (Migration Track `M02`–`M06`):** Execute `M02` || `M03` -> `M04` -> `M05` -> `M06` before resuming `P01`, `005`, `017a`, `036a`, and `066c`.

## Last Completed Ticket

- **Ticket:** `M01` — *Migrate `unpolar-architecture` to GitHub with GitHub Actions CI and `gh/bajor` Entire Trails* ([M01](tasks/M01-migrate-architecture-to-github.md))
- **Repository:** `github.com/bajor/unpolar-architecture`
- **Completed at:** `2026-12-11`
- **Merged `main` commit:** `9c08016010848c7e1cd352ad5ac0f2f1d14fe5ae` (linear rebase merge of `r1/M01-github-actions-ci`)
- **Trail / Change:** `https://entire.com/gh/bajor/-/trails/3/changes/unpolar-architecture/1` (PR `https://github.com/bajor/unpolar-architecture/pull/1`)
- **Verification summary:**
  - Created public `github.com/bajor/unpolar-architecture` (`allow_rebase_merge: true`, `allow_merge_commit: false`, `allow_squash_merge: false`, `delete_branch_on_merge: true`), pushed full 309-commit `main` history (`4ecad363...`), switched local `origin` to `https://github.com/bajor/unpolar-architecture.git`, and onboarded `/gh/bajor/unpolar-architecture` in Entire (`Trails` + `Merge Gates`: `base_checks`, `checks`, `findings`, `up_to_date` enabled).
  - Added fail-fast, change-scoped `.github/workflows/ci.yml` (`plan` -> Stage 1 `doctor`/`actionlint`/`links` -> Stage 2 `specs`/`dag` with explicit `next_ticket.py --check`/`r1-walls` -> unconditional `ci-gate`), `.github/actionlint.yaml`, and `model-artifact.example.yml` `SC2016` fix.
  - Configured GitHub Branch Ruleset `main-protection` (`#29269934`) requiring linear history, PR rebase flow, and `ci-gate` (`app_id: 15368`).
  - Independent fresh-session review via `entire trail finding`: 3 findings filed (`01M9J90KVF7JQ278HJTWE3GZRS`, `01M9J9103XRPMQVGAJRZSKSE5N`, `01M9J915AS4WF6C71H70198K6B`), fixed in `1ccb9117...`, verified green across all 8 jobs in CI run `48760504372` (0 warnings), resolved, re-audited `APPROVED`, and merged linearly via `entire trail merge --json` (`9c080160...`; green `main` push run `48760951347`; remote branch auto-deleted — **B3**).
  - Qualified live behavioral gates on GitHub Actions + Entire dry-run: **B1** broken relative link (`run 48761050009` -> `links` named `does-not-exist-m01-probe.md`, Stage 2 skipped fail-fast, `ci-gate` failed, `entire trail merge --dry-run --json` refused merge with `mergeable: false` / `checks: failed`), **B2** DAG inversion (`run 48761872781` -> `next_ticket.py --check` failed `M02 before M01`, `ci-gate` failed, `entire trail merge --dry-run --json` refused merge), and **A1** `actionlint` 0 errors in runs `48760504372`/`48760951347` + skipped on non-spec doc PRs while passing `ci-gate`.

## Unfinished Work

- None on active branches.
- **Preserved reviewed `066c` commit (`77d6064870356d9d0b8f9e62bf7b03bec46af1f9`) in local `../unpolar-inference` (ready for `M05` / `066c`):**
  - Full `066c` Swift 6 `DecisionKit` skeleton (`DecisionContract`, `ModelAdmission`, `BasalRuntime` + `PrivacyInfo.xcprivacy`, `ModelPreparation`, `decisions`, `bench/Sources`), `licenses.yaml`, `skills.lock.json`, `Makefile`, `tools/inference`, `17/17` `@Test` cases, 4/4 seeded deviations, and 4 rounds of fresh-session adversarial review (`APPROVED`, 0 findings) are already committed on `77d60648...`.
  - **Do NOT re-implement from scratch:** `M05` pushes `77d60648...` to new `github.com/bajor/unpolar-inference`, replaces `.buildkite/pipeline.yml` with `.github/workflows/ci.yml` (`bajor/github-workflows@v1.0.0`, `protected-paths` environment, `macos-26`, `ci-gate`), and qualifies unauthenticated HTTPS SwiftPM + native `gh release`; `066c` then verifies `066c-bdd` on GitHub Actions and closes `Done`.

## Blockers

- None (`state: idle`). Note that `M02` and `M03` both carry `owner_gate: true` (creating/renaming external GitHub repositories and onboarding them in Entire).

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Create in `M02` (`owner_gate: true`):** create public repo with portable `HYG-01` scripts (`checks/secrets.sh`, `checks/repo-hygiene.sh`), composite actions, `.github/workflows/hygiene.yml`, release tag `v1.0.0`, and Entire onboarding + Merge Gates |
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

**Migration Sequence (`M02`–`M06`, ADR-0070):**

1. **`M02`** *(first ready in README order)* — *Create `github.com/bajor/github-workflows` shared `HYG-01` checks (`v1.0.0`)* (`github.com/bajor/github-workflows`, `owner_gate: true`, card [M02](tasks/M02-create-github-workflows-repo.md))
2. **`M03`** *(also ready in parallel with `M02`)* — *Rename website repo to `github.com/bajor/unpolar-website` and create empty `github.com/bajor/unpolar`* (`github.com/bajor/unpolar-website` + `github.com/bajor/unpolar`, `owner_gate: true`, card [M03](tasks/M03-rename-website-and-create-product-monorepo.md))
3. After `M03`: **`M04`** (`github.com/bajor/unpolar-performance` link & `refresh-limits` update)
4. After `M02` + `M04`: **`M05`** (`github.com/bajor/unpolar-inference` migration + GitHub Actions CI)
5. After `M02`–`M05`: **`M06`** (decommission Buildkite, `et/unpolar/*`, and `*-releases` mirrors; unlocks `P01`, `005`, `017a`, `036a`, `066c`).

## Repository & Hardware Notes for Next Session

- **Entire GitHub onboarding checklist (learned in `M01`):** The Entire GitHub App on `bajor` already has **All repositories** access. For each newly created/migrated `github.com/bajor/*` repo (`M02`–`M05`, `036a`), the owner still needs to: (1) onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`), and (2) in the Entire web UI for `gh/bajor/<repo>`, enable **Trails** and **Merge Gates** (`checks`, `findings`, `up_to_date`; leave `approvals` off for single-owner merges) so `entire trail merge --dry-run --json` enforces CI checks and findings.
- **GitHub Actions `actions/checkout` SHA:** Pin `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (Node 24 native, zero deprecation warnings) and `env -u GH_TOKEN gh ...` when the ambient `GH_TOKEN` lacks `repo`/`workflow` write scopes.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. After `M03`, `../unpolar` points to `github.com/bajor/unpolar` (product monorepo) and `../unpolar-website` points to `github.com/bajor/unpolar-website` (public website).
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
