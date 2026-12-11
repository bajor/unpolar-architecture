# Verification features: verify-performance-sync

Feature map for [`verify-performance-sync`](../SKILL.md). Each file describes one
cross-repository invariant between `github.com/bajor/unpolar-architecture` and
`github.com/bajor/unpolar-performance`.

## Feature index

| Feature | Command | Covers |
|---|---|---|
| [change-detection.md](change-detection.md) | `verify_performance_sync.py detect` | Detects performance-doc diffs since `data/meta.json` `source_commit` |
| [links-and-parity.md](links-and-parity.md) | `verify_performance_sync.py links` / `parity` | Validates GitHub architecture file links, `plan.json` paths, and `budgets.example.yaml` numbers |
| [site-and-refresh.md](site-and-refresh.md) | `verify_performance_sync.py site` | Runs `make check` in `unpolar-performance`, ensures clean git tree, guides `refresh-limits` |
