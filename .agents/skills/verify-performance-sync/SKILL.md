---
name: verify-performance-sync
description: Verify before pushing unpolar-architecture that github.com/bajor/unpolar-performance is synchronized with every performance-related architecture change, link, budget, and optimization step, and trigger refresh-limits when out of sync. Use before every push, PR, or Entire trail change in unpolar-architecture.
---

# Verify performance sync (`unpolar-performance`)

Mandatory pre-push verification skill for `et/unpolar/unpolar-architecture`.
Ensures that whenever a commit or working-tree edit touches performance limits,
budgets, measurements, experiments, ADRs, or optimization cards, the sibling
website repository `github.com/bajor/unpolar-performance` is updated via its
[`refresh-limits`](https://github.com/bajor/unpolar-performance/blob/main/.agents/skills/refresh-limits/SKILL.md)
skill and passes `make check` before pushing `unpolar-architecture`.

## Launch

Run from the root of `unpolar-architecture` (using sibling `../unpolar-performance`,
or override with `--perf-root <path>` / `UNPOLAR_PERFORMANCE_REPO`):

```sh
python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py all \
  --evidence-dir /tmp/verify-performance-sync-proof
```

On non-`main` branches (`HEAD != main`), passing `--branch-safe` (used by `.githooks/pre-push`
when pushing feature refs; pushes targeting `refs/heads/main` and checks on `main` run strictly
without `--branch-safe`):
- `doctor` verifies required tools, sibling checkout presence, and valid `data/meta.json` JSON.
- `site` always runs `make check`; on `main` it fails strictly on a dirty working tree or
  unpushed `unpolar-performance` commits, while on feature branches it warns on a dirty sibling
  tree (preventing parallel-session deadlocks) and logs `INFO` for unpushed perf commits.
- `detect` always validates `source_commit` ancestry (`source_commit..HEAD` + working tree)
  and defers watched-path sync until post-merge on `main`.
- `links` defers on feature branches because `AGENTS.md` forbids pinning unmerged branches in
  `unpolar-performance`, and runs strictly when pushing `main`.
- `parity` defers when `source_commit..HEAD` + working tree contains watched-path changes or
  ancestry errors, and runs in full otherwise — never forcing an unmerged branch SHA into
  `unpolar-performance`'s `data/meta.json`.
If `unpolar-architecture` is checked out as a git worktree outside the parent directory
holding `unpolar-performance`, default discovery resolves via `git rev-parse --git-common-dir`
(or override with `--perf-root` / `UNPOLAR_PERFORMANCE_REPO`).
Immediately after merging to `main`, run `refresh-limits` in `../unpolar-performance` and
re-run strict `verify_performance_sync.py all` (without `--branch-safe`) on `main`.

Individual checks: `doctor`, `detect`, `links`, `parity`, or `site`.

## Doctor

Verify Python 3, `ruby -ryaml`, `git`, `make`, the sibling
`unpolar-performance` checkout, and valid JSON in `data/meta.json`:

```sh
python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py doctor
```

Expected: `[doctor] OK (errors=0)`. If `../unpolar-performance` is missing,
clone `https://github.com/bajor/unpolar-performance` beside `unpolar-architecture`
or pass `--perf-root` before claiming sync.

## Drive

Follow the feature specs under [features/README.md](features/README.md):

1. **Detect changed performance docs since `meta.json`:**
   [features/change-detection.md](features/change-detection.md) ->
   `verify_performance_sync.py detect`
2. **Verify `entire.com` links, plan card paths, and budget parity:**
   [features/links-and-parity.md](features/links-and-parity.md) ->
   `verify_performance_sync.py links` and `verify_performance_sync.py parity`
3. **Verify `unpolar-performance` build, clean tree, and run `refresh-limits` if out of sync:**
   [features/site-and-refresh.md](features/site-and-refresh.md) ->
   `verify_performance_sync.py site`

**If `detect`, `links`, or `parity` fails:**

1. Open the sibling `unpolar-performance` checkout and run its
   `refresh-limits` skill (`git log --stat <source_commit>..HEAD -- docs` plus
   local diff).
2. Update `src/*.html`, `data/charts.json`, `data/plan.json` / `data/progress.json`
   (and run `make pdf` if `data/plan.json` changed), plus `data/meta.json`
   (`as_of` and `source_commit`).
3. Run `make build && make check`, commit, and `git push origin main` in
   `unpolar-performance`.
4. Re-run `verify_performance_sync.py all --evidence-dir /tmp/verify-performance-sync-proof`
   before pushing `unpolar-architecture`.

*Note on order when pushing non-performance changes only:* if no watched file
changed since `data/meta.json`'s `source_commit` (e.g., adding this skill or
non-performance backlog edits), `detect` passes with zero errors without
touching `unpolar-performance`.

## Evidence

Pass `--evidence-dir /tmp/verify-performance-sync-proof` to `all` after your
final edit. Recorded output and `<dir>/report.json` must show:

- `[doctor] OK (errors=0)`
- `[detect] OK (errors=0)`
- `[links] OK (errors=0)`
- `[parity] OK (errors=0)`
- `[site] OK (errors=0)`
- `Overall: PASS (total_errors=0)`

Record this output (or note if only non-performance paths changed) in the
Entire trail body or PR description.

## Cleanup

This skill performs read-only checks inside `unpolar-architecture`. If you ran
a disposable negative proof copy (e.g. under `/tmp/verify-perf-neg-*`), remove
only the temporary copies while preserving `/tmp/verify-performance-sync-proof`:

```sh
rm -rf /tmp/verify-perf-neg-arch /tmp/verify-perf-neg-perf
```

## Helpers

- [`scripts/verify_performance_sync.py`](scripts/verify_performance_sync.py):
  verifier supporting `doctor`, `detect`, `links`, `parity`, `site`, `all`.
- [`features/README.md`](features/README.md): index of all verified sync
  invariants.
