---
id: "066i"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["066c", "P01a"]
status: Planned
---
# 066i. Pre-push performance-sync verification skill (`verify-performance-sync`) for the inference repository

**[user requirement, 2026-12-10 UTC]** Every repository in the project besides
`unpolar-architecture` (already configured) and `unpolar-performance` itself
installs its own local `verify-performance-sync` verification skill and mandates
running it before every push in root `AGENTS.md`: whenever a commit or local
diff touches performance-related files, `github.com/bajor/unpolar-performance`
must be checked and updated if out of sync before pushing.

**[design choice]** Runs in `et/unpolar/unpolar-inference` right after `066c`
and `P01a`, alongside [066g](066g-inference-performance-report-skill.md). No
other R1 card waits on `066i`.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Inline test protocol](../bdd-follow-ups.md)
- [Task 066c](066c-inference-repository.md) and
  [Task 066g](066g-inference-performance-report-skill.md)
- [Task P01a](P01a-performance-reports-for-every-repository.md)
- [Application-specific skills](../../21-skills.md#215-application-specific-skills-monorepo-only)
- Orchestrator reference implementation:
  `unpolar-architecture/.agents/skills/verify-performance-sync/`

## Deliver

1. Create `.agents/skills/verify-performance-sync/` inside
   `et/unpolar/unpolar-inference` (following `create-verification-skill` with
   `SKILL.md` sections `Launch`, `Doctor`, `Drive`, `Evidence`, `Cleanup`,
   `Helpers`; 4-H2 `features/*.md`; and `scripts/verify_performance_sync.py`):
   - **Watched performance paths (`PERF_WATCHED_PATHS`):**
     `contract/profiles.yaml`, `contract/VERSION`, `Sources/**`, `bench/**`,
     `docs/measurements/**`, `Package.swift`, and llama.cpp pin / build flag
     definitions.
   - **Checks (`doctor`, `detect`, `links`, `parity`, `site`, `all`):**
     verifies the sibling `unpolar-performance` checkout (`../unpolar-performance`
     or `UNPOLAR_PERFORMANCE_REPO`), detects any committed or working-tree
     change in watched paths since the last synced record in
     `unpolar-performance` (`reports/metrics/unpolar-inference.csv` /
     `data/progress.json` for `O01`–`O15`), checks engine cap and optimization
     parity (`contract/profiles.yaml` bounds vs. `unpolar-performance` `src/`
     and `data/progress.json`), runs `make check` in `unpolar-performance`, and
     fails non-zero before push if out of sync, directing the agent to update
     `unpolar-performance` (`refresh-limits`, `data/progress.json`, `perf-report`
     where `PERF-12` applies) first.
2. Update root `AGENTS.md` in `et/unpolar/unpolar-inference` to mandate running
   `.agents/skills/verify-performance-sync/SKILL.md` before every push whenever
   any performance-related file changed, syncing `github.com/bajor/unpolar-performance`
   first when out of sync.

## Inline behavioral checks (`@task-066i`)

Implement directly inside `066i`'s PR using native tests (`pytest` / shell
fixtures, no external Gherkin runner):

- **B1.** Clean synced state with zero watched performance diffs exits `0`
  (`Overall: PASS (total_errors=0)`).
- **B2.** Seeded negative proof on disposable copies: an edit to
  `contract/profiles.yaml` or `docs/measurements/` with `unpolar-performance`
  unsynced exits non-zero (`FAIL`) naming the drift and required update steps.

## Stop conditions

Do not invent unmeasured numbers in `data/progress.json` or duplicate report
helpers from `unpolar-performance`.

## Acceptance

- A fresh session in `et/unpolar/unpolar-inference` discovers
  `verify-performance-sync` and enforces the mandatory pre-push rule in root
  `AGENTS.md`.
- Positive run (`PASS`) and disposable negative proof (`FAIL` on seeded
  `contract/profiles.yaml` drift) pass before merge.
