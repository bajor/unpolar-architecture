# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "M02"
-->

## Current Status

- **State:** `idle` — `M02` is complete and `github.com/bajor/github-workflows` release `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) is published on green `main` with portable `HYG-01` scripts (`--staged`, `--base <ref>`, full `HEAD`/history), composite actions, reusable `.github/workflows/hygiene.yml`, active Branch Ruleset `main-protection` (`#29274493`), and GitHub-backed Entire Trails (`--project gh/bajor`, [ADR-0070](../adr/0070-github-hosting-and-github-actions-cicd.md)).
- **Completed R1 implementation cards:** `8` `Done` (`M01`, `M02`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `001`, `003`), `108` `Planned` (including remaining migration track `M03`–`M06` gating the rest of R1), `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority (Migration Track `M03`–`M06`):** Execute `M03` -> `M04` -> `M05` -> `M06` before resuming `P01`, `005`, `017a`, `036a`, and `066c`.

## Last Completed Ticket

- **Ticket:** `M02` — *Create `github.com/bajor/github-workflows` shared `HYG-01` checks (`v1.0.0`)* ([M02](tasks/M02-create-github-workflows-repo.md))
- **Repository:** `github.com/bajor/github-workflows` (extended existing shared public repository non-invasively per owner approval, preserving existing workflows and Python integration tests)
- **Completed at:** `2026-12-11`
- **Release tag `v1.0.0` (annotated) & merged `main` commit:** `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` (GitHub Release <https://github.com/bajor/github-workflows/releases/tag/v1.0.0>; composite actions pinned to immutable Part 1 `main` commit `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`)
- **Trail / Changes:** Trail `#7` (<https://entire.com/gh/bajor/-/trails/7>):
  - Part 1 (`[1/2]`): <https://entire.com/gh/bajor/-/trails/7/changes/github-workflows/1> (PR <https://github.com/bajor/github-workflows/pull/11>, merged linearly as `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`)
  - Part 2 (`[2/2]`): <https://entire.com/gh/bajor/-/trails/7/changes/github-workflows/2> (PR <https://github.com/bajor/github-workflows/pull/12>, merged linearly as `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`)
- **Verification summary:**
  - Configured `github.com/bajor/github-workflows` to `allow_rebase_merge: true`, `allow_merge_commit: false`, `allow_squash_merge: false`, `delete_branch_on_merge: true`; onboarded Entire mirror `/gh/bajor/github-workflows` on `aws-eu-central-1.entire.io` (`Trails` + `Merge Gates` active), configured local `entire enable` (`push_sessions: false`), and activated Branch Ruleset `main-protection` (`#29274493`, linear history, rebase-only, required `ci-gate`).
  - Added Apache-2.0 `LICENSE`, `AGENTS.md`, `CLAUDE.md`, `lib/install-release.sh` (SHA-256-verified cached `gitleaks` under `${XDG_CACHE_HOME:-$HOME/.cache}/unpolar-ci-checks/`), `checks/secrets.sh` and `checks/repo-hygiene.sh` (`--staged`, `--base <ref>`, and full `HEAD`/history modes), composite actions `.github/actions/secrets/action.yml` and `.github/actions/repo-hygiene/action.yml`, reusable `.github/workflows/hygiene.yml` (pinned to immutable `main` SHA `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`), and fail-fast `.github/workflows/ci.yml` with unconditional `ci-gate`.
  - Quoted `$GITHUB_ENV` redirects in existing `.github/workflows/secret-scanning.yml` so SHA-256-verified `actionlint 1.7.12` passes with 0 errors/warnings across every workflow in the repository.
  - Independent fresh-session review on Part 1 filed 2 findings (`01M9JCSN2XHW73JFVG50DY0PHK`: pass `--verbose --no-color` to `gitleaks` so non-TTY CI always prints offending file and commit SHA while keeping secrets `REDACTED`; `01M9JCSQFAZ1VXW0C11S9PPKW9`: add Bash 3.2-safe assertion helpers in `tests/helpers.bash`), both fixed in `e0c7e2c5...`, verified locally (`26/26` BATS `B1`–`B4`/`A1`, `shellcheck`, `actionlint`, both seeded deviations failing `B1` and `B2` as specified) and in CI (`run 48770966165`), resolved, re-audited `APPROVED`, and merged linearly.
  - Independent fresh-session review on Part 2 (`APPROVED`, 0 findings) and live CI (`run 48771492969`, including live `self-check reusable hygiene workflow (HYG-01)`) passed; merged linearly via `entire trail merge --json`, verified green `main` CI (`run 48771776882`, all 6 jobs + `ci-gate`), and promoted `v1.0.0` to an annotated tag (`git cat-file -t refs/tags/v1.0.0` -> `tag`) on `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`.

## Unfinished Work

- None on active branches.
- **Preserved reviewed `066c` commit (`77d6064870356d9d0b8f9e62bf7b03bec46af1f9`) in local `../unpolar-inference` (ready for `M05` / `066c`):**
  - Full `066c` Swift 6 `DecisionKit` skeleton (`DecisionContract`, `ModelAdmission`, `BasalRuntime` + `PrivacyInfo.xcprivacy`, `ModelPreparation`, `decisions`, `bench/Sources`), `licenses.yaml`, `skills.lock.json`, `Makefile`, `tools/inference`, `17/17` `@Test` cases, 4/4 seeded deviations, and 4 rounds of fresh-session adversarial review (`APPROVED`, 0 findings) are already committed on `77d60648...`.
  - **Do NOT re-implement from scratch:** `M05` pushes `77d60648...` to new `github.com/bajor/unpolar-inference`, replaces `.buildkite/pipeline.yml` with `.github/workflows/ci.yml` (`bajor/github-workflows@v1.0.0` / `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`, `protected-paths` environment, `macos-26`, `ci-gate`), and qualifies unauthenticated HTTPS SwiftPM + native `gh release`; `066c` then verifies `066c-bdd` on GitHub Actions and closes `Done`.

## Blockers

- None (`state: idle`). Note that `M03` carries `owner_gate: true` (renaming existing `github.com/bajor/unpolar` -> `github.com/bajor/unpolar-website`, creating empty `github.com/bajor/unpolar`, and onboarding both in Entire).

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `061b`–`061d`, `062`, `065` | **Rename & create in `M03` (`owner_gate: true`):** rename existing website repo `github.com/bajor/unpolar` -> `github.com/bajor/unpolar-website` (GitHub Pages at <https://bajor.github.io/unpolar-website/>, preserve local `demo-select-answers-to-see` branch), then create empty public product monorepo `github.com/bajor/unpolar` (`rebase`-only + `protected-paths` environment) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Ready:** public repo exists (`../unpolar-performance`); `M04` updates architecture links from `entire.com/et/unpolar/...` to `github.com/bajor/unpolar-architecture/blob/main/...` and enables `entire` |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Create in `M05` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment), push reviewed `77d60648...`, replace `.buildkite/` with `.github/workflows/ci.yml` (`github-workflows@v1.0.0` / `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`), publish native GitHub Releases via `GITHUB_TOKEN` |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Decommission in `M06` (`owner_gate: true`):** archive/delete `bajor/unpolar-inference-releases`, `bajor/unpolar-site-releases`, Buildkite pipelines (`bajor/unpolar`, `bajor/unpolar-inference`), `et/unpolar/*` git origins, and empty `../unpolar-app` |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` (`f5e4018a...`, PR #11) and generic Apple skills (`5dfc34ff...`, PR #13) merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `018`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | `Apple Development` cert + configured `<TeamID>` + paired `iPad Air M3` (USB or LAN) ready; register `app.unpolar.*` App IDs, App Groups, `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link (`065`, [ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) before `018`/`P17`/`062`/`065` |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `066c`, `010`, `017`, `018` | **Ready:** `apple-dev check` passes on external APFS volume, `Xcode 26.6`, `Swift 6.3.3`, `xcrun swift-format 6.3.0`, `swiftlint 0.65.1`, `ruff 0.17.6`, `ninja 1.13.2`, `xcodegen`, `cmake`, `node v25.8.2`, `pnpm 11.9.0`, `uv 0.11.7`, `pyright 1.1.414` |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Migration Sequence (`M03`–`M06`, ADR-0070):**

1. **`M03`** *(next ready in README order)* — *Rename website repo to `github.com/bajor/unpolar-website` and create empty `github.com/bajor/unpolar`* (`github.com/bajor/unpolar-website` + `github.com/bajor/unpolar`, `owner_gate: true`, card [M03](tasks/M03-rename-website-and-create-product-monorepo.md))
2. After `M03`: **`M04`** (`github.com/bajor/unpolar-performance` link & `refresh-limits` update)
3. After `M04`: **`M05`** (`github.com/bajor/unpolar-inference` migration + GitHub Actions CI pinning `bajor/github-workflows@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` / `v1.0.0`)
4. After `M03`–`M05`: **`M06`** (decommission Buildkite, `et/unpolar/*`, and `*-releases` mirrors; unlocks `P01`, `005`, `017a`, `036a`, `066c`).

## Repository & Hardware Notes for Next Session

- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to commit `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` (with `.github/workflows/hygiene.yml` pinning composite actions to `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`). Downstream workflows in `M05`, `P01`, `011`, and `036a` should pin `bajor/github-workflows/.github/workflows/hygiene.yml@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1 # v1.0.0`.
- **Entire GitHub onboarding checklist (learned in `M01`/`M02`):** The Entire GitHub App on `bajor` already has **All repositories** access. For each newly created/migrated `github.com/bajor/*` repo (`M03`–`M05`, `036a`), the owner still needs to: (1) onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`), and (2) in the Entire web UI for `gh/bajor/<repo>`, enable **Trails** and **Merge Gates** (`checks`, `findings`, `up_to_date`; leave `approvals` off for single-owner merges) so `entire trail merge --dry-run --json` enforces CI checks and findings.
- **GitHub Actions `actions/checkout` SHA:** Pin `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (Node 24 native, zero deprecation warnings) and `env -u GH_TOKEN gh ...` when the ambient `GH_TOKEN` lacks `repo`/`workflow` write scopes.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. After `M03`, `../unpolar` points to `github.com/bajor/unpolar` (product monorepo) and `../unpolar-website` points to `github.com/bajor/unpolar-website` (public website).
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
