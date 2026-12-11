# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "M04"
-->

## Current Status

- **State:** `idle` — `M04` is complete: `github.com/bajor/unpolar-performance` is migrated to canonical GitHub links (`ef75566fb08266fa5dae5e7c341edecf2417d6f8`, live HTTP 200 at <https://bajor.github.io/unpolar-performance/>, Entire Trails + Merge Gates active, `source_commit: dcb3032`, zero legacy `entire.com/et/unpolar`, `et/unpolar/`, `*-releases`, or Buildkite references), and `verify_performance_sync.py` in `unpolar-architecture` is tightened to GitHub-only links ([ADR-0070](../adr/0070-github-hosting-and-github-actions-cicd.md)).
- **Completed R1 implementation cards:** `10` `Done` (`M01`, `M02`, `M03`, `M04`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `001`, `003`), `106` `Planned` (including remaining migration track `M05`–`M06` gating the rest of R1), `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority (Migration Track `M05`–`M06`):** Execute `M05` -> `M06` before resuming `P01`, `005`, `017a`, `036a`, and `066c`.

## Last Completed Ticket

- **Ticket:** `M04` — *Update `github.com/bajor/unpolar-performance` links and `refresh-limits` to GitHub* ([M04](tasks/M04-update-performance-repo-to-github.md))
- **Repositories:** `github.com/bajor/unpolar-performance` + `github.com/bajor/unpolar-architecture` (`verify_performance_sync.py` tightened to GitHub-only links)
- **Completed at:** `2026-12-11`
- **Merged `main` commit (`github.com/bajor/unpolar-performance`):** `ef75566fb08266fa5dae5e7c341edecf2417d6f8`
- **Trail / Change:** Trail `#11` (<https://entire.com/gh/bajor/-/trails/11>), change <https://entire.com/gh/bajor/-/trails/11/changes/unpolar-performance/1> (PR <https://github.com/bajor/unpolar-performance/pull/3>)
- **Verification summary:**
  - Configured `github.com/bajor/unpolar-performance` (`allow_rebase_merge: true`, `allow_merge_commit: false`, `allow_squash_merge: false`, `delete_branch_on_merge: true`, homepage `https://bajor.github.io/unpolar-performance/`), onboarded Entire mirror `/gh/bajor/unpolar-performance` on `aws-eu-central-1.entire.io` (`Trails` + `Merge Gates` active), replaced `core.hooksPath` with untracked `.git/hooks/pre-commit` delegating to `.githooks/pre-commit`, and enabled local `entire` capture (`push_sessions: false`, `telemetry: false`).
  - Updated `scripts/plan.py`, `scripts/check_site.py` (enforcing `https://github.com/bajor/unpolar-architecture/blob/main/` and rejecting legacy `entire.com/et/unpolar`, `et/unpolar/`, `unpolar-inference-releases`, `unpolar-site-releases`, `buildkite`, and stale `bajor.github.io/unpolar(?![-\w])` URLs), `tests/test_checks.py`, `tests/test_plan.py`, `.agents/skills/refresh-limits/SKILL.md` (GitHub-backed Entire Trail publish workflow per ADR-0070 §4), `reports/README.md`, `AGENTS.md`, `README.md`, `data/plan.json`, `data/meta.json` (`source_commit: dcb3032`, `as_of: 2026-12-11`), and all `src/*.html`; rebuilt `src/plan-a4.pdf` and `site/`.
  - Verified locally (`make build && make check`: 38/38 unittest, `check_reports.py` 0 reports across 2 repos, `build.py --check` 19 files, `check_site.py` 16 pages; `ruff` & `pyright` 0 errors on touched files; **A1** 0 legacy matches across `site/*.html` & `reports/README.md`; seeded deviation **B1/A1** fails with exit 2), in PR CI (`run 48783377874`, `check` passed), via 2 rounds of independent fresh-session Claude review (4 round-1 findings fixed in `c306a65` and resolved; round-2 `APPROVED` with 0 defects), and via linear `entire trail merge --json` (`ef75566fb08266fa5dae5e7c341edecf2417d6f8`).
  - Verified post-merge GitHub Actions & Pages deploy (`run 48783867432`, `check` 8s + `deploy` 11s): <https://bajor.github.io/unpolar-performance/> returned `HTTP/2 200` with `dcb3032`, 12 `github.com/bajor/unpolar-architecture/blob/main/` links, and 0 legacy host matches.
  - Tightened `ARCH_FILE_LINK_RE` in `verify_performance_sync.py` to GitHub-only links (plus explicit rejection of `https://entire.com/et/unpolar/`), verified seeded deviation #2 (unmerged `source_commit` fails `detect`), and confirmed strict `verify_performance_sync.py all` (**B2**) passes with 0 errors.

## Unfinished Work

- None on active branches.
- **Preserved reviewed `066c` commit (`77d6064870356d9d0b8f9e62bf7b03bec46af1f9`) in local `../unpolar-inference` (ready for `M05` / `066c`):**
  - Full `066c` Swift 6 `DecisionKit` skeleton (`DecisionContract`, `ModelAdmission`, `BasalRuntime` + `PrivacyInfo.xcprivacy`, `ModelPreparation`, `decisions`, `bench/Sources`), `licenses.yaml`, `skills.lock.json`, `Makefile`, `tools/inference`, `17/17` `@Test` cases, 4/4 seeded deviations, and 4 rounds of fresh-session adversarial review (`APPROVED`, 0 findings) are already committed on `77d60648...`.
  - **Do NOT re-implement from scratch:** `M05` pushes `77d60648...` to new `github.com/bajor/unpolar-inference`, replaces `.buildkite/pipeline.yml` with `.github/workflows/ci.yml` (`bajor/github-workflows@v1.0.0` / `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`, `protected-paths` environment, `macos-26`, `ci-gate`), and qualifies unauthenticated HTTPS SwiftPM + native `gh release`; `066c` then verifies `066c-bdd` on GitHub Actions and closes `Done`.

## Blockers

- None (`state: idle`). Next ready card `M05` has `owner_gate: true` (confirm owner authorization before creating public `github.com/bajor/unpolar-inference` and enabling Entire Trails + Merge Gates).

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `061b`–`061d`, `062`, `065` | **Done (`M03`, 2026-12-11):** website renamed to `github.com/bajor/unpolar-website` (`60bfde1424db35d5e7af08a80db9273b6deeef91`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, `rebase`-only, Entire mirror + Trails + Merge Gates active, `../unpolar-website` preserving `demo-select-answers-to-see`); empty public product monorepo `github.com/bajor/unpolar` provisioned (`rebase`-only, `delete_branch_on_merge: true`, GitHub Environment `protected-paths` with required reviewer `bajor`, local clone at `../unpolar`) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`, live HTTP 200 at <https://bajor.github.io/unpolar-performance/>, Entire mirror + Trails + Merge Gates active, `source_commit: dcb3032`, GitHub-only links enforced by `check_site.py` and `verify_performance_sync.py`) |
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

**Migration Sequence (`M05`–`M06`, ADR-0070):**

1. **`M05`** *(next ready in README order, `owner_gate: true`)* — *Migrate `github.com/bajor/unpolar-inference` to GitHub + GitHub Actions CI + native Releases* (`github.com/bajor/unpolar-inference`, card [M05](tasks/M05-migrate-inference-to-github-actions.md); pushes preserved reviewed `77d60648...` and pins `bajor/github-workflows@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` / `v1.0.0`)
2. After `M05`: **`M06`** (`owner_gate: true`; decommission Buildkite, `et/unpolar/*`, and `*-releases` mirrors; unlocks `P01`, `005`, `017a`, `036a`, `066c`).

## Repository & Hardware Notes for Next Session

- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to commit `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` (with `.github/workflows/hygiene.yml` pinning composite actions to `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`). Downstream workflows in `M05`, `P01`, `011`, and `036a` should pin `bajor/github-workflows/.github/workflows/hygiene.yml@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1 # v1.0.0`.
- **Entire GitHub onboarding checklist (learned in `M01`/`M02`):** The Entire GitHub App on `bajor` already has **All repositories** access. For each newly created/migrated `github.com/bajor/*` repo (`M03`–`M05`, `036a`), the owner still needs to: (1) onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`), and (2) in the Entire web UI for `gh/bajor/<repo>`, enable **Trails** and **Merge Gates** (`checks`, `findings`, `up_to_date`; leave `approvals` off for single-owner merges) so `entire trail merge --dry-run --json` enforces CI checks and findings.
- **GitHub Actions `actions/checkout` SHA:** Pin `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (Node 24 native, zero deprecation warnings) and `env -u GH_TOKEN gh ...` when the ambient `GH_TOKEN` lacks `repo`/`workflow` write scopes.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. After `M03`, `../unpolar` points to `github.com/bajor/unpolar` (product monorepo) and `../unpolar-website` points to `github.com/bajor/unpolar-website` (public website).
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
