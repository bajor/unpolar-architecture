# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "M06"
-->

## Current Status

- **State:** `idle` — `M06` is complete, finishing the entire [ADR-0070](../adr/0070-github-hosting-and-github-actions-cicd.md) GitHub + GitHub Actions + `gh/bajor` Entire Trails migration track (`M01`–`M06` all `Done`). All retired Buildkite pipelines, legacy `et/unpolar/*` git origins, redundant `*-releases` GitHub mirrors, and obsolete local sibling clones have been deleted; all active local workspaces point exclusively to `https://github.com/bajor/*.git`, and the main R1 backlog (`017a`, `P01`, `005`, `036a`, `066c`) is cleanly unlocked.
- **Completed R1 implementation cards:** `12` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `001`, `003`), `104` `Planned`, `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority (R1 Unlocked):** Proceed into the unlocked R1 queue: `017a` (first ready in README order, `owner_gate: true`) or `P01` (longest critical path, `owner_gate: true`), alongside parallel tracks `005` (`owner_gate: true`), `036a` (`owner_gate: true`), and `066c` (`owner_gate: false`).

## Last Completed Ticket

- **Ticket:** `M06` — *Decommission Buildkite pipelines, legacy `et/unpolar/*` remotes, and redundant `*-releases` mirrors* ([M06](tasks/M06-decommission-buildkite-and-legacy-remotes.md))
- **Repository:** `github.com/bajor/unpolar-architecture`
- **Completed at:** `2026-12-11`
- **Verified baseline `main` commit (`github.com/bajor/unpolar-architecture`):** `2fb75c95086bf8d3af8d2e611833652de6e2e4f7`
- **Trail / Change:** Trail `#16` (<https://entire.com/gh/bajor/-/trails/16>), change <https://entire.com/gh/bajor/-/trails/16/changes/unpolar-architecture/9> (PR <https://github.com/bajor/unpolar-architecture/pull/9>)
- **Verification summary:**
  - Confirmed zero unique unmigrated commits, releases, PRs, or webhooks in `github.com/bajor/unpolar-inference-releases` (sole commit `77d6064870356d9d0b8f9e62bf7b03bec46af1f9` verified ancestor of `github.com/bajor/unpolar-inference` `main`) and `github.com/bajor/unpolar-site-releases` (empty Git repo); owner deleted both repositories on GitHub (`env -u GH_TOKEN gh repo view` confirmed `Could not resolve to a Repository` for both).
  - Owner confirmed deletion of the retired Buildkite pipelines in org `bajor` (`bajor/unpolar`, `bajor/unpolar-inference`); note that local Buildkite MCP / `bk` CLI OAuth refresh tokens were expired (`invalid_grant` / HTTP `401`) and are no longer needed post-Buildkite removal.
  - Confirmed all `et/unpolar/*` `main` commits were ancestors of `github.com/bajor/*` `main` (`et/unpolar/unpolar-architecture` `4ecad363...`, `et/unpolar/unpolar` empty, `et/unpolar/unpolar-inference` `77d60648...`), then deleted `/et/unpolar/unpolar`, `/et/unpolar/unpolar-inference`, and `/et/unpolar/unpolar-architecture` via `entire repo delete ... --cascade --yes` (`entire repo list --project unpolar --json` returns `[]`). Note: `--cascade` deleted the legacy Entire `changes` records (including attached review findings/approvals) while preserving git commits on `github.com/bajor/unpolar-architecture` `main` and the `et/unpolar` project trails (`#36`, `#38`); repointed `completed_ref` in [001](tasks/001-r1-delivery-contract.md) and [003](tasks/003-authoritative-state-freshness.md) to live GitHub commit URLs (`555b00a1...`, `0f7ed25b...`).
  - Removed obsolete clean local sibling clones (`../unpolar-app`, `../unpolar-inference-releases`, `../buildkite-pipelines`).
  - Verified **B1 (Clean canonical remotes, with explicit `../unpolar` P01 handoff):** all 7 active local sibling checkouts (`../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, `../skills`) point exclusively to `https://github.com/bajor/*.git`; all 5 initialized `unpolar*` / `github-workflows` repos report `entire status --json` `enabled: true` with `checkpoint_push_disabled: true`. Two explicit exceptions recorded: (1) empty `../unpolar` (0 commits per `M03` before `P01`) currently reports `enabled: false`, and `entire enable --agent claude-code --project --skip-push-sessions --telemetry=false` + Entire mirror onboarding have been added to [P01](tasks/P01-monorepo-and-architecture-import.md) `Deliver 1`; (2) `../skills` (`bajor/agents`) is outside `Deliver 4` capture scope (`enabled: false`). Sibling helper scripts (`../implement-r1-tickets-loop.sh`, `../implement-r1-tickets-loop-helper.py`) contain zero references to Buildkite, `et/unpolar/*`, `unpolar-app`, or `*-releases`.
  - Verified **B2 (Full orchestrator verification):** `verify_architecture.py all`, `next_ticket.py --check`, and `verify_performance_sync.py all` passed with `0` errors.
  - Verified **A1 (R1 queue unlocked):** `next_ticket.py --critical-path --json` lists `P01`, `005`, `066c`, `017a`, and `036a` as ready, all targeting `github.com/bajor/*`.

## Unfinished Work

- None on active branches.
- **Note for `P01` (`github.com/bajor/unpolar`):** Local `../unpolar` is currently an empty clone provisioned in `M03` (`origin` = `https://github.com/bajor/unpolar.git`, `entire status` = `not set up`). During `P01`'s initial monorepo import, run `entire enable --agent claude-code --project --skip-push-sessions --telemetry=false` and onboard `/gh/bajor/unpolar` in Entire (mirror + Trails + Merge Gates).
- **Note for `066c` (next `unpolar-inference` card):** On `M05` push-to-`main` run `48792934635`, `tag-contract-version` (which has `needs: [ci-gate]` and `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`) was skipped because GitHub Actions' implicit `success()` propagates transitive skips from `policy-approval` even across `ci-gate`'s `if: always()`. In `066c` (before `066d` introduces `contract/VERSION`), update `tag-contract-version`'s `if:` in `github.com/bajor/unpolar-inference/.github/workflows/ci.yml` to `if: ${{ always() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}` so `tag-contract-version` executes on every green `main` push.

## Blockers

- None (`state: idle`). Four of the five unlocked cards (`017a`, `P01`, `005`, `036a`) carry `owner_gate: true`; `066c` (`github.com/bajor/unpolar-inference`) has `owner_gate: false`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `061b`–`061d`, `062`, `065` | **Done (`M03`, 2026-12-11):** website renamed to `github.com/bajor/unpolar-website` (`60bfde1424db35d5e7af08a80db9273b6deeef91`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, `rebase`-only, Entire mirror + Trails + Merge Gates active, `../unpolar-website` preserving `demo-select-answers-to-see`); empty public product monorepo `github.com/bajor/unpolar` provisioned (`rebase`-only, `delete_branch_on_merge: true`, GitHub Environment `protected-paths` with required reviewer `bajor`, local clone at `../unpolar`) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`, live HTTP 200 at <https://bajor.github.io/unpolar-performance/>, Entire mirror + Trails + Merge Gates active, `source_commit: dcb3032`, GitHub-only links enforced by `check_site.py` and `verify_performance_sync.py`) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, green `main` CI run `48792934635` on `3a80316425869d0ae7a5dde884deed35fb3600c6`, zero-auth SwiftPM & native `gh release` qualified) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11):** deleted `bajor/unpolar-inference-releases`, `bajor/unpolar-site-releases`, Buildkite pipelines (`bajor/unpolar`, `bajor/unpolar-inference`), `/et/unpolar/*` Entire repos (`unpolar-architecture`, `unpolar`, `unpolar-inference`), and obsolete local clones (`../unpolar-app`, `../unpolar-inference-releases`, `../buildkite-pipelines`) |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` (`f5e4018a...`, PR #11) and generic Apple skills (`5dfc34ff...`, PR #13) merged on `main` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `018`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | `Apple Development` cert + configured `<TeamID>` + paired `iPad Air M3` (USB or LAN) ready; register `app.unpolar.*` App IDs, App Groups, `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link (`065`, [ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) before `018`/`P17`/`062`/`065` |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `066c`, `010`, `017`, `018` | **Ready:** `apple-dev check` passes on external APFS volume, `Xcode 26.6`, `Swift 6.3.3`, `xcrun swift-format 6.3.0`, `swiftlint 0.65.1`, `ruff 0.17.6`, `ninja 1.13.2`, `xcodegen`, `cmake`, `node v25.8.2`, `pnpm 11.9.0`, `uv 0.11.7`, `pyright 1.1.414` |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`M01`–`M06` complete):**

1. **`017a`** *(first ready in README order, `owner_gate: true`)* — *Verify owner-supplied local device-lab and devicectl readiness* (`github.com/bajor/unpolar-architecture`, card [017a](tasks/017a-device-lab-readiness.md)).
2. **`P01`** *(longest critical path, `owner_gate: true`)* — *Create the monorepo, sync architecture and protect the first merge* (`github.com/bajor/unpolar`, card [P01](tasks/P01-monorepo-and-architecture-import.md)).
3. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
4. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).
5. **`066c`** *(`owner_gate: false`)* — *Create the inference repository and its pipeline* (`github.com/bajor/unpolar-inference`, card [066c](tasks/066c-inference-repository.md)).

## Repository & Hardware Notes for Next Session

- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to commit `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1` (with `.github/workflows/hygiene.yml` pinning composite actions to `8e98362d5f7ec2ea68831bc3101bb4aba6088f0c`). Downstream workflows in `P01`, `011`, and `036a` should pin `bajor/github-workflows/.github/workflows/hygiene.yml@c8900ca9b264b6e2b0e16f14fa84e06e940b85b1 # v1.0.0`.
- **Entire GitHub onboarding checklist (learned in `M01`–`M05`):** The Entire GitHub App on `bajor` already has **All repositories** access. For any newly populated or created `github.com/bajor/*` repo (`P01` `unpolar`, `036a` `unpolar-sites`), the owner still needs to: (1) onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`), and (2) in the Entire web UI for `gh/bajor/<repo>`, enable **Trails** and **Merge Gates** (`checks`, `findings`, `up_to_date`; leave `approvals` off for single-owner merges) so `entire trail merge --dry-run --json` enforces CI checks and findings.
- **GitHub Actions `actions/checkout` SHA:** Pin `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (Node 24 native, zero deprecation warnings) and `env -u GH_TOKEN gh ...` when the ambient `GH_TOKEN` lacks `repo`/`workflow` write scopes.
- **GitHub Actions `macos-26` SwiftPM & env-scrub lessons (learned in `M05`):**
  - Never pass `BASE_SHA` via step `env:` when `Makefile` uses `BASE_SHA ?=` (use `PLAN_BASE_SHA` + explicit `BASE_SHA=` on full runs), and scrub `BASE_SHA`, `MAKEFLAGS`, `MFLAGS`, `MAKELEVEL`, `STAGED`, `GITHUB_EVENT_NAME`, `GITHUB_REF`, `GITHUB_STEP_SUMMARY`, and `GITHUB_OUTPUT` in disposable test fixtures.
  - Nested `swift package dump-package` calls inside `swift test` must pass an isolated temporary `--scratch-path` to avoid deadlocking on `.build/.lock` on `macos-26`.
  - Any post-`ci-gate` job (`tag-contract-version`, `release-publish`) whose upstream `ci-gate` aggregates conditionally skipped jobs (`policy-approval`) must guard with `if: ${{ always() && needs.ci-gate.result == 'success' && ... }}` so GitHub Actions does not propagate transitive skips.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. Group M, Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `github.com/bajor/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. Active sibling checkouts after `M06`: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills` (all pointing exclusively to `github.com/bajor/*`).
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone.
