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

- **State:** `idle` (pre-implementation architecture review reconciled and merged at `02dbc5b`).
- **Completed R1 implementation cards:** `0` (`94` `Planned`, `94` `Merged` inline `-bdd` specs, `62` `Deferred` for R2+, `14` `Withdrawn`).
- **Pending architecture handoff notes:** none.

## Last Completed Ticket

None yet. No R1 implementation card has started.

## Unfinished Work / Partial Progress

None.

## Blockers / Owner Decisions Required Before First Implementation PRs

- `P00` (`github.com/bajor/skills`): Ready immediately on Day 1. No prerequisite cards; confirm `create-verification-skill` access and `github.com/bajor/skills` remote.
- `P01` (`et/unpolar/unpolar`): Depends on `P00` (`Done`) and requires the owner's explicit authorization to create `et/unpolar/unpolar` and import `unpolar-architecture` under `docs/architecture/`.
- `066c` (`et/unpolar/unpolar-inference`): Ready on Day 1 in parallel with `P00`/`P01`, but requires the owner's explicit authorization to create `et/unpolar/unpolar-inference`.

## Next Recommended Ticket(s)

Run `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --json` for live DAG state. Initial ready entry points:

1. **`P00`** — *Create the simplicity and reuse verification skill* (`github.com/bajor/skills`, card [P00](tasks/P00-simplicity-and-reuse-verification.md), inline spec [P00-bdd](tasks/P00-bdd-simplicity-and-reuse-verification.md))
2. **`066c`** — *Create the inference repository and its pipeline* (`et/unpolar/unpolar-inference`, card [066c](tasks/066c-inference-repository.md), inline spec [066c-bdd](tasks/066c-bdd-inference-repository.md); needs repo-creation authorization)

## Repository & Hardware Notes for Next Session

- **Relative repository discovery:** Always match target repositories by `git remote -v`, not directory name. For example, a sibling `../unpolar` directory pointing to `github.com/bajor/unpolar` is the **project website** repository (cards `061a`/`061b`), NOT the product monorepo `et/unpolar/unpolar`.
- **Physical mobile test device policy (`ADR-0065`):** Use **only iPad Air M3 (`iPad15,3`)** over USB or local network for physical iOS/iPadOS verification. Do not run tests on an iPhone; stop and escalate if a card explicitly requires iPhone hardware evidence or if the iPad Air M3 is unavailable.
