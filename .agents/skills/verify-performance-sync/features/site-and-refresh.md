# Site validation and refresh-limits workflow

## Sub-features

- **Generated site freshness and unit tests:** runs `make check` inside
  `unpolar-performance` (`unittest`, `scripts/build.py --check`,
  `scripts/check_site.py ./site`).
- **Clean repository gate:** verifies `git status --porcelain` in
  `unpolar-performance` is empty so unpublished local edits are never treated as
  synced.
- **`refresh-limits` handoff:** directs the agent to update `src/`, `data/`
  (writing site prose per the `Editorial style` section of
  `unpolar-performance/AGENTS.md`), run `make build && make check`, commit, and
  push `main` in `unpolar-performance` whenever any upstream suite fails.

## How to get to it (user POV)

A pushed change to `unpolar-architecture` never leaves broken or unbuilt HTML on
GitHub Pages (`https://bajor.github.io/unpolar-performance/`), and local
uncommitted edits in `unpolar-performance` are caught before pushing.

## Driving it with `verify_performance_sync.py`

```sh
python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py site
```

## Gotchas

- **`make build` must precede `make check`:** editing `src/*.html` without
  rebuilding `site/` makes `scripts/build.py --check` fail immediately.
- **Updating `data/plan.json` requires `make pdf`:** `make check` verifies the
  SHA-256 of `src/plan-a4.pdf` against `src/plan-a4.html` (`AGENTS.md` in
  `unpolar-performance`), so rebuild the PDF with headless Chromium whenever
  `data/plan.json` changes.
- **Editorial style gate:** `scripts/check_site.py` enforces the summary-box
  word limit and narrative ID-density cap from the `Editorial style` section of
  `unpolar-performance/AGENTS.md`.
