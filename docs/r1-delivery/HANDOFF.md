# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "M05"
-->

## Current Status

- **State:** `idle` — `M05` is complete: public repository `github.com/bajor/unpolar-inference` is live (`3a80316425869d0ae7a5dde884deed35fb3600c6`), running green on fail-fast, diff-scoped GitHub Actions CI (`ci-gate` required by Branch Ruleset `#29281093`, `protected-paths` Environment active, Entire Trails + Merge Gates active, zero Buildkite / `et/unpolar/` / `unpolar-inference-releases` remnants), qualified for zero-auth public HTTPS SwiftPM resolution (`OSS-01`) and native `gh release` ([ADR-0070](../adr/0070-github-hosting-and-github-actions-cicd.md)).
- **Completed R1 implementation cards:** `11` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `001`, `003`), `105` `Planned` (only `M06` remains in the migration track before unlocking `P01`, `005`, `017a`, `036a`, and `066c`), `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority (Migration Track `M06`):** Execute `M06` (`owner_gate: true`) to decommission Buildkite, legacy `et/unpolar/*` remotes, and redundant `*-releases` mirrors, unlocking the rest of R1.

## Last Completed Ticket

- **Ticket:** `M05` — *Migrate `unpolar-inference` (`066c` code) to GitHub Actions and native GitHub Releases* ([M05](tasks/M05-migrate-inference-to-github-actions.md))
- **Repository:** `github.com/bajor/unpolar-inference` (plus single-owner `policy-gate` trust-boundary clarification in [docs/24-github-actions-automation.md](../24-github-actions-automation.md#244-protected-path-gate))
- **Completed at:** `2026-12-11`
- **Merged `main` commit (`github.com/bajor/unpolar-inference`):** `3a80316425869d0ae7a5dde884deed35fb3600c6` (main migration `3ca7a16609b831ec85d5f08964ebae13b53f0be5` + post-merge `main` test env scrub `3a80316425869d0ae7a5dde884deed35fb3600c6`)
- **Trail / Change:** Trail `#13` (<https://entire.com/gh/bajor/-/trails/13>), change <https://entire.com/gh/bajor/-/trails/13/changes/unpolar-inference/1> (PR <https://github.com/bajor/unpolar-inference/pull/1>); follow-up env-scrub Trail `#14` (<https://entire.com/gh/bajor/-/trails/14/changes/unpolar-inference/2>, PR <https://github.com/bajor/unpolar-inference/pull/2>)
- **Verification summary:**
  - Created public `github.com/bajor/unpolar-inference` (`allow_rebase_merge: true`, `allow_merge_commit: false`, `allow_squash_merge: false`, `delete_branch_on_merge: true`), protected GitHub Environment `protected-paths` (`Required reviewers = bajor`), active Branch Ruleset `#29281093` (`main-protection`: deletion, non-fast-forward, `required_linear_history`, rebase-only PRs, required status check `ci-gate`), onboarded Entire mirror `/gh/bajor/unpolar-inference` on `aws-eu-central-1.entire.io` with Trails + Merge Gates (`checks`, `findings`, `up_to_date`), pushed reviewed `77d60648...`, switched local `origin` to `https://github.com/bajor/unpolar-inference.git`, and enabled local `entire` capture (`push_sessions: false`, `telemetry: false`).
  - Removed `.buildkite/pipeline.yml` and all Buildkite / `bajor/buildkite-pipelines` / `et/unpolar/` / `unpolar-inference-releases` references; added `.github/CODEOWNERS`, fail-fast/diff-scoped `.github/workflows/ci.yml` pinned to `bajor/github-workflows/.github/workflows/hygiene.yml@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1 # v1.0.0`, `tools/inference plan` & `run-swift-tool`, hardened `policy-gate` (union of base + head protected patterns + 4-space `environment: protected-paths` validation), fast stdlib Python unit tests (`tools/tests/test_inference_tools.py`, `5/5`), and `GitHubActionsMigrationTests.swift` (`22/22` Swift Testing `@Test` cases preserving all `17/17` `066c` tests).
  - Verified locally (`make check`, `make check-swift BASE_SHA=77d6064...`, `BASE_SHA=deadbeef... make check-swift BASE_SHA=`, `GITHUB_EVENT_NAME=push GITHUB_REF=refs/heads/main make check`, `ruff check tools/`, `PYTHONPATH=tools pyright tools/`, `ruby -ryaml`, `actionlint 1.7.12`, and seeded deviations for `ci-gate` & `A1`).
  - Independent fresh-session Claude review: 3 rounds + delta review on Trail `#13` (10 findings published via `entire trail finding add`, all fixed and resolved; Round 3 & delta `APPROVED`) plus independent `APPROVED` review on Trail `#14` (`57a2aa0`).
  - Verified **B2** live on PR #1 (`48787180426`/`48789368059`): `policy-approval` held in `waiting` on Environment `protected-paths` and `entire trail merge --dry-run --json unpolar-inference/1` refused merge (`mergeable: false`, `checks: pending`, `bypassPolicy: nobody`) until maintainer approved; PR #1 CI (`48791194542`) passed all 8 PR jobs (`check-swift` on `macos-26` in 54s); PR #2 (`48792128244`) passed diff-scoped (`actionlint` and `policy-approval` skipped, `hygiene` 4s, `ci-gate` success).
  - Verified **B1** on `main` post-merge CI run `48792934635` (<https://github.com/bajor/unpolar-inference/actions/runs/48792934635>) on `3a80316425869d0ae7a5dde884deed35fb3600c6`: `plan`, `check-fast-portable`, `policy-gate`, `actionlint`, `hygiene`, `check-swift` (`macos-26`, 1m18s), and `ci-gate` all **success**.
  - Verified **B3** zero-auth HTTPS SwiftPM (`env -u GH_TOKEN -u GITHUB_TOKEN GIT_TERMINAL_PROMPT=0 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1`): both `swift package resolve` and `xcodebuild -resolvePackageDependencies -scheme Consumer` resolved `DecisionKit` from `https://github.com/bajor/unpolar-inference.git` @ `3ca7a16` with exit 0.
  - Verified native `gh release` on `github.com/bajor/unpolar-inference`: `create --draft` + `view` + `delete --yes` succeeded with `0` remaining remote tags.

## Unfinished Work

- None on active branches.
- **Note for `066c` (next `unpolar-inference` card after `M06`):** On push-to-`main` run `48792934635`, `tag-contract-version` (which has `needs: [ci-gate]` and `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`) was skipped because GitHub Actions' implicit `success()` propagates transitive skips from `policy-approval` even across `ci-gate`'s `if: always()`. In `066c` (before `066d` introduces `contract/VERSION`), update `tag-contract-version`'s `if:` in `github.com/bajor/unpolar-inference/.github/workflows/ci.yml` to `if: ${{ always() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}` so `tag-contract-version` executes on every green `main` push.

## Blockers

- None (`state: idle`). Next ready card `M06` has `owner_gate: true` (confirm owner authorization before archiving/deleting legacy `*-releases` mirrors, Buildkite pipelines, `et/unpolar/*` origins, and empty `../unpolar-app`).

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `061b`–`061d`, `062`, `065` | **Done (`M03`, 2026-12-11):** website renamed to `github.com/bajor/unpolar-website` (`60bfde1424db35d5e7af08a80db9273b6deeef91`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, `rebase`-only, Entire mirror + Trails + Merge Gates active, `../unpolar-website` preserving `demo-select-answers-to-see`); empty public product monorepo `github.com/bajor/unpolar` provisioned (`rebase`-only, `delete_branch_on_merge: true`, GitHub Environment `protected-paths` with required reviewer `bajor`, local clone at `../unpolar`) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`, live HTTP 200 at <https://bajor.github.io/unpolar-performance/>, Entire mirror + Trails + Merge Gates active, `source_commit: dcb3032`, GitHub-only links enforced by `check_site.py` and `verify_performance_sync.py`) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, green `main` CI run `48792934635` on `3a80316425869d0ae7a5dde884deed35fb3600c6`, zero-auth SwiftPM & native `gh release` qualified) |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Decommission in `M06` (`owner_gate: true`):** archive/delete `bajor/unpolar-inference-releases`, `bajor/unpolar-site-releases`, Buildkite pipelines (`bajor/unpolar`, `bajor/unpolar-inference`), `et/unpolar/*` git origins, and empty `../unpolar-app` |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` (`f5e4018a...`, PR #11) and generic Apple skills (`5dfc34ff...`, PR #13) merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `018`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | `Apple Development` cert + configured `<TeamID>` + paired `iPad Air M3` (USB or LAN) ready; register `app.unpolar.*` App IDs, App Groups, `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link (`065`, [ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) before `018`/`P17`/`062`/`065` |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `066c`, `010`, `017`, `018` | **Ready:** `apple-dev check` passes on external APFS volume, `Xcode 26.6`, `Swift 6.3.3`, `xcrun swift-format 6.3.0`, `swiftlint 0.65.1`, `ruff 0.17.6`, `ninja 1.13.2`, `xcodegen`, `cmake`, `node v25.8.2`, `pnpm 11.9.0`, `uv 0.11.7`, `pyright 1.1.414` |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Final Migration Card (`M06`, ADR-0070):**

1. **`M06`** *(next ready in README order, `owner_gate: true`)* — *Decommission Buildkite pipelines, legacy `et/unpolar/*` remotes, and redundant `*-releases` mirrors* (`github.com/bajor/unpolar-architecture`, card [M06](tasks/M06-decommission-buildkite-and-legacy-remotes.md)); unlocks `P01`, `005`, `017a`, `036a`, and `066c`.

## Repository & Hardware Notes for Next Session

- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to commit `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` (with `.github/workflows/hygiene.yml` pinning composite actions to `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`). Downstream workflows in `P01`, `011`, and `036a` should pin `bajor/github-workflows/.github/workflows/hygiene.yml@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1 # v1.0.0`.
- **Entire GitHub onboarding checklist (learned in `M01`–`M05`):** The Entire GitHub App on `bajor` already has **All repositories** access. For any newly created `github.com/bajor/*` repo (`036a`), the owner still needs to: (1) onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`), and (2) in the Entire web UI for `gh/bajor/<repo>`, enable **Trails** and **Merge Gates** (`checks`, `findings`, `up_to_date`; leave `approvals` off for single-owner merges) so `entire trail merge --dry-run --json` enforces CI checks and findings.
- **GitHub Actions `actions/checkout` SHA:** Pin `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (Node 24 native, zero deprecation warnings) and `env -u GH_TOKEN gh ...` when the ambient `GH_TOKEN` lacks `repo`/`workflow` write scopes.
- **GitHub Actions `macos-26` SwiftPM & env-scrub lessons (learned in `M05`):**
  - Never pass `BASE_SHA` via step `env:` when `Makefile` uses `BASE_SHA ?=` (use `PLAN_BASE_SHA` + explicit `BASE_SHA=` on full runs), and scrub `BASE_SHA`, `MAKEFLAGS`, `MFLAGS`, `MAKELEVEL`, `STAGED`, `GITHUB_EVENT_NAME`, `GITHUB_REF`, `GITHUB_STEP_SUMMARY`, and `GITHUB_OUTPUT` in disposable test fixtures.
  - Nested `swift package dump-package` calls inside `swift test` must pass an isolated temporary `--scratch-path` to avoid deadlocking on `.build/.lock` on `macos-26`.
  - Any post-`ci-gate` job (`tag-contract-version`, `release-publish`) whose upstream `ci-gate` aggregates conditionally skipped jobs (`policy-approval`) must guard with `if: ${{ always() && needs.ci-gate.result == 'success' && ... }}` so GitHub Actions does not propagate transitive skips.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. After `M03`–`M05`, `../unpolar` points to `github.com/bajor/unpolar`, `../unpolar-website` points to `github.com/bajor/unpolar-website`, and `../unpolar-inference` points to `github.com/bajor/unpolar-inference`.
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
