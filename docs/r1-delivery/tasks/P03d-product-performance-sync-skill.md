---
id: "P03d"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P03a", "P01a"]
status: Planned
---
# P03d. Pre-push performance-sync verification skill (`verify-performance-sync`) for the product repository

**[user requirement, 2026-12-10 UTC]** Every repository in the project besides
`unpolar-architecture` (already configured) and `unpolar-performance` itself
carries its own local `verify-performance-sync` verification skill and mandates
running it before every push in its root `AGENTS.md`: whenever a commit or
working-tree change touches performance-related files, the agent must verify
that `github.com/bajor/unpolar-performance` is in sync and update it before
pushing.

**[design choice]** Runs in `et/unpolar/unpolar` after `P03a` (skill immutability
and `verification_skills` registration under `POL-01`) and `P01a` (`unpolar-performance`
chains and format), matching [P03c](P03c-product-performance-report-skill.md). No
other R1 card waits on `P03d` (leaf verification enhancement).

## Read first

- [Agent protocol](../agent-protocol.md)
- [Inline test protocol](../bdd-follow-ups.md)
- [Task P01a](P01a-performance-reports-for-every-repository.md) and
  [Task P03a](P03a-verification-skill-immutability.md)
- [Application-specific skills](../../21-skills.md#215-application-specific-skills-monorepo-only)
- Orchestrator reference implementation:
  `unpolar-architecture/.agents/skills/verify-performance-sync/`

## Deliver

1. Create `.agents/skills/verify-performance-sync/` inside `et/unpolar/unpolar`
   (following `create-verification-skill` with `SKILL.md` sections `Launch`,
   `Doctor`, `Drive`, `Evidence`, `Cleanup`, `Helpers`; 4-H2 `features/*.md`;
   and `scripts/verify_performance_sync.py`):
   - **Watched performance paths (`PERF_WATCHED_PATHS`):** `perf/budgets.yaml`,
     `perf/memory-ledger.yaml`, `perf/bundled-models.lock.json`,
     `performance/measurements/`, `docs/architecture/29-*`,
     `docs/architecture/30-*`, `docs/architecture/33-*`,
     `docs/architecture/34-*`, `Package.resolved` (when the `DecisionKit` pin
     moves), and performance-sensitive Swift/TypeScript hot paths mapped by
     `modules.yaml`.
   - **Checks (`doctor`, `detect`, `links`, `parity`, `site`, `all`):**
     verifies the sibling `unpolar-performance` checkout (`../unpolar-performance`
     or `UNPOLAR_PERFORMANCE_REPO`), detects any uncommitted or un-synced change
     in watched performance paths relative to `unpolar-performance`'s latest
     synced `reports/metrics/unpolar.csv` / `data/meta.json`, checks budget and
     measurement citation parity against `perf/budgets.yaml`, runs `make check`
     in `unpolar-performance`, and fails non-zero before push if
     `unpolar-performance` is out of sync, instructing the agent to run
     `refresh-limits` (and `perf-report` where `PERF-12` applies), commit, and
     push `unpolar-performance` first.
2. Register `.agents/skills/verify-performance-sync/SKILL.md` in the protected
   `verification_skills` registry (`SKL-02`, protected by `POL-01` from `P03a`).
3. Update root `AGENTS.md` in `et/unpolar/unpolar` (`## Before you say you are
   done`) to require running `.agents/skills/verify-performance-sync/SKILL.md`
   before every push whenever any performance-related file changed, syncing
   `github.com/bajor/unpolar-performance` first when out of sync.

## Inline behavioral checks (`@task-P03d`)

Implement directly inside `P03d`'s PR using native tests (`pytest` / shell
fixtures, no external Gherkin runner):

- **B1.** Clean synced state with zero watched performance diffs returns exit `0`
  and `Overall: PASS (total_errors=0)`.
- **B2.** Seeded negative proof on disposable copies: an uncommitted or unpushed
  edit to `perf/budgets.yaml` (or stale `unpolar-performance`) makes
  `verify_performance_sync.py all` exit non-zero (`FAIL`) naming the unsynced
  file and required `refresh-limits` / `perf-report` action.
- **A1.** `.agents/skills/verify-performance-sync/SKILL.md` is registered in
  `verification_skills` (`SKL-02` / `POL-01`).

## Stop conditions

Do not embed a copy of `unpolar-performance`'s report helpers in `et/unpolar/unpolar`
and never overwrite `unpolar-architecture`'s own skill definition. Never use
`--no-verify` or ignore a `verify-performance-sync` failure when watched paths
changed.

## Acceptance

- A fresh session in `et/unpolar/unpolar` discovers `verify-performance-sync`
  and sees the mandatory pre-push rule in root `AGENTS.md`.
- Positive run (`PASS`) and disposable negative proof (`FAIL` on seeded
  `perf/budgets.yaml` drift) pass before merge.
