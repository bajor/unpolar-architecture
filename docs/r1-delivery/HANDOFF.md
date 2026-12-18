# R1 Session Handoff

<!-- handoff-state
state: blocked
updated_at_utc: 2026-12-18
active_task: "066d"
active_repo: "github.com/bajor/unpolar-inference"
active_branch: "r1/066d-architecture-diagram-skill"
last_completed: "066l"
-->

## Current Status

- **State:** `blocked` — `066d` (*Architecture-diagram verification skill for the inference repository*, [066d](tasks/066d-inference-architecture-diagram-skill.md)) is implemented, locally verified, pre-push reviewed (Round-2 `VERDICT: PASS`), and published on `github.com/bajor/unpolar-inference` branch `r1/066d-architecture-diagram-skill` (`0deb245869ff453fc16c9a8efb5ba4382b08eec0`, Trail `#86` <https://entire.com/gh/bajor/-/trails/86>, PR `#10` <https://github.com/bajor/unpolar-inference/pull/10>), awaiting maintainer approval on GitHub Environment `protected-paths` (`POL-01` / `SKL-02`) in CI run <https://github.com/bajor/unpolar-inference/actions/runs/50238704008>.
- **Completed R1 implementation cards:** `33` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `007`, `017a`, `018`, `066c`, `066i`, `066k`, `066l`), `87` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** Owner approves `policy-approval` (`protected-paths`) on CI run `50238704008` (<https://github.com/bajor/unpolar-inference/actions/runs/50238704008>), then resume `066d` to wait for `ci-gate`, merge Trail `#86` (`entire trail merge --json`), sync `unpolar-inference` `main`, mark `066d` `Done`, sync `agents/unpolar-inference/AGENTS.md`, and reset `HANDOFF.md` to `idle`.

## Last Completed Ticket

- **Ticket:** `066l` — *Lock simplicity-and-reuse and Apple skills in unpolar-inference* ([066l](tasks/066l-inference-skills-sync.md), Linear `UNP-103`)
- **Repository:** `github.com/bajor/unpolar-inference`
- **Completed at:** `2026-12-18`
- **Merged `main` commit:** `d508e19dd0e5552f9482b2284d97a68231094335` (change <https://entire.com/gh/bajor/-/trails/83/changes/unpolar-inference/9>)
- **Trail:** Trail `#83` (<https://entire.com/gh/bajor/-/trails/83>, PR `#9` <https://github.com/bajor/unpolar-inference/pull/9>)
- **Verification summary:**
  - Synced and locked `simplicity-and-reuse`, `apple-build-verify`, `apple-debug`, `apple-smoke-test`, and `apple-performance` from `github.com/bajor/skills` (`bajor/agents`) `origin/main` commit `3eb58a32bdc836b8926422f46aec9f24bedf7afe` into `.agents/skills/` via `make skills-sync`, keeping `.claude/skills -> ../.agents/skills`, syncing `LICENSES/dimillian-skills-MIT.txt`, registering `dimillian-skills` (`MIT`, `approved`) in `licenses.yaml` (`LIC-01`), and marking the five vendored skills `linguist-vendored` in `.gitattributes`.
  - Hardened `tools/lib/skills_lock.py`, `tools/inference`, and `Makefile`: mandatory per-file `{sha256, mode}` manifest alongside `tree_sha256` (naming both skill and file on 1-byte or executable-bit `100644`/`100755` drift), `--verify-source` in `make check-skills` checking upstream `main` ancestry + tree/manifest parity (rejecting nonexistent commits, non-`main` commits, and re-hashed hand edits; ignoring `SKILLS_SOURCE` when `CI=true`), symlink rejection for destination/skill directories & descendants (`copytree(..., symlinks=True)`), and dangling harness link rejection.
  - Added 13 offline, deterministic, single-aspect native behavioral tests in `tools/tests/test_066l_skills_sync.py` (`@task-066l` B1, B2, A1, both seeded deviations, hand-edit stop condition, `main` ancestry, and manifest/symlink/mode hardening): `make check` & `.githooks/pre-push` PASS (`99/99` Python 3.14 tests, `13/13` `066l` tests on macOS `/usr/bin/python3` 3.9.6, `26/26` Swift Testing cases, `ruff` 0 errors, `pyright` 0 errors, live `make check-skills` & `make check-skills SKILLS_SOURCE=../skills` PASS, `verify_inference_contract.py all` PASS [`total_errors=0`], `verify_performance_sync.py all --branch-safe` PASS [`total_errors=0`]).
  - Live GitHub Actions CI: PR run <https://github.com/bajor/unpolar-inference/actions/runs/50231625470> (**success**, including `protected-paths` maintainer approval, `macos-26` `make check-swift`, and `ci-gate`); post-merge `main` push run <https://github.com/bajor/unpolar-inference/actions/runs/50233562433> triggered on `d508e19dd0e5552f9482b2284d97a68231094335`; 4 rounds of fresh-session independent `claude -p` audits (`13` findings resolved via `entire trail finding`, `0` open), final Round-4 audit **VERDICT: PASS** with zero blocking findings.

## Unfinished Work

- **`066d` on `github.com/bajor/unpolar-inference` (`r1/066d-architecture-diagram-skill`, commit `0deb245869ff453fc16c9a8efb5ba4382b08eec0`):**
  - **Completed:**
    - Implemented deterministic stdlib-only `Package.swift` parser and SVG renderer (`tools/lib/arch_diagram.py`), CLI subcommands (`tools/inference gen-arch-diagram` / `check-arch-diagram`), advisory/nightly `Makefile` targets (`make gen-arch-diagram`, `make check-arch-diagram`, excluded from `make check-fast` and `.githooks/pre-commit` per `ADR-0064`), committed `docs/diagrams/architecture.svg` (`linguist-generated` in `.gitattributes`, zero timestamps, `PURE-01` group strictly `DecisionContract` + `ModelAdmission` derived from `PURE_CORE_ALLOWED_IMPORTS`), `create-verification-skill` project-local skill (`.agents/skills/architecture-diagram/{SKILL.md,features/*.md,scripts/verify_architecture_diagram.py}`), `AGENTS.md` / `README.md` updates, and 8 `@task-066d` inline behavioral tests (`tools/tests/test_066d_architecture_diagram.py`).
    - Verified locally: full `make check` PASS (`107/107` Python 3.14 tests, `26/26` Swift Testing cases, `swift-format`, `swiftlint` 0 violations, `HYG-01` PASS), `8/8` `066d` tests on macOS `/usr/bin/python3` 3.9.6 & with scrubbed `GIT_DIR`, `ruff --ignore-noqa` 0 errors, `pyright --pythonversion 3.9` 0 errors, `make check-arch-diagram` PASS, `verify_architecture_diagram.py all` PASS (SHA-256 `33c9a3bfc1822da9389a98cd3618fcc969d3dc898a83a82e9742120cc68dd962`), `verify_inference_contract.py all` + `--self-test` PASS, `verify_performance_sync.py all --branch-safe` PASS, all 3 `066d-bdd` seeded deviations verified failing on disposable copies, and `@agent` `B5`/`A3` verified in a fresh subagent session on a disposable repo.
    - Independent pre-push review: Round 1 identified 1 blocking finding (advisory-safe unit tests on `Package.swift` drift) + 4 non-blocking improvements, all fixed in `0deb245869ff453fc16c9a8efb5ba4382b08eec0`; Round 2 **VERDICT: PASS** (0 findings).
    - Published Trail `#86` (<https://entire.com/gh/bajor/-/trails/86>, change <https://entire.com/gh/bajor/-/trails/86/changes/unpolar-inference/10>, PR `#10` <https://github.com/bajor/unpolar-inference/pull/10>); automated GitHub Actions jobs in run `50238704008` (`plan`, `policy-gate`, `check-fast-portable`, `hygiene`, and `macos-26` `check-swift`) all **success**.
  - **Remaining after maintainer approval:**
    1. Confirm `policy-approval` and `ci-gate` succeed on run `50238704008`.
    2. Run `entire trail merge --dry-run --json` then `entire trail merge --json` in `../unpolar-inference`, and `git checkout main && git pull --ff-only`.
    3. Mark `docs/r1-delivery/tasks/066d-inference-architecture-diagram-skill.md` `Done` (with merged `main` SHA & trail URL), sync `agents/unpolar-inference/AGENTS.md`, update Linear `[066d]` to `Done`, and reset `HANDOFF.md` to `idle`.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.
- **Post-merge `unpolar-performance` sync note:** `../unpolar-performance` still has pre-existing local edits (`M .agents/skills/refresh-limits/SKILL.md`, `M AGENTS.md`), and `../unpolar-architecture` has pre-existing local edits (`M .agents/skills/implement-next-r1-ticket/SKILL.md`, `M docs/r1-delivery/agent-protocol.md`). Once `../unpolar-performance` is clean, run `refresh-limits` to sync `ADR-0073`, `PERF-R2-01`, and seed `source_commits.unpolar` (`8b0e7b16...`).

## Blockers

- **`066d` merge gate (`POL-01` / `SKL-02`):** GitHub Actions job `maintainer approval for protected paths (POL-01 SKL-02)` is `waiting` on Environment `protected-paths` for PR `#10` (`0deb245869ff453fc16c9a8efb5ba4382b08eec0`, touching `.gitattributes`, `AGENTS.md`, `Makefile`, `tools/**`, `.agents/skills/**`). All automated CI checks (`plan`, `policy-gate`, `check-fast-portable`, `hygiene`, `macos-26` `check-swift`) succeeded.
  - **Action required from owner:** Approve the pending `protected-paths` deployment at <https://github.com/bajor/unpolar-inference/actions/runs/50238704008> (PR <https://github.com/bajor/unpolar-inference/pull/10>, Trail <https://entire.com/gh/bajor/-/trails/86>).

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P10`, `P03c`, 2026-12-17):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `8b0e7b16...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04` + `P01a` + `P03c`, 2026-12-17):** public GitHub repo (`62ae2e74...`, `rebase`-only, live HTTP 200 at <https://bajor.github.io/unpolar-performance/> including first `unpolar` report at <https://bajor.github.io/unpolar-performance/raporty.html>, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05` + `066c` + `066i` + `066k` + `066l`, 2026-12-18):** public GitHub repo (`d508e19d...`, `rebase`-only, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, hardened `PURE-01`, verified `tag-contract-version` on `main`, pre-push `verify-inference-contract` & `verify-performance-sync` skills active, `simplicity-and-reuse` & 4 generic Apple skills locked in `skills.lock.json` with upstream `main`-ancestry verification, Entire mirror + Trails + Merge Gates active) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11)** |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Create in `036a` (`owner_gate: true`):** create public repo (`rebase`-only + `protected-paths` environment + `.github/workflows/ci.yml` publishing native GitHub Releases via `GITHUB_TOKEN`) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`/`P03`/`066l`:** `simplicity-and-reuse` and generic Apple skills merged on `main` and locked in `unpolar` and `unpolar-inference` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, optional `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `P09`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | **iOS Development signing & `group.app.unpolar.shared` ready (2026-12-17):** `UnpolarIOS` + `UnpolarIOSSafariExtension` + `UnpolarIOSUITests` build, sign, install, and run on physical `iPad Air M3`. Still needed before `P17`/`062`/`065`: `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link ([ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018`, `P09` | **Ready (`017a` + `P09`, 2026-12-17):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed, `Swift 6.3.3`, `automationmodetool` enabled without auth, `iPad Air M3` (`iPad15,3`, iPadOS `27.2.1` `24B156`) paired with UI Automation ON |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`33` Done including `066l`):**

1. **`066d`** *(`owner_gate: false`)* — *Architecture-diagram verification skill for the inference repository* (`github.com/bajor/unpolar-inference`, card [066d](tasks/066d-inference-architecture-diagram-skill.md)).
2. **`066g`** *(`owner_gate: false`)* — *Performance report skill for the inference repository* (`github.com/bajor/unpolar-inference`, card [066g](tasks/066g-inference-performance-report-skill.md)).
3. **`015`** *(`owner_gate: false`)* — *Qualify agent-harness safeguards* (`github.com/bajor/unpolar`, card [015](tasks/015-skills-and-harness-safeguards.md)).
4. **`069p`** *(`owner_gate: true`)* — *Sandboxed macOS XPC / `.appex` Metal residency-set and GPU-signal probe* (`github.com/bajor/unpolar-inference`, card [069p](tasks/069p-macos-appex-metal-probe.md)).
5. **`005`** *(`owner_gate: true`)* — *Inference contract and architecture approval* (`github.com/bajor/unpolar-architecture`, card [005](tasks/005-capture-contract-approval.md)).
6. **`036a`** *(`owner_gate: true`)* — *Create the sites repository, SitePlugin contract, plugin.json schema, and GitHub Actions CI* (`github.com/bajor/unpolar-sites`, card [036a](tasks/036a-sites-repository.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run the independent review before every push in a fresh subagent (no prior implementation context); no review after a push, and never external `claude -p`, `agy -p` or `codex`. A red CI is fixed locally, the fix is reviewed, then pushed.
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** For any newly created `github.com/bajor/*` repo (`036a` `unpolar-sites`), onboard the mirror (`entire repo mirror add /gh/bajor/<repo> --cluster aws-eu-central-1.entire.io`) and enable **Trails** + **Merge Gates** (`checks`, `findings`, `up_to_date`).
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
