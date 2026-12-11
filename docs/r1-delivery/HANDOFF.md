# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "P01"
-->

## Current Status

- **State:** `idle` — `P01` is complete (`216145412bc6f3c39f3b299f5e9771dd05d982d1`, Trail `#19`, change `unpolar/1`, PR `#1`). `github.com/bajor/unpolar` is populated on `main` with `architecture.lock.json` pinned to `unpolar-architecture@8022af070f25bc720cab8e6d5b0835a243bd4438` (`558` read-only files under `docs/architecture/`), root `LICENSE`/`AGENTS.md`/`CLAUDE.md`/`Makefile`, Python `3.12` + `uv` (`>=0.11.7,<0.12`) + single approved YAML parser `pyyaml==6.0.4`, local Entire capture (`checkpoint_push_disabled: true`) + Entire mirror/Trails/Merge Gates, untracked `.git/hooks/` wrappers, fail-fast diff-scoped GitHub Actions CI (`ci-gate` + `policy-approval` on Environment `protected-paths`), and Branch Ruleset `#29292824` (`main-protection`). `github.com/bajor/unpolar-architecture` remains live and unarchived (`ADR-0067`).
- **Completed R1 implementation cards:** `14` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `001`, `003`, `017a`), `102` `Planned`, `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority:** Proceed to `P02` (first ready in README order and longest critical path, `owner_gate: false`), alongside unlocked parallel tracks `005` (`owner_gate: true`), `036a` (`owner_gate: true`), and `066c` (`owner_gate: false`).

## Last Completed Ticket

- **Ticket:** `P01` — *Create the monorepo, sync architecture and protect the first merge* ([P01](tasks/P01-monorepo-and-architecture-import.md), inline spec [P01-bdd](tasks/P01-bdd-monorepo-and-architecture-import.md))
- **Repository:** `github.com/bajor/unpolar`
- **Completed at:** `2026-12-11`
- **Merged `main` commit (`github.com/bajor/unpolar`):** `216145412bc6f3c39f3b299f5e9771dd05d982d1`
- **Trail / Change:** Trail `#19` (<https://entire.com/gh/bajor/-/trails/19>), change <https://entire.com/gh/bajor/-/trails/19/changes/unpolar/1> (PR <https://github.com/bajor/unpolar/pull/1>)
- **Verification summary:**
  - Owner authorized (`owner_gate: true`) populating `github.com/bajor/unpolar`, pinning `github.com/bajor/unpolar-architecture`, creating empty `main` bootstrap commit `e87e4d74629fe50c20720c08ed0b8d37913a9bc6`, onboarding `/gh/bajor/unpolar` in Entire (`aws-eu-central-1.entire.io` mirror + Trails + Merge Gates `checks`/`findings`/`up_to_date`), creating Branch Ruleset `#29292824` (`main-protection`, requiring `ci-gate` + `required_linear_history` + `rebase`-only PR), and selecting `PyYAML` (`pyyaml>=6.0.2,<7`, MIT, zero transitive deps) as the sole maintained YAML parser of section 5.3.
  - Delivered `architecture.lock.json` (`8022af070f25bc720cab8e6d5b0835a243bd4438`, `558` files byte-for-byte synced into `docs/architecture/`), root `LICENSE` (Apache-2.0), `AGENTS.md`, `CLAUDE.md`, `README.md`, `Makefile`, `.python-version` (`3.12`), `pyproject.toml`, `uv.lock` (`pyyaml==6.0.4`), `.githooks/{pre-commit,pre-push}`, `.github/workflows/ci.yml`, `.github/CODEOWNERS`, and `tools/repo/` (`sync-architecture`, `check-docs`, `changed-files`, `policy-gate` reading solely from `tools/repo/protected-paths.yaml`, `plan`, `check-open-source`, `check-runtime`, `check-hygiene` via `bash` on pinned `bajor/github-workflows@v1.0.0`, `install-hooks`, and native `@task-P01` test suite `tools/repo/tests/test_p01_foundation.py`).
  - Verified locally on final commit `c2761f52a8b8c850a8694f6c21d84fa27fa55520`: `make bootstrap` (`BOOTSTRAP: OK (python=3.12.13, uv=(0, 11, 7), make=(3, 81), pyyaml=6.0.4)`), `make check` (`GEN-01`, `DOCS: OK (md=450, specs=18, defined_reqs=35)`, `OSS-01: OK`, `10/10` `@task-P01` tests including clean-clone credential-free `B5`, `HYG-01` 0 leaks, `ruby -ryaml` OK; `check-docs --staged` in `0.213s`), `ruff check --ignore-noqa`, `pyright` (`0 errors`), all `P01-bdd` seeded deviations (`B2`, `B4`, `A3` plain-path & lockfile copies) failing as specified, and `simplicity-and-reuse` (`PASS`).
  - Verified exact-HEAD GitHub Actions CI run <https://github.com/bajor/unpolar/actions/runs/48821516093> (`SUCCESS`, all 7 jobs including `actionlint 1.7.12`, `bajor` `protected-paths` deployment approval, and `ci-gate`), `entire trail merge unpolar/1 --dry-run --json` blocking on failed (`48816837585`) and pending `protected-paths` (`48818852627` / `48821516093`) states and passing (`mergeable: true`) after approval, and 3-round independent fresh-session Claude Code review (`VERDICT: APPROVED (0 findings)`; all 9 prior findings resolved). Confirmed `bajor/unpolar-architecture` `isArchived: false`.

## Unfinished Work

- None on active branches.
- **Note for `066c` (next `unpolar-inference` card):** On `M05` push-to-`main` run `48792934635`, `tag-contract-version` (which has `needs: [ci-gate]` and `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`) was skipped because GitHub Actions' implicit `success()` propagates transitive skips from `policy-approval` even across `ci-gate`'s `if: always()`. In `066c` (before `066d` introduces `contract/VERSION`), update `tag-contract-version`'s `if:` in `github.com/bajor/unpolar-inference/.github/workflows/ci.yml` to `if: ${{ always() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}` so `tag-contract-version` executes on every green `main` push.
- **Note for future `bajor/github-workflows` update (non-blocking):** `checks/secrets.sh` in `v1.0.0` runs `gitleaks git .` without `--log-opts=HEAD` when `--base` is omitted, which scans unpushed local `refs/entire/checkpoints/*` refs on repos with local Claude Code checkpoints. `unpolar`'s `tools/repo/governance.py` works around this cleanly by passing the empty root commit (`--base e87e4d7...`, verified with `git diff-tree --root`) when local `refs/entire/` exist.

## Blockers

- None (`state: idle`). Both `P02` (`github.com/bajor/unpolar`) and `066c` (`github.com/bajor/unpolar-inference`) have `owner_gate: false`; `005` (`github.com/bajor/unpolar-architecture`) and `036a` (`github.com/bajor/unpolar-sites`) carry `owner_gate: true`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`, 2026-12-11):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, Entire mirror + Trails + Merge Gates active); product monorepo `github.com/bajor/unpolar` populated on `main` (`21614541...`, `rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths` with required reviewer `bajor`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire mirror `aws-eu-central-1.entire.io` + Trails + Merge Gates active, local capture enabled with `checkpoint_push_disabled: true`) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`, live HTTP 200 at <https://bajor.github.io/unpolar-performance/>, Entire mirror + Trails + Merge Gates active, `source_commit: dcb3032`, GitHub-only links enforced by `check_site.py` and `verify_performance_sync.py`) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, green `main` CI run `48792934635` on `3a80316425869d0ae7a5dde884deed35fb3600c6`, zero-auth SwiftPM & native `gh release` qualified) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11):** deleted `bajor/unpolar-inference-releases`, `bajor/unpolar-site-releases`, Buildkite pipelines (`bajor/unpolar`, `bajor/unpolar-inference`), `/et/unpolar/*` Entire repos (`unpolar-architecture`, `unpolar`, `unpolar-inference`), and obsolete local clones (`../unpolar-app`, `../unpolar-inference-releases`, `../buildkite-pipelines`) |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` (`f5e4018a...`, PR #11) and generic Apple skills (`5dfc34ff...`, PR #13) merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `018`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | `Apple Development` cert + configured `<TeamID>` + paired `iPad Air M3` (USB or LAN) ready; register `app.unpolar.*` App IDs, App Groups, `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link (`065`, [ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) before `018`/`P17`/`062`/`065` |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018` | **Ready (`017a`, 2026-12-11):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed (minimal macOS and `generic/platform=iOS` builds exit `0`), `Swift 6.3.3`, `xcrun swift-format 6.3.0`, `swiftlint 0.65.1`, `ruff 0.17.6`, `ninja 1.13.2`, `xcodegen`, `cmake`, `node v25.8.2`, `pnpm 11.9.0`, `uv 0.11.7`, `pyright 1.1.414`, narrow `NOPASSWD` `sudoers` for `/usr/bin/log collect --device-udid *`, and verified wireless `devicectl --domain-type systemCrashLogs` + `appDataContainer` export |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`M01`–`M06`, `017a`, and `P01` complete):**

1. **`P02`** *(first ready in README order & longest critical path, `owner_gate: false`)* — *Lay out the R1 components and their owners* (`github.com/bajor/unpolar`, card [P02](tasks/P02-r1-component-layout.md)).
2. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
3. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).
4. **`066c`** *(`owner_gate: false`)* — *Create the inference repository and its pipeline* (`github.com/bajor/unpolar-inference`, card [066c](tasks/066c-inference-repository.md)).

## Repository & Hardware Notes for Next Session

- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to commit `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` (with `.github/workflows/hygiene.yml` pinning composite actions to `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`). Downstream workflows in `P01`, `011`, and `036a` pin `bajor/github-workflows/.github/workflows/hygiene.yml@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1 # v1.0.0`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash` (never `sh` — Ubuntu `/bin/sh` is `dash`).
- **Entire GitHub onboarding checklist (learned in `M01`–`M05`, `P01`):** The Entire GitHub App on `bajor` already has **All repositories** access. For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), the owner still needs to: (1) onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`), and (2) in the Entire web UI for `gh/bajor/<repo>`, enable **Trails** and **Merge Gates** (`checks`, `findings`, `up_to_date`; leave `approvals` off for single-owner merges) so `entire trail merge --dry-run --json` enforces CI checks and findings.
- **GitHub Actions pins:** `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`, `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2` (`version: "0.11.7"`, `python-version: "3.12"`), and `env -u GH_TOKEN gh ...` when ambient `GH_TOKEN` lacks `repo`/`workflow` write scopes.
- **GitHub Actions `macos-26` SwiftPM & env-scrub lessons (learned in `M05`):**
  - Never pass `BASE_SHA` via step `env:` when `Makefile` uses `BASE_SHA ?=` (use `PLAN_BASE_SHA` + explicit `BASE_SHA=` on full runs), and scrub `BASE_SHA`, `MAKEFLAGS`, `MFLAGS`, `MAKELEVEL`, `STAGED`, `GITHUB_EVENT_NAME`, `GITHUB_REF`, `GITHUB_STEP_SUMMARY`, and `GITHUB_OUTPUT` in disposable test fixtures.
  - Nested `swift package dump-package` calls inside `swift test` must pass an isolated temporary `--scratch-path` to avoid deadlocking on `.build/.lock` on `macos-26`.
  - Any post-`ci-gate` job (`tag-contract-version`, `release-publish`) whose upstream `ci-gate` aggregates conditionally skipped jobs (`policy-approval`) must guard with `if: ${{ always() && needs.ci-gate.result == 'success' && ... }}` so GitHub Actions does not propagate transitive skips.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. Active sibling checkouts after `M06`: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills` (all pointing exclusively to `github.com/bajor/*`).
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
