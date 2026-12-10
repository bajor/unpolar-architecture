# Performance change detection

## Sub-features

- **Ancestor check on `source_commit`:** reads `data/meta.json` in
  `unpolar-performance` and verifies that `source_commit` resolves and is an
  ancestor of current `HEAD` in `unpolar-architecture`.
- **Watched-path diff scan:** checks both committed changes
  (`git diff --name-only <source_commit>..HEAD`) and uncommitted working-tree
  modifications (`git status --porcelain`) against `PERF_WATCHED_PATHS`:
  `docs/29-device-performance.md`, `docs/30-inference-placement.md`,
  `docs/33-r1-experiments.md`, `docs/34-inference-optimization.md`,
  `docs/35-deterministic-inference.md`, `docs/measurements/`,
  `docs/specs/budgets.example.yaml`, `docs/specs/decision-profiles.example.yaml`,
  `docs/specs/memory-ledger.example.yaml`,
  `docs/18-risks-and-unknowns.md`, `docs/31-privacy-consent-and-legal-notices.md`,
  `docs/08-ml-architecture.md`, `docs/optimization-delivery/`, and `docs/adr/`.

## How to get to it (user POV)

Before pushing any change to `unpolar-architecture`, an agent or owner runs
`verify_performance_sync.py detect` to learn immediately whether performance
numbers, limits, experiments, or ADRs changed and whether
`unpolar-performance` must be synced first.

## Driving it with `verify_performance_sync.py`

```sh
python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py detect
```

Optional flags: `--arch-root <path>`, `--perf-root <path>`, `--branch-safe`.

- On feature branches (`HEAD != main`), `--branch-safe` (used by `.githooks/pre-push`)
  verifies `source_commit` resolves and is an ancestor of `HEAD` while deferring
  the watched-path sync error until merge to `main`, preventing unmerged branch
  SHAs from polluting public `unpolar-performance` `data/meta.json`.
- On `main` (and whenever `--branch-safe` is omitted), `detect` fails loudly if
  any watched path changed since `source_commit`.

## Gotchas

- **Circular SHA trap when adding new commits on non-perf files:** commit and
  sync `unpolar-performance` when `PERF_WATCHED_PATHS` changed; subsequent
  commits in `unpolar-architecture` that only touch skills or non-watched docs
  will not trip `detect` because `git diff <source_commit>..HEAD` filters by
  `PERF_WATCHED_PATHS`.
- **Shallow clones or unpushed `source_commit`:** if `source_commit` in
  `meta.json` is not an ancestor of `HEAD`, `detect` fails loudly so stale forks
  cannot slip past sync.
