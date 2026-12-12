# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-12
active_task: null
active_repo: null
active_branch: null
last_completed: "P15"
-->

## Current Status

- **State:** `idle` — `P15` (*Enforce changelog, scenario, and device evidence in GitHub Actions*, [P15](tasks/P15-github-actions-evidence-gates.md)) is complete, independently verified across 2 rounds (Round 1 `claude-opus-5-5-medium`: 3 findings fixed & resolved; Round 2 `gemini-4-neon-xhigh` fallback after Antigravity Claude quota exhaustion: zero code/test defects, 1 low-severity trail-body metadata finding fixed & resolved; `Open: 0`, `Resolved: 4`), and merged on `github.com/bajor/unpolar` `main` (`213ba57105c519e9107ff699a729f7187f342e0d`).
- **Completed R1 implementation cards:** `23` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03d`, `P03e`, `P07`, `P08`, `P14`, `P15`, `001`, `003`, `017a`), `93` `Planned`, `94` `Merged` (90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+, `16` `Withdrawn`.
- **Immediate priority:** Execute `P16` (*Assemble each release from component versions and changelogs*, `github.com/bajor/unpolar`, first ready in README order, `owner_gate: false`), `007` (*Pin the toolchain and reproducible bootstrap*, `github.com/bajor/unpolar`, `owner_gate: false`), `015` (*Qualify agent-harness safeguards*, `github.com/bajor/unpolar`, `owner_gate: false`), `005` (*Inference contract and architecture approval*, `github.com/bajor/unpolar-architecture`, longest critical path, `owner_gate: true`), or `066c` (*Create the inference repository and its pipeline*, `github.com/bajor/unpolar-inference`, `owner_gate: false`).

## Last Completed Ticket

- **Ticket:** `P15` — *Enforce changelog, scenario, and device evidence in GitHub Actions* ([P15](tasks/P15-github-actions-evidence-gates.md))
- **Repository:** `github.com/bajor/unpolar`
- **Completed at:** `2026-12-12`
- **Merged `main` commit (`github.com/bajor/unpolar`):** `213ba57105c519e9107ff699a729f7187f342e0d`
- **Trail / Change:** Trail `#48` (<https://entire.com/gh/bajor/-/trails/48>), change <https://entire.com/gh/bajor/-/trails/48/changes/unpolar/10> (PR <https://github.com/bajor/unpolar/pull/10>)
- **Observed GitHub Actions setup (`github.com/bajor/unpolar`, recorded `2026-12-12` via GitHub API and in `docs/hooks-and-checks.md`):**
  - Repository merge settings: public, default branch `main`, `allow_rebase_merge: true`, `allow_merge_commit: false`, `allow_squash_merge: false`, `delete_branch_on_merge: true`.
  - Workflows: 1 active workflow — `CI` (`.github/workflows/ci.yml`, ID `450007228`).
  - Branch Ruleset: `#29292824` (`main-protection`, `active`, target `~DEFAULT_BRANCH`), enforcing `deletion`, `non_fast_forward`, `required_linear_history`, `pull_request` (`allowed_merge_methods: ["rebase"]`, `require_extra_approval_for_unattributed_changes: true`), and `required_status_checks` (`strict_required_status_checks_policy: true`, required check `ci-gate`, GitHub Actions integration `15368`).
  - Environments: 1 environment — `protected-paths` (ID `30405190612`, `protection_rules: []` during single-owner R1 delivery).
  - Runners: hosted `ubuntu-latest` / `macos-26` active for PR checks; self-hosted runners count is `0` (`device-lab-floor-mobile` and `device-lab-floor-mac` job templates stay disabled until `017b` provisions self-hosted runners).
- **Verification summary:**
  - Wired exact-commit behavioral evidence (`COMMIT: ${{ github.sha }}` -> `make check-behavioral-coverage BASE_SHA=... COMMIT="$COMMIT"`) and disabled `device-lab-floor-mobile` / `device-lab-floor-mac` job templates into `.github/workflows/ci.yml` + `ci-gate`, added `.github/actionlint.yaml` (`device-lab`, `floor-mobile`, `floor-mac`, `release-signing`), and extended `plan` (`tools/repo/policy.py`) with `docs_only`, `device_lab_eligible`, `device_lab_enabled`, and `run_device_lab`.
  - Added authoritative `tools/repo/device_lab.py` defining `FloorDevice` (`floor-mobile`, `floor-mac`, `ADR-0065`), `WorkflowSurface` (`ci`, `nightly`, `release`), `DEVICE_LAB_ENABLED = False` (activated in `017b`), eligibility rules (`main`/`perf/*`/`bump/*`/`nightly`/`release`, ordinary PRs and `docs-only` excluded per `ADR-0064`), affected-closure `@device` test + delivered workload selection, executable `.venv/bin/python tools/repo check-device-lab --locked ...` wrapped in `tools/device-lock acquire --device <floor-mobile|floor-mac> -- ...`, and strictly fail-closed `run_device_lab` (`PERF-09`).
  - Hardened `tools/repo/hooks_audit.py` to reject any `continue-on-error` on blocking CI jobs/steps, require unconditional `check-changelog` and exact-commit `check-behavioral-coverage`, verify `ci-gate.needs` completeness, reject standalone `verification/history/**` files (`ADR-0064`), and guard `device-lab-*` jobs against template drift.
  - Added 7 native `@task-P15` tests in `tools/repo/tests/test_p15_github_actions_evidence_gates.py` covering `B1`, `B2`, `B4`–`B6`, `A1`, `A2`, real CLI execution of the generated inner lock command, and all three non-tautological seeded deviations.
  - Verified locally on final pushed commit `2f7164ccdf4213ebcc58bac5a1e8f1c92872b4c1` (rebase-merged as `213ba57105c519e9107ff699a729f7187f342e0d`): `make check` (`TEST-01: 151/151`, `CHG-01: OK`, `BDD-01: OK`, `HYG-01: 0 leaks`, `YAML OK`, `ACTIONLINT OK`), `ruff check --ignore-noqa tools/repo/` (`0 errors`), `pyright --pythonpath .venv/bin/python tools/repo/` (`0 errors, 0 warnings`), `ruby -ryaml`, `verify-r1-boundaries` (`PASS`), `verify-performance-sync --branch-safe` (`PASS`), `simplicity-and-reuse` (`doctor OK`, clean commit), `changelog-entry` (`changed_modules=0`), `scenario-coverage` (`7/7` `@task-P15` tests via public boundaries), and strict post-merge `verify_r1_boundaries.py all` + `verify_performance_sync.py all` + `make check-hooks-and-ci` + `make check-workflows` + `make check-changelog` on `main`.
  - Live GitHub Actions & Entire merge-gate evidence:
    - Clean exact-HEAD run (`2f7164cc...`): <https://github.com/bajor/unpolar/actions/runs/48955289181> (`success`, all active jobs passed, `device-lab-*` skipped, `entire trail merge unpolar/10 --dry-run --json` -> `mergeable: true`).
    - Docs-only PR run (disposable PR `#11`, closed & branch deleted): <https://github.com/bajor/unpolar/actions/runs/48952781710> (`success`, `docs_only=true`, `device-lab-*`/`check-workflows`/`policy-approval` skipped).
    - Seeded failure #1 (missing changelog entry, `ef6bbf71...`): <https://github.com/bajor/unpolar/actions/runs/48953156109> (`failure`, `CHG-01` naming `features/consent/CHANGELOG.md`, `ci-gate: failure`, `dry-run` -> `mergeable: false`).
    - Seeded failure #2 (failing linked native behavioral test, `bd1ed7a5...`): <https://github.com/bajor/unpolar/actions/runs/48954827352> (`failure`, `make check-changelog` passed on `[consent-20261212-99]`, `BDD-01` failed on `tools/repo/tests/test_seeded_p15_failure.py` `AssertionError: 1 != 2`, `ci-gate: failure`, `dry-run` -> `mergeable: false`).

## Unfinished Work

- None.
- **Note for `066c` (next `unpolar-inference` card):** On `M05` push-to-`main` run `48792934635`, `tag-contract-version` (which has `needs: [ci-gate]` and `if: github.event_name == 'push' && github.ref == 'refs/heads/main'`) was skipped because GitHub Actions' implicit `success()` propagates transitive skips from `policy-approval` even across `ci-gate`'s `if: always()`. In `066c` (before `066d` introduces `contract/VERSION`), update `tag-contract-version`'s `if:` in `github.com/bajor/unpolar-inference/.github/workflows/ci.yml` to `if: ${{ always() && needs.ci-gate.result == 'success' && github.event_name == 'push' && github.ref == 'refs/heads/main' }}` so `tag-contract-version` executes on every green `main` push.
- **Note for future `bajor/github-workflows` update (non-blocking):** `checks/secrets.sh` in `v1.0.0` runs `gitleaks git .` without `--log-opts=HEAD` when `--base` is omitted, which scans unpushed local `refs/entire/checkpoints/*` refs on repos with local checkpoints. `unpolar`'s `tools/repo/governance.py` works around this cleanly by passing the empty root commit (`--base e87e4d7...`, verified with `git diff-tree --root`) when local `refs/entire/` exist.

## Blockers

- None.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`, 2026-12-11):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>, Entire mirror + Trails + Merge Gates active); product monorepo `github.com/bajor/unpolar` populated on `main` (`213ba571...`, `rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths` present with `protection_rules: []` per owner instruction on 2026-12-11 so `policy-gate`/`policy-approval` run without manual pause during R1 delivery, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire mirror `aws-eu-central-1.entire.io` + Trails + Merge Gates active, local capture enabled with `checkpoint_push_disabled: true`) |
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

**Unlocked R1 Backlog (`M01`–`M06`, `017a`, `P01`, `P02`, `P03`, `P03a`, `P03d`, `P03e`, `P07`, `P08`, `P14`, and `P15` complete):**

1. **`P16`** *(first ready in README order, `owner_gate: false`)* — *Assemble each release from component versions and changelogs* (`github.com/bajor/unpolar`, card [P16](tasks/P16-release-manifest-and-notes.md)).
2. **`007`** *(`owner_gate: false`)* — *Pin the toolchain and reproducible bootstrap* (`github.com/bajor/unpolar`, card [007](tasks/007-reproducible-bootstrap.md)).
3. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
4. **`005`** *(longest critical path, `owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
5. **`066c`** *(`owner_gate: false`)* — *Create the inference repository and its pipeline* (`github.com/bajor/unpolar-inference`, card [066c](tasks/066c-inference-repository.md)).
6. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Independent code review policy (updated 2026-12-11):** Never invoke external `claude` (`claude -p`) or `codex` CLIs (the owner no longer holds external Claude Code or Codex subscriptions). Run fresh-session independent reviews using Antigravity's built-in models (default `claude-opus-5-5-medium`, falling back to `claude-sonnet-5-5-medium` or another model from `agy models`) via local `ConversationService/CreateConversation` inside Antigravity or `agy --model claude-opus-5-5-medium -p "..."` outside the Antigravity language server.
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
