# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "M03"
-->

## Current Status

- **State:** `idle` — `M03` is complete: the project website repository is renamed to `github.com/bajor/unpolar-website` (`60bfde1424db35d5e7af08a80db9273b6deeef91`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, Entire Trails + Merge Gates active, local checkout at `../unpolar-website` preserving `demo-select-answers-to-see`), and the empty public product monorepo `github.com/bajor/unpolar` is provisioned (`rebase`-only, `delete_branch_on_merge: true`, GitHub Environment `protected-paths` with required reviewer `bajor`, local clone at `../unpolar`) ready for `P01` ([ADR-0070](../adr/0070-github-hosting-and-github-actions-cicd.md)).
- **Completed R1 implementation cards:** `9` `Done` (`M01`, `M02`, `M03`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `001`, `003`), `107` `Planned` (including remaining migration track `M04`–`M06` gating the rest of R1), `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority (Migration Track `M04`–`M06`):** Execute `M04` -> `M05` -> `M06` before resuming `P01`, `005`, `017a`, `036a`, and `066c`.

## Last Completed Ticket

- **Ticket:** `M03` — *Rename website repo to `github.com/bajor/unpolar-website` and create empty `github.com/bajor/unpolar`* ([M03](tasks/M03-rename-website-and-create-product-monorepo.md))
- **Repositories:** `github.com/bajor/unpolar-website` (renamed from `github.com/bajor/unpolar`) + `github.com/bajor/unpolar` (new empty public product monorepo)
- **Completed at:** `2026-12-11`
- **Merged `main` commit (`github.com/bajor/unpolar-website`):** `60bfde1424db35d5e7af08a80db9273b6deeef91`
- **Trail / Change:** Trail `#9` (<https://entire.com/gh/bajor/-/trails/9>), change <https://entire.com/gh/bajor/-/trails/9/changes/unpolar-website/1> (PR <https://github.com/bajor/unpolar-website/pull/15>)
- **Verification summary:**
  - Renamed `github.com/bajor/unpolar` -> `github.com/bajor/unpolar-website` (`allow_rebase_merge: true`, `allow_merge_commit: false`, `allow_squash_merge: false`, `delete_branch_on_merge: true`, homepage `https://bajor.github.io/unpolar-website/`), moved local checkout to `../unpolar-website` (preserving existing branches including `demo-select-answers-to-see` at `44bc152` and `r2-personal-models-hint` at `30cf460`), onboarded Entire mirror `/gh/bajor/unpolar-website` on `aws-eu-central-1.entire.io` (`Trails` + `Merge Gates` active), and enabled local `entire` capture (`push_sessions: false`, `telemetry: false`) with untracked `.git/hooks/pre-commit` delegating to `.githooks/pre-commit`.
  - Updated `README.md`, `STYLE.md`, `site/index.html`, `scripts/check_site.py`, and `tests/test_check_site.py` to `https://bajor.github.io/unpolar-website/`, `/unpolar-website/`, `https://github.com/bajor/unpolar-website`, and `https://github.com/bajor/unpolar-architecture`; added stale `bajor.github.io/unpolar` URL rejection in `scripts/check_site.py` and verified seeded deviation **B1** fails with exit 1.
  - Verified locally (`make check` 14/14 unittest + `check_site.py` + `check_style.py`; `make test` + pre-commit hook 78/78 Playwright Chromium/WebKit), in PR CI (`run 48777962426`, `validate` passed in 5m37s), via independent fresh-session Claude review (0 code/config defects; 1 low process finding `01M9JFQ04YJVNR0ERJQ32JC309` resolved after expanding trail `#9` handoff evidence), and via linear `entire trail merge --json` (`60bfde1424db35d5e7af08a80db9273b6deeef91`).
  - Verified **B1** post-merge: `Deploy GitHub Pages` (`run 48778991256`) succeeded on `main`, <https://bajor.github.io/unpolar-website/> returned HTTP 200 with updated `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar-architecture` links, all 7 site assets returned HTTP 200, and old `https://bajor.github.io/unpolar/` returned HTTP 404.
  - Provisioned empty public `github.com/bajor/unpolar` (`allow_rebase_merge: true`, `allow_merge_commit: false`, `allow_squash_merge: false`, `delete_branch_on_merge: true`), created GitHub Environment `protected-paths` (`Required reviewers = bajor`, verified public-repo support on personal account), cloned to `../unpolar`, and verified **B2** (including seeded deviation check) and **A1** (`../unpolar-website` -> `bajor/unpolar-website`, `../unpolar` -> `bajor/unpolar`).

## Unfinished Work

- None on active branches.
- **Preserved reviewed `066c` commit (`77d6064870356d9d0b8f9e62bf7b03bec46af1f9`) in local `../unpolar-inference` (ready for `M05` / `066c`):**
  - Full `066c` Swift 6 `DecisionKit` skeleton (`DecisionContract`, `ModelAdmission`, `BasalRuntime` + `PrivacyInfo.xcprivacy`, `ModelPreparation`, `decisions`, `bench/Sources`), `licenses.yaml`, `skills.lock.json`, `Makefile`, `tools/inference`, `17/17` `@Test` cases, 4/4 seeded deviations, and 4 rounds of fresh-session adversarial review (`APPROVED`, 0 findings) are already committed on `77d60648...`.
  - **Do NOT re-implement from scratch:** `M05` pushes `77d60648...` to new `github.com/bajor/unpolar-inference`, replaces `.buildkite/pipeline.yml` with `.github/workflows/ci.yml` (`bajor/github-workflows@v1.0.0` / `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`, `protected-paths` environment, `macos-26`, `ci-gate`), and qualifies unauthenticated HTTPS SwiftPM + native `gh release`; `066c` then verifies `066c-bdd` on GitHub Actions and closes `Done`.

## Blockers

- None (`state: idle`). Next ready card `M04` has `owner_gate: false` (note: enabling Entire **Trails** + **Merge Gates** for `gh/bajor/unpolar-performance` in Entire web UI may still need one quick owner click if not yet enabled).

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `061b`–`061d`, `062`, `065` | **Done (`M03`, 2026-12-11):** website renamed to `github.com/bajor/unpolar-website` (`60bfde1424db35d5e7af08a80db9273b6deeef91`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, `rebase`-only, Entire mirror + Trails + Merge Gates active, `../unpolar-website` preserving `demo-select-answers-to-see`); empty public product monorepo `github.com/bajor/unpolar` provisioned (`rebase`-only, `delete_branch_on_merge: true`, GitHub Environment `protected-paths` with required reviewer `bajor`, local clone at `../unpolar`) |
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

**Migration Sequence (`M04`–`M06`, ADR-0070):**

1. **`M04`** *(next ready in README order)* — *Update `github.com/bajor/unpolar-performance` links and `refresh-limits` to GitHub* (`github.com/bajor/unpolar-performance`, `owner_gate: false`, card [M04](tasks/M04-update-performance-repo-to-github.md))
2. After `M04`: **`M05`** (`github.com/bajor/unpolar-inference` migration + GitHub Actions CI pinning `bajor/github-workflows@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` / `v1.0.0`, `owner_gate: true`)
3. After `M04`–`M05`: **`M06`** (decommission Buildkite, `et/unpolar/*`, and `*-releases` mirrors, `owner_gate: true`; unlocks `P01`, `005`, `017a`, `036a`, `066c`).

## Repository & Hardware Notes for Next Session

- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to commit `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` (with `.github/workflows/hygiene.yml` pinning composite actions to `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`). Downstream workflows in `M05`, `P01`, `011`, and `036a` should pin `bajor/github-workflows/.github/workflows/hygiene.yml@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1 # v1.0.0`.
- **Entire GitHub onboarding checklist (learned in `M01`/`M02`):** The Entire GitHub App on `bajor` already has **All repositories** access. For each newly created/migrated `github.com/bajor/*` repo (`M03`–`M05`, `036a`), the owner still needs to: (1) onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`), and (2) in the Entire web UI for `gh/bajor/<repo>`, enable **Trails** and **Merge Gates** (`checks`, `findings`, `up_to_date`; leave `approvals` off for single-owner merges) so `entire trail merge --dry-run --json` enforces CI checks and findings.
- **GitHub Actions `actions/checkout` SHA:** Pin `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (Node 24 native, zero deprecation warnings) and `env -u GH_TOKEN gh ...` when the ambient `GH_TOKEN` lacks `repo`/`workflow` write scopes.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. After `M03`, `../unpolar` points to `github.com/bajor/unpolar` (product monorepo) and `../unpolar-website` points to `github.com/bajor/unpolar-website` (public website).
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
