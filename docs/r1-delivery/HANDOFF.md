# R1 Session Handoff

<!-- handoff-state
state: idle
updated_at_utc: 2026-12-10
active_task: null
active_repo: null
active_branch: null
last_completed: null
-->

## Current Status

- **State:** `idle` (pre-implementation architecture hardening reconciled under `ADR-0067`; `unpolar-architecture` remains permanently alive as the project-wide orchestrator).
- **Completed R1 implementation cards:** `0` (`97` `Planned`, `93` `Merged` [89 inline `-bdd` specs + 4 merged redirects `006`/`014`/`024`/`026b`], `64` `Deferred` for R2+, `16` `Withdrawn`).
- **Pending architecture handoff notes:** `github.com/bajor/unpolar-performance` is synced to `86f9140` (commit `55a19e7`) and guarded by `.agents/skills/verify-performance-sync/` before every push; cards `P03d` (`et/unpolar/unpolar`) and `066i` (`et/unpolar/unpolar-inference`) propagate the same pre-push gate to the target implementation repositories.

## Last Completed Ticket

None yet. No R1 implementation card has started.

## Unfinished Work / Partial Progress

None.

## Blockers / Owner Decisions Required Before First Implementation PRs

- `P00` (`github.com/bajor/skills` / `bajor/agents`): Ready immediately on Day 1. No prerequisite cards; read `skills/create-verification-skill/SKILL.md` from the cloned `bajor/skills` (`bajor/agents`) checkout.
- `P00a` (`github.com/bajor/skills` / `bajor/agents`): Ready immediately on Day 1 in parallel with `P00`. Migrates the 4 Apple skills from `bajor/tools-configs` PRs #86/#91/#92 into `bajor/skills`.
- `P01a` (`github.com/bajor/unpolar-performance`): Ready immediately on Day 1. Qualifies `unpolar-performance` multi-repo report chains (`PERF-12`).
- `001` (`et/unpolar/unpolar-architecture`): Ready immediately on Day 1 inside this live orchestrator repo (`ADR-0067`); starts Group A (`001 -> 003 -> 005 -> 026c`) without waiting for Group P.
- `P01` (`et/unpolar/unpolar`): Depends on `P00` (`Done`) and requires the owner's explicit authorization to create `et/unpolar/unpolar` and sync `architecture.lock.json`.
- `066c` (`et/unpolar/unpolar-inference`): Ready on Day 1 in parallel with `P00`/`P00a`/`P01a`/`001`, and requires the owner's explicit authorization to create `et/unpolar/unpolar-inference`.

## Owner External Prerequisites

| Prerequisite | Needed by | Current verified state / action needed |
|---|---|---|
| `github.com/bajor/unpolar-inference-releases` | `066c`, `069`, `071`, `078`, `078b`, `071a` | Created (public); confirm `GH_TOKEN` / `gh` has `Contents: write` for `gh release create` |
| `et/unpolar/unpolar` & `et/unpolar/unpolar-inference` | `P01`, `066c` | Not yet created in `et/unpolar`; owner creates them or authorizes `entire repo create` |
| `github.com/bajor/skills` (`bajor/agents`) & `bajor/tools-configs` PRs #86/#91/#92 | `P00`, `P00a` | `bajor/skills` redirects to `bajor/agents` (`skills/create-verification-skill` present); PRs #86/#91/#92 exist in `bajor/tools-configs` |
| `github.com/bajor/buildkite-pipelines` | `011`, `steps.example.yml` | Exists with tags up to `v1.5.0` |
| Buildkite CLI / org / `device-lab` agent | `P01`, `017b`, `P15`, `P17` | Re-authenticate `bk` CLI (`401 invalid_grant`) and install `buildkite-agent` on the Mac before `017b` |
| Apple Developer Portal & App Store Connect | `018`, `031`, `P17`, `065` | `Apple Development` cert (`7ZDCLMP99X`) + paired `iPad Air M3 (iPad15,3)` present; register `app.unpolar.*` App IDs, platform App Groups (`group.app.unpolar.shared` iOS, `$(TeamIdentifierPrefix)app.unpolar.shared` macOS), `Apple Distribution` cert, and App Store Connect records before `018`/`P17` |
| Local `xcodebuild` / external volume check | `017`, `018` | Confirm `/Volumes/Vimap H3 t7` mount or `apple-dev` wrapper configuration before running `xcodebuild` |
| `github.com/bajor/unpolar` (`../unpolar`) | `061a`, `061b`, `062` | Exists; note local `../unpolar` checkout is currently on `demo-select-answers-to-see` (switch/branch from `main` cleanly) |

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --json` for live DAG state. Initial ready entry points (in README order):

1. **`P00`** — *Create the simplicity and reuse verification skill* (`github.com/bajor/skills`, card [P00](tasks/P00-simplicity-and-reuse-verification.md), inline spec [P00-bdd](tasks/P00-bdd-simplicity-and-reuse-verification.md))
2. **`P00a`** — *Migrate generic Apple skills from bajor/tools-configs into bajor/skills* (`github.com/bajor/skills`, card [P00a](tasks/P00a-migrate-generic-apple-skills.md))
3. **`P01a`** — *Hold each repository's performance reports in unpolar-performance* (`github.com/bajor/unpolar-performance`, card [P01a](tasks/P01a-performance-reports-for-every-repository.md), inline spec [P01a-bdd](tasks/P01a-bdd-performance-reports-for-every-repository.md))
4. **`001`** — *Define the executable R1 delivery contract* (`et/unpolar/unpolar-architecture`, card [001](tasks/001-r1-delivery-contract.md), inline spec [001-bdd](tasks/001-bdd-r1-delivery-contract.md))
5. **`066c`** — *Create the inference repository and its pipeline* (`et/unpolar/unpolar-inference`, card [066c](tasks/066c-inference-repository.md), inline spec [066c-bdd](tasks/066c-bdd-inference-repository.md); needs repo-creation authorization)

## Repository & Hardware Notes for Next Session

- **Live orchestrator policy (`ADR-0067`):** Never archive `et/unpolar/unpolar-architecture`. Group A (`001`–`005`, `026c`), ADRs, `HANDOFF.md`, and cross-repo orchestration stay here permanently; `et/unpolar/unpolar` pins commits in `architecture.lock.json` via `tools/repo sync-architecture`.
- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. For example, a sibling `../unpolar` directory pointing to `github.com/bajor/unpolar` is the **project website** repository (cards `061a`/`061b`), NOT the product monorepo `et/unpolar/unpolar`.
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)** over USB or local network for physical iOS/iPadOS verification. Do not run tests on an iPhone; stop and escalate if a card explicitly requires iPhone hardware evidence or if the iPad Air M3 is unavailable (iOS Simulator is allowed for screenshot layout checks in `P12`).
