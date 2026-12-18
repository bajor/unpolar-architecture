# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-18
active_task: null
active_repo: null
active_branch: null
last_completed: "005"
-->

## Current Status

- **State:** `idle` — `005` (*Inference contract and architecture approval*, [005](tasks/005-capture-contract-approval.md)) is merged on `github.com/bajor/unpolar-architecture` `main` (`283b03b34cfecf5858c9b152a388d01de5f82d8c`).
- **Architecture approval [user requirement, 2026-12-18 UTC]:** Architecture approved for R1 product work by the owner on 2026-12-18 UTC at commit `283b03b34cfecf5858c9b152a388d01de5f82d8c` (identity: the record in [README.md](README.md) plus the merge of PR `#59` / Trail `#99` on `main`, run by the agent with `entire trail merge` on the owner's explicit instruction of 2026-12-18). The R1 / R2 Free boundary of [section 25.4](../25-roadmap.md#254-releases-after-bootstrap) is final for R1; ADR-0055, ADR-0058, ADR-0059, ADR-0062, ADR-0063, ADR-0071 and ADR-0072 are `Accepted`. Not authorized: archiving `unpolar-architecture` (ADR-0067), an external TestFlight beta or App Store release (ADR-0069).
- **Completed R1 implementation cards:** `38` `Done` (`M01`, `M02`, `M03`, `M04`, `M05`, `M06`, `P00`, `P00a`, `P00b` [historical, superseded by `M02`], `P01a`, `P01`, `P02`, `P03`, `P03a`, `P03c`, `P03d`, `P03e`, `P07`, `P08`, `P09`, `P10`, `P14`, `P15`, `P16`, `001`, `003`, `005`, `007`, `015`, `017a`, `018`, `036a`, `066c`, `066d`, `066g`, `066i`, `066k`, `066l`), `82` `Planned`, `98` `Merged` (94 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`), `61` `Deferred` for R2+ (including `PERF-R2-01`), `16` `Withdrawn`.
- **Immediate priority:** `005` unlocked `066` (*Model artifact contract*, `github.com/bajor/unpolar-inference`, no owner gate; now first on the critical path) and `026c` (`owner_gate: true`: confirm the locked `1,200`-char / `2,400`-B window and the EN/PL starter defaults before `008`).

## Last Completed Ticket

- **Ticket:** `005` — *Inference contract and architecture approval* ([005](tasks/005-capture-contract-approval.md), inline spec [005-bdd](tasks/005-bdd-capture-contract-approval.md))
- **Repository:** `github.com/bajor/unpolar-architecture`
- **Completed at:** `2026-12-18`
- **Merged `main` commit:** `283b03b34cfecf5858c9b152a388d01de5f82d8c` (Trail `#99` <https://entire.com/gh/bajor/-/trails/99/changes/unpolar-architecture/59>, PR `#59` <https://github.com/bajor/unpolar-architecture/pull/59>, `ci-gate` **success**)
- **Verification summary:**
  - Owner decisions recorded from the iPad review of 2026-12-18: (1) R1 / R2 Free boundary final for R1; (2) seven ADRs `Proposed` -> `Accepted` (frontmatter only); (3) approval identity = the README record plus the merge on `main`.
  - Step 3 scan of R1-facing text (31.5 agreement, 31.6 Terms/Privacy Policy, docs/06 status table, `LEGAL-01`, `FREE-01`, sections 01, 07, 25): no R1 status, notice or document claims collection, capture sync, export or training (`B2`). `B1`: the section 09 window is model-independent and steps 1–2 stay deferred to R2 Free.
  - `verify_architecture.py all` PASS, `next_ticket.py --check` OK (295 cards, 0 errors), `verify_performance_sync.py all --branch-safe` PASS (7 watched `docs/adr/` changes deferred to post-merge `refresh-limits`). Seeded deviations: a broken anchor in the README record fails `links` (`A2`); a seeded R1 notice "stores your browsing history" is caught by the R1 claim scan (`B2`).
  - Pre-push fresh-subagent review: Round 1 `VERDICT: PASS` with 3 minor findings (ADR links, full stale-label list, rebase), all fixed; Round 2 and post-rebase Round 3 (onto `1e834c8`, ADR-0074, R1 unchanged) `VERDICT: PASS`.

## Unfinished Work

- **`refresh-limits` pending in `github.com/bajor/unpolar-performance`:** `283b03b` changed 7 watched `docs/adr/` files. At handoff time, PR `#10` (`docs/refresh-limits-adr-0074`, another session) was open there; refresh to the `main` commit that includes `283b03b` after it lands, then run strict `verify_performance_sync.py all` on `main`.
- **R2 labelling drift reported by `005` (not R1 claims, outside its scope):** these lines still call collection "R2+ Premium", while [ADR-0071](../adr/0071-r2-custom-model-import-and-free-local-collection-export.md) (now `Accepted`) puts opt-in collection, capture sync and self-export in R2 Free: `docs/06-plugin-architecture.md` (status wording rule, "On, with no filter" and "Collection not on" rules, "Fresh install, allowed" scenario), `docs/specs/state-freshness-contract.yaml` (pre-commit authority check `mechanism`), `docs/07-module-catalog-contracts.md` (introduction; `PAIR-01`/`DATA-01`/`CFG-01` line), `docs/20-enforcement.md` (`PERF-07`, `PRIV-01`, `FILTER-01`, `LEGAL-01` rows). Fix them in R2 card [COL-01](../r2-delivery/tasks/COL-01-reconcile-free-collection-and-export-boundary.md) or a separate docs change.
- **Recommended owner action:** Run the early owner TestFlight canary (`33.12`) to confirm `UIRequiredDeviceCapabilities = [iphone-performance-gaming-tier]` installs cleanly on `iPad Air M3` ahead of `P17`'s mandatory release gate ([ADR-0026](../adr/0026-app-store-device-restriction.md)).
- **Pre-`072m` qualification note:** Before implementing `072m`, qualify on macOS 26 whether a sandboxed Safari Web Extension (`.appex`) can establish `NSXPCConnection` directly to an XPC service embedded inside the containing app's `Contents/XPCServices/` or whether `SMAppService` / Mach service lookup is required across the `.appex` sandbox boundary.

## Blockers

- None.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-architecture` | `M01`, `M06`, `005`, `017a` | **Done (`M01`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29269934` requiring `ci-gate`, Entire GitHub App enabled on **All repositories**, Trails + Merge Gates (`checks`, `findings`, `up_to_date`) active; remains permanently live and unarchived (`ADR-0067`) |
| `github.com/bajor/github-workflows` | `M02`, `M05`, `P01`, `011`, `036a` | **Done (`M02`, 2026-12-11):** public GitHub repo (`rebase`-only, `delete_branch_on_merge: true`), Ruleset `#29274493` requiring `ci-gate`, Entire mirror + Trails + Merge Gates active, annotated tag `v1.0.0` (`c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`) published on green `main` |
| `github.com/bajor/unpolar-website` & `github.com/bajor/unpolar` | `M03`, `P01`, `P02`+, `061b`–`061d`, `062`, `065` | **Done (`M03` + `P01`–`P16`, `015`, 2026-12-18):** website at `github.com/bajor/unpolar-website` (`60bfde14...`, live HTTP 200 at <https://bajor.github.io/unpolar-website/>); product monorepo `github.com/bajor/unpolar` at `bee13901...` (`rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29292824` requiring `ci-gate` + linear history, Entire Trails + Merge Gates active, `Claude Code`/`Codex`/`Antigravity` project-local safeguards active) |
| `github.com/bajor/unpolar-performance` | `M04`, `P03c`, `P03d`, `036d`, `066g`, `066i` | **Done (`M04` + `P01a` + `P03c` + `066g`, 2026-12-18):** public GitHub repo (`a8c10e03...`, `rebase`-only, live HTTP 200 at <https://bajor.github.io/unpolar-performance/> including initial `unpolar` and `unpolar-inference` reports at <https://bajor.github.io/unpolar-performance/raporty.html>, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/unpolar-inference` | `M05`, `066c`–`078b`, `071a`, `072a`, `078c` | **Done (`M05` + `066c` + `066d` + `066g` + `066i` + `066k` + `066l`, 2026-12-18):** public GitHub repo (`a6a29010...`, `rebase`-only, Environment `protected-paths`, Branch Ruleset `#29281093` requiring `ci-gate`, hardened `PURE-01`, verified `tag-contract-version` on `main`, pre-push `verify-inference-contract` & `verify-performance-sync` skills + advisory `architecture-diagram` (`DIAG-01`) and `perf-report` (`PERF-12`) skills active, `simplicity-and-reuse` & 4 generic Apple skills locked in `skills.lock.json` with upstream `main`-ancestry verification, Entire mirror + Trails + Merge Gates active) |
| Retire Buildkite, `et/unpolar/*`, and `*-releases` mirrors | `M06` | **Done (`M06`, 2026-12-11)** |
| `github.com/bajor/unpolar-sites` | `036a`–`036g`, `045`, `037`, `045a` | **Done (`036a`, 2026-12-18):** public Apache-2.0 repo (`a2068340...`, `rebase`-only, `delete_branch_on_merge: true`, Environment `protected-paths`, Branch Ruleset `#29900521` requiring `ci-gate` + linear history, `@unpolar/sites-contract` `VERSION = 1`, `plugin.json` `SITE-01` validator, green Stage-`S` CI on `ubuntu-latest` `main`, Entire mirror + Trails + Merge Gates active) |
| `github.com/bajor/skills` (`bajor/agents`) | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`/`P03`/`066l`:** `simplicity-and-reuse` and generic Apple skills merged on `main` and locked in `unpolar` and `unpolar-inference`; `036f` locks `simplicity-and-reuse` in `unpolar-sites` |
| Self-hosted GitHub Actions runners (`device-lab`, `release-signing`) | `017b`, `017c`, `P17`, `063`, `078a`, `079` | Provision self-hosted `device-lab` (`floor-mobile`, optional `floor-mac`) runners in `017b` and isolated `release-signing` Mac (Environment `release-signing`, `main`/tags only) in `017c` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `P09`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | **iOS Development signing & `group.app.unpolar.shared` ready (2026-12-17):** `UnpolarIOS` + `UnpolarIOSSafariExtension` + `UnpolarIOSUITests` build, sign, install, and run on physical `iPad Air M3`. Still needed before `P17`/`062`/`065`: `Apple Distribution` cert, App Store Connect records, and TestFlight External Beta group/invitation link ([ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md)) |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` and complete signoff on `r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `017a`, `066c`, `010`, `017`, `018`, `P09` | **Ready (`017a` + `P09`, 2026-12-17):** `apple-dev check` passes on external APFS volume, `Xcode 26.6 (17F113)` with `macosx26.5` + `iOS 26.5 (23F77)` installed, `Swift 6.3.3`, `automationmodetool` enabled without auth, `iPad Air M3` (`iPad15,3`, iPadOS `27.2.1` `24B156`) paired with UI Automation ON |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state.

**Unlocked R1 Backlog (`38` Done including `005`; `5` non-`owner_gate` cards ready plus `2` `owner_gate` critical-path cards):**

1. **`066`** — *Model artifact contract* (`github.com/bajor/unpolar-inference`, card [066](tasks/066-model-artifact-contract.md)); first on the critical path.
2. **`026c`** *(`owner_gate: true`)* — *Confirm R1 storage bounds and EN/PL starter filter defaults* (`github.com/bajor/unpolar-architecture`, card [026c](tasks/026c-collection-decisions.md)); unblocks `008`.
3. **`069p`** *(`owner_gate: true`)* — *Sandboxed macOS XPC / `.appex` Metal residency-set and GPU-signal probe* (`github.com/bajor/unpolar-inference`, card [069p](tasks/069p-macos-appex-metal-probe.md)).
4. **`036d`** — *Pre-push performance-sync verification skill (`verify-performance-sync`) for the sites repository* (`github.com/bajor/unpolar-sites`, card [036d](tasks/036d-sites-performance-sync-skill.md)).
5. **`036e`** — *Pre-push contract, manifest, purity, and R1-scope verification skill (`verify-sites-contract`) for the sites repository* (`github.com/bajor/unpolar-sites`, card [036e](tasks/036e-sites-contract-verification-skill.md)).
6. **`036f`** — *Lock simplicity-and-reuse skill in unpolar-sites* (`github.com/bajor/unpolar-sites`, card [036f](tasks/036f-sites-skills-sync.md)).
7. **`036b`** — *Architecture-diagram verification skill for the sites repository* (`github.com/bajor/unpolar-sites`, card [036b](tasks/036b-sites-architecture-diagram-skill.md)).

## Repository & Hardware Notes for Next Session

- **Physical device & R1 perf policy (`ADR-0065`, `ADR-0073`):** Physical `PERF-09` and `perf-check` runs in R1 require **only `floor-mobile` (`iPad Air M3`, `iPad15,3`)**, connected via USB or local network (never an iPhone or Simulator). `floor-mac` is optional for R1 `PERF-09` / `perf-check` while macOS Debug unit + UI tests continue in GitHub Actions `macos-26` CI (and locally when unlocked). R1 slowdown deltas past `max_regression_pct` are informational (requiring `cause` attribution; never blocking merge); merge-blocking enforcement on larger slowdowns past `max_regression_pct` moves to R2 card [PERF-R2-01](../r2-delivery/tasks/PERF-R2-01-blocking-regression-gate.md).
- **Advisory `perf-report` (`P03c`, `066g`, `PERF-12`):** Run `.agents/skills/perf-report/SKILL.md` on a manual/weekly advisory cadence or after optimization pushes, verified via `make check-perf-reports` (never blocking local `pre-push` or GitHub Actions PR builds).
- **Independent code review policy:** Run the independent review before every push in a fresh subagent (no prior implementation context); no review after a push, and never external `claude -p`, `agy -p` or `codex`. A red CI is fixed locally, the fix is reviewed, then pushed.
- **Shared `HYG-01` pin (`M02`):** `github.com/bajor/github-workflows` annotated tag `v1.0.0` resolves to `c8900ca9b264b6e2b0e16f14fa84e06e940b85b1`. Always execute `checks/repo-hygiene.sh` and `checks/secrets.sh` via `bash`.
- **Entire GitHub onboarding checklist:** All active R1 `github.com/bajor/*` repositories (`unpolar-architecture`, `github-workflows`, `unpolar-website`, `unpolar`, `unpolar-performance`, `unpolar-inference`, `unpolar-sites`) now have Entire mirrors (`aws-eu-central-1.entire.io`), Trails, and Merge Gates (`checks`, `findings`, `up_to_date`) active.
- **Live orchestrator policy (`ADR-0067`, `ADR-0070`):** Never archive `unpolar-architecture`. `github.com/bajor/unpolar` syncs `docs/architecture/` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Match target repositories by `git remote -v`, not directory name. Active sibling checkouts: `../unpolar-architecture`, `../unpolar`, `../unpolar-website`, `../unpolar-inference`, `../unpolar-sites`, `../unpolar-performance`, `../github-workflows`, and `../skills`.
