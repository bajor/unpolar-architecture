# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-10
active_task: null
active_repo: null
active_branch: null
last_completed: "P00a"
-->

## Current Status

- **State:** `idle` (`P00a` merged cleanly to `github.com/bajor/skills` `main`; `unpolar-architecture` remains permanently alive as the project-wide orchestrator per `ADR-0067`, and `et/unpolar/unpolar-sites` is active in R1 for `x` and `instagram` via `github.com/bajor/unpolar-site-releases` per `ADR-0068`).
- **Completed R1 implementation cards:** `2` (`2` `Done` [`P00`, `P00a`], `108` `Planned`, `94` `Merged` [90 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`], `61` `Deferred` for R2+, `16` `Withdrawn`).
- **Pending architecture handoff notes:** Pre-implementation environment is provisioned; `github.com/bajor/unpolar-performance` is kept in sync via `refresh-limits` and guarded by `.agents/skills/verify-performance-sync/` before every push; cards `P03d` (`et/unpolar/unpolar`), `036d` (`et/unpolar/unpolar-sites`), and `066i` (`et/unpolar/unpolar-inference`) propagate the same pre-push gate to the target implementation repositories.

## Last Completed Ticket

- **Ticket:** `P00a` — *Migrate the four generic Apple verification skills into `bajor/skills`* ([P00a](tasks/P00a-migrate-generic-apple-skills.md))
- **Repository:** `github.com/bajor/skills` (`bajor/agents`)
- **Completed at:** `2026-12-10`
- **Merged `main` commit:** `5dfc34ff266e911534d804a1ae7e084c9d66ac22`
- **PR:** `https://github.com/bajor/agents/pull/13` (rebase-merged; migrated `skills/apple-build-verify`, `skills/apple-debug`, `skills/apple-performance`, and `skills/apple-smoke-test` with upstream `Dimillian/Skills@05ba982bfeb0d77d3c97d4542b0ee15034d05f84` MIT provenance and grouped SHA-256 hashes in `catalog.json`; superseded `bajor/tools-configs` draft PRs `#86`, `#91`, `#92` confirmed `CLOSED`)
- **Verification summary:** `ruff check tests skills/simplicity-and-reuse/scripts` (`All checks passed!`), `python3 -B -m unittest discover -s tests -v` (`34/34 OK`, including 12 single-behavior `@task-P00a` tests covering `B1`, `B2`, `B3`, `A1`, and seeded deviations for missing provenance, missing `LICENSE`, app module path, and device UDID), `simplicity-and-reuse` `inspect_diff.py doctor` & `scope` on clean `HEAD` (`[doctor] OK`, `0` unresolved findings), GitHub Actions `secret-scanning` (`6/6 SUCCESS`), and independent fresh-session code review `APPROVED` (`0` blocking findings; `claude` CLI hit its session rate limit resetting `12:40am Europe/Warsaw`, so fresh-session review ran in a clean Antigravity subagent session per `agent-protocol.md`).

## Unfinished Work / Partial Progress

None.

## Blockers / Owner Decisions Required Before First Implementation PRs

- `P00` (`github.com/bajor/skills` / `bajor/agents`): **Done** (`f5e4018a011754cd7bd904426cde5cda65cf0ef4`, PR #11). Unblocks `P01` (subject to `P01`'s `owner_gate: true`).
- `P00a` (`github.com/bajor/skills` / `bajor/agents`): **Done** (`5dfc34ff266e911534d804a1ae7e084c9d66ac22`, PR #13). All four generic Apple skills (`apple-build-verify`, `apple-debug`, `apple-smoke-test`, `apple-performance`) are merged on `bajor/skills` `main` and ready for `P03` / `066l`.
- `P00b` (`github.com/bajor/buildkite-pipelines`): Ready immediately on Day 1 in parallel with `P00`/`P00a`/`P01a`/`001`. Publishes staged repository hygiene (`--staged`, `gitleaks`) in `buildkite-pipelines#v1.6.0` (blocks `011`, `036a`, and `066c`).
- `P01a` (`github.com/bajor/unpolar-performance`): Ready immediately on Day 1. Qualifies `unpolar-performance` multi-repo report chains (`PERF-12`).
- `001` (`et/unpolar/unpolar-architecture`): Ready immediately on Day 1 inside this live orchestrator repo (`ADR-0067`); starts Group A (`001 -> 003 -> 005 -> 026c`) without waiting for Group P.
- `005` (`et/unpolar/unpolar-architecture`): Human architecture approval gate in Group A (`001 -> 003 -> 005 -> 026c`, 3rd card of Group A before `026c`) gating both `008` in `et/unpolar/unpolar` (via `026c`) and `066` in `et/unpolar/unpolar-inference`.
- `017a` (`et/unpolar/unpolar-architecture`): Ready immediately on Day 1 as an independent root (`ADR-0065`/`ADR-0067`) in parallel with `P00`, `P00a`, `P00b`, `P01a`, and `001`; verifies local `iPad Air M3` + `floor-mac`, `Mac Development` signing, and OS lockfile before `069p`, `020a`, `030`, and `P09`.
- `P01` (`et/unpolar/unpolar`): Dependency `P00` is **Done** (`f5e4018a011754cd7bd904426cde5cda65cf0ef4`). Repository `et/unpolar/unpolar` is already created (`visibility: public`) and pre-cloned to `../unpolar-app` (`sync-architecture` syncs `architecture.lock.json` there); confirm the owner's authorization gate (`owner_gate: true`) before the first push populating it.
- `036a` (`et/unpolar/unpolar-sites`): Starts right after `P00b` (`github.com/bajor/buildkite-pipelines#v1.6.0`). Confirm `et/unpolar/unpolar-sites` creation/clone and Buildkite `unpolar-sites` (`linux-small`) setup under `owner_gate: true` (`036g` later initializes fast-forward mirroring and GitHub Releases on existing `github.com/bajor/unpolar-site-releases`).
- `066c` (`et/unpolar/unpolar-inference`): Starts right after `P00b` (`github.com/bajor/buildkite-pipelines#v1.6.0`). Repository `/et/unpolar/unpolar-inference` is created (`visibility: public`) and pre-cloned to `../unpolar-inference`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-inference-releases` | `066c`, `069`, `071`, `078`, `078b`, `071a`, `072a`, `078c` | **Ready:** public repo exists (`push: true`), cloned to `../unpolar-inference-releases` (confirm active `GH_TOKEN` PAT has `Contents: write` for `gh release create`, or unset `GH_TOKEN` to use `repo`-scoped keyring token) |
| `github.com/bajor/unpolar-site-releases` | `036g`, `037`, `045`, `045a`, `063`, `P16` | **Ready:** public GitHub repository created (`git@github.com:bajor/unpolar-site-releases.git`, singular `site`); confirm `gh release create` write access before `036g` |
| `et/unpolar/unpolar` & `et/unpolar/unpolar-inference` | `P01`, `066c` | **Pre-provisioned (`P01` awaits owner push confirmation):** both created in `et/unpolar`, set `visibility: public`, and pre-cloned to `../unpolar-app` and `../unpolar-inference` |
| `et/unpolar/unpolar-sites` | `036a`–`036g`, `045` | **Create before `036a` (`owner_gate: true`):** create `et/unpolar/unpolar-sites` (`visibility: public`) and configure Buildkite pipeline `unpolar-sites` (`provider: entire`, `Default cluster`, hosted `linux-small` queue) |
| `github.com/bajor/skills` (`bajor/agents`) & `bajor/tools-configs` PRs #86/#91/#92 | `P00`, `P00a`, `P03`, `036f`, `066l` | **Done for `P00`/`P00a`:** `simplicity-and-reuse` (`f5e4018a011754cd7bd904426cde5cda65cf0ef4`, PR #11) and the four generic Apple skills (`5dfc34ff266e911534d804a1ae7e084c9d66ac22`, PR #13) are merged on `bajor/skills` `main`; superseded `bajor/tools-configs` PRs #86/#91/#92 are `CLOSED` |
| `github.com/bajor/buildkite-pipelines` | `P00b`, `011`, `036a`, `066c`, `steps.example.yml` | **Ready:** exists with tags up to `v1.5.0`, cloned to `../buildkite-pipelines` |
| Buildkite CLI / org / pipelines / `device-lab` agent | `P01`, `007`, `017b`, `017c`, `P15`, `P17`, `036a`, `066c`, `078a`, `079` | **Partially ready:** `bk` authenticated (`org: bajor`, OAuth CLI token ~1 h TTL — only affects manual CLI queries such as `bk build list`; Buildkite ↔ Entire push triggers run automatically without CLI auth), Buildkite pipelines `unpolar` and `unpolar-inference` created (`provider: entire`, `Default cluster`), add `unpolar-sites` (`provider: entire`, `linux-small`), `buildkite-agent 3.138.3` installed; hosted `Default cluster` queue keys are `linux-small`/`linux-medium`/`macos-26-medium`, etc. — add self-hosted `device-lab` (`017b`) and isolated `release` (`017c`) queues and agent token before those cards |
| CI write credentials (Entire & GitHub mirror) | `036g`, `078b`, `078c` | Configure Entire write token/key for `036g` / `078b` release-tag pushes and `078c` automated `bump/*` trail creation, plus a GitHub deploy key/PAT (`Contents: write`) for `036g` mirroring `main` + tags to `github.com/bajor/unpolar-site-releases` and `078b` mirroring to `github.com/bajor/unpolar-inference-releases` |
| Apple Developer Portal & App Store Connect | `017a`, `069p`, `018`, `020a`, `031`, `017c`, `P17`, `062`, `062a`, `065` | `Apple Development` cert + configured `<TeamID>` / `$(TeamIdentifierPrefix)` (from Xcode provisioning profiles, with `Mac Development` needed earliest in `017a`/`069p`) + paired `iPad Air M3` (via USB cable or local network) ready; register `app.unpolar.*` App IDs, platform App Groups (`group.app.unpolar.shared` iOS/iPadOS, `<TeamID>.app.unpolar.shared` / `$(TeamIdentifierPrefix)app.unpolar.shared` macOS), `Apple Distribution` cert, App Store Connect records, TestFlight External Beta group and public invitation link configuration (`065`, [ADR-0069](../adr/0069-r1-testflight-beta-and-website-invitations.md); EU DSA Art. 30–31 storefront declaration waits for post-R1 App Store submission) before `018`/`P17`/`062`/`065`; execute the recommended early `018:81-85` TestFlight capability canary (`33.12`) right after `018` |
| Owner legal identity & §31.9 signoff | `041`, `062`, `065` | Supply owner legal identity & contact details before `041` (Terms/Privacy Policy) and complete owner signoff on `platform/apple/shared/legal/r1-free-release-assessment.yaml` (§31.9, `LEGAL-01`) before `062` |
| Local `xcodebuild` / toolchain & external volume | `066c`, `010`, `017`, `018` | **Ready:** `apple-dev check` passes on the configured external APFS volume (`283.5 GiB` free), `Xcode 26.6`, `Swift 6.3.3`, `xcrun swift-format 6.3.0`, `swiftlint 0.65.1`, `ruff 0.17.6`, `ninja 1.13.2`, `xcodegen`, `cmake`, `node v25.8.2`, `pnpm 11.9.0`, `uv 0.11.7`, `pyright 1.1.414` |
| `github.com/bajor/unpolar` (`../unpolar`) | `061b`, `061c`, `061d`, `062`, `065` | Exists; note local `../unpolar` checkout is currently on `demo-select-answers-to-see` (keep separate from `../unpolar-app` and branch from `main` cleanly) |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --critical-path --json` for live DAG state (using `--critical-path` avoids starving low-slack parallel roots such as `001` and `P00b`).

**Recommended Day-1 Bootstrap Priority Order (Anti-Drift First):**

1. **Parallel Day-1 entry points (6 roots):** `P00` + `P00a` + `P00b` + `P01a` + `017a` + `001` (`036a` and `066c` both start right after `P00b`; `017a` unblocks `069p` and `020a`/`030` independently of `P00`/`P01`).
2. **Sites anti-drift & release gates before plugins/catalog:** run `036a -> (036d [after 036a + P01a] || 036e || 036f [after 036a + P00]) -> 036g` before `037` (`unpolar`) and `045` (`unpolar-sites`).
3. **Inference anti-drift & skill gates before engine code:** run `066k` (`verify-inference-contract`) and `066i` (`verify-performance-sync`, after `066c` + Day-1 `P01a`) to unblock `066`, `066l` (locked generic skills after `066c` + `P00` + `P00a`) and `069p` (sandboxed macOS `.appex` Metal probe after `017a` + `066k` + `066i`) to unblock `069`.
4. **Product anti-drift gates before features:** run `P01 -> P02 -> P03 -> P03a -> (P07 -> P08 || P03d [after P03a + P01a] || P03e [after P03a])` before product feature work (`007+`); `061c` (`verify-website-sync`) runs right after `061a` before `061d`/`061b`/`062`.

Current ready tickets (`next_ticket.py --critical-path --json`, 5 ready):

1. **`P01`** — *Create the monorepo, sync architecture and protect the first merge* (`et/unpolar/unpolar`, `owner_gate: true`, card [P01](tasks/P01-monorepo-and-architecture-import.md), inline spec [P01-bdd](tasks/P01-bdd-monorepo-and-architecture-import.md))
2. **`001`** — *Define the executable R1 delivery contract* (`et/unpolar/unpolar-architecture`, card [001](tasks/001-r1-delivery-contract.md), inline spec [001-bdd](tasks/001-bdd-r1-delivery-contract.md))
3. **`P00b`** — *Publish staged repository hygiene checks in buildkite-pipelines* (`github.com/bajor/buildkite-pipelines`, card [P00b](tasks/P00b-buildkite-pipelines-staged-hygiene.md))
4. **`P01a`** — *Hold each repository's performance reports in unpolar-performance* (`github.com/bajor/unpolar-performance`, card [P01a](tasks/P01a-performance-reports-for-every-repository.md), inline spec [P01a-bdd](tasks/P01a-bdd-performance-reports-for-every-repository.md))
5. **`017a`** — *Verify owner-supplied local device-lab and devicectl readiness* (`et/unpolar/unpolar-architecture`, `owner_gate: true`, card [017a](tasks/017a-device-lab-readiness.md), inline spec [017a-bdd](tasks/017a-bdd-device-lab-readiness.md))

## Repository & Hardware Notes for Next Session

- **Live orchestrator policy (`ADR-0067`):** Never archive `et/unpolar/unpolar-architecture`. Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `et/unpolar/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. For example, a sibling `../unpolar` directory pointing to `github.com/bajor/unpolar` is the **project website** repository (cards `061b`–`061d`, `062`, `065`), NOT the product monorepo `et/unpolar/unpolar`.
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)**, connected **either via USB cable or over the local network** (`devicectl` / Xcode wireless debugging — never require USB-only cabling, except unplugged local-network runs for battery/Power Profiler), for physical iOS/iPadOS verification. Do not run tests on an iPhone; stop and escalate if a card explicitly requires iPhone hardware evidence or if the iPad Air M3 is unavailable (iOS Simulator is allowed for screenshot layout checks in `P12`).
