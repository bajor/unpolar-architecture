# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-11
active_task: null
active_repo: null
active_branch: null
last_completed: "P03a"
-->

## Current Status

- **State:** `idle` — `P03a` is complete (`7d82712e5a2175787293b43612d257812c510d2c`, Trail `#26`, change `unpolar/4`, PR `#4`). `github.com/bajor/unpolar` now defines the authoritative `verification_skills` list in `tools/repo/protected-paths.yaml` (starting with `.agents/skills/simplicity-and-reuse/**` and `.agents/skills/test-unit-review/**`, while retaining `.agents/skills/**` and `skills.lock.json` in `protected_paths` so `POL-01` is never narrowed); enforces `SKL-02` in `tools/repo/policy.py` (`run_policy_gate` unioning `base` + `head` `verification_skills`, and `run_plan` setting `diff_scoped=false` on verification-skill edits) without blocking local `pre-commit` on mixed edits (`ADR-0064`); validates single-source `verification_skills` in `GEN-01` (`check_skill_links` worktree + `--staged`); tags `policy-gate` and `policy-approval` jobs with `SKL-02` in `.github/workflows/ci.yml`; and includes 10 native `@task-P03a` tests (`48/48` total tests passing). `github.com/bajor/unpolar-architecture` remains live and unarchived (`ADR-0067`).
- **Completed R1 implementation cards:** `17` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `001`, `003`, `017a`), `99` `Planned`, `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority:** Proceed to `P03d` (first ready in README order, `owner_gate: false`) or `P07` (longest critical path, `owner_gate: false`), alongside unlocked `P03e` (`owner_gate: false`), `066c` (`owner_gate: false`), `005` (`owner_gate: true`), and `036a` (`owner_gate: true`).

## Last Completed Ticket

- **Ticket:** `P03a` — *Protect verification skills via `POL-01` maintainer review (`SKL-02`)* ([P03a](tasks/P03a-verification-skill-immutability.md), inline spec [P03a-bdd](tasks/P03a-bdd-verification-skill-immutability.md))
- **Repository:** `github.com/bajor/unpolar`
- **Completed at:** `2026-12-11`
- **Merged `main` commit (`github.com/bajor/unpolar`):** `7d82712e5a2175787293b43612d257812c510d2c`
- **Trail / Change:** Trail `#26` (<https://entire.com/gh/bajor/-/trails/26>), change <https://entire.com/gh/bajor/-/trails/26/changes/unpolar/4> (PR <https://github.com/bajor/unpolar/pull/4>)
- **Verification summary:**
  - Added authoritative `verification_skills` list (`.agents/skills/simplicity-and-reuse/**`, `.agents/skills/test-unit-review/**`) to `tools/repo/protected-paths.yaml` while preserving `.agents/skills/**` and `skills.lock.json` in `protected_paths` (aligned with `docs/architecture/20-enforcement.md` `SKL-02` row + section 20.4 and `.github/CODEOWNERS`).
  - Refactored `tools/repo/policy.py` with typed `PolicyConfig`, `load_verification_skill_patterns`, `check_verification_skills_single_source` (wired into `GEN-01` `check_skill_links` for worktree and `--staged`, catching plain and leading-slash duplicates across `.githooks/`, `.github/workflows/`, and `tools/repo/`), `run_policy_gate` matching both `protected_paths` and `base ∪ head` `verification_skills` (emitting `verification_skill=<path>` without blocking local `pre-commit` on mixed edits), and `run_plan` setting `diff_scoped=false` on verification-skill edits; tagged `policy-gate` and `policy-approval` jobs with `SKL-02` in `.github/workflows/ci.yml`.
  - Verified synced `docs/architecture/20-enforcement.md` matches `unpolar-architecture/docs/20-enforcement.md` (`0` diff) and matches the delivered `SKL-02` behavior.
  - Verified locally on final pushed commit `02a026b24db3f7115f883fb9e5201761d8bb1718` (rebase-merged as `7d82712e5a2175787293b43612d257812c510d2c`): `make check` (`GEN-01`, `OWN-01`, `SKL-01`, `DOCS`, `OSS-01`, `48/48` tests [`10 P01 + 11 P02 + 17 P03 + 10 P03a`], `HYG-01: no leaks`, `YAML OK`), `pre-commit` (`make check-fast-staged`), `ruff check --ignore-noqa tools/repo` (0 issues), `pyright --pythonpath .venv/bin/python tools/repo` (`0 errors, 0 warnings`), both `P03a-bdd` seeded deviations failing as specified (independently reproduced in Round 2 review), `simplicity-and-reuse` (`PASS`), and `test-unit-review` (`PASS`, live repo discovery in `A2` with zero tautologies).
  - Verified exact-HEAD GitHub Actions CI run <https://github.com/bajor/unpolar/actions/runs/48843055041> (`success`, all 7 jobs including `policy gate (POL-01 PKG-01 SKL-02)`, `maintainer approval for protected paths (POL-01 PKG-01 SKL-02)`, `actionlint 1.7.12`, and `ci-gate`), `entire trail merge unpolar/4 --dry-run --json` (`mergeable: true`), and 2 rounds of independent fresh-session Claude Code review (Round 1: 3 findings fixed in `02a026b` and resolved; Round 2: 0 code defects, 1 trail-body metadata finding updated and resolved; `Open: 0`, `Resolved: 4`).

## Unfinished Work

- None on active branches.
- **Note for `066c` (next `unpolar-inference` card):** On `M05` push-to-`main` run `48792934635`, `tag-contract-version` (which has `needs: [ci-gate]` and `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`) was skipped because GitHub Actions' implicit `success()` propagates transitive skips from `policy-approval` even across `ci-gate`'s `if: always()`. In `066c` (before `066d` introduces `contract/VERSION`), update `tag-contract-version`'s `if:` in `github.com/bajor/unpolar-inference/.github/workflows/ci.yml` to `if: ${{ always() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}` so `tag-contract-version` executes on every green `main` push.
- **Note for future `bajor/github-workflows` update (non-blocking):** `checks/secrets.sh` in `v1.0.0` runs `gitleaks git .` without `--log-opts=HEAD` when `--base` is omitted, which scans unpushed local `refs/entire/checkpoints/*` refs on repos with local Claude Code checkpoints. `unpolar`'s `tools/repo/governance.py` works around this cleanly by passing the empty root commit (`--base e87e4d7...`, verified with `git diff-tree --root`) when local `refs/entire/` exist.

## Blockers

- None (`state: idle`). `P03d`, `P03e`, `P07` (`github.com/bajor/unpolar`) and `066c` (`github.com/bajor/unpolar-inference`) have `owner_gate: false`; `005` (`github.com/bajor/unpolar-architecture`) and `036a` (`github.com/bajor/unpolar-sites`) carry `owner_gate: true`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`, 2026-12-11):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, Entire mirror + Trails + Merge Gates active); product monorepo `github.com/bajor/unpolar` populated on `main` (`7d82712e...`, `rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths` present with `protection_rules: []` per owner instruction on 2026-12-11 so `policy-gate`/`policy-approval` run without manual pause during R1 delivery, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire mirror `aws-eu-central-1.entire.io` + Trails + Merge Gates active, local capture enabled with `checkpoint_push_disabled: true`) |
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

**Unlocked R1 Backlog (`M01`–`M06`, `017a`, `P01`, `P02`, `P03`, and `P03a` complete):**

1. **`P03d`** *(first ready in README order, `owner_gate: false`)* — *Pre-push performance-sync verification skill (`verify-performance-sync`) for the product repository* (`github.com/bajor/unpolar`, card [P03d](tasks/P03d-product-performance-sync-skill.md)).
2. **`P03e`** *(`owner_gate: false`)* — *Pre-push R1 boundary and anti-drift verification skill (`verify-r1-boundaries`) for the product repository* (`github.com/bajor/unpolar`, card [P03e](tasks/P03e-product-r1-boundary-verification-skill.md)).
3. **`P07`** *(longest critical path, `owner_gate: false`)* — *Give each R1 component a changelog and require entries before a trail* (`github.com/bajor/unpolar`, card [P07](tasks/P07-component-changelogs.md)).
4. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
5. **`066c`** *(`owner_gate: false`)* — *Create the inference repository and its pipeline* (`github.com/bajor/unpolar-inference`, card [066c](tasks/066c-inference-repository.md)).
6. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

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
