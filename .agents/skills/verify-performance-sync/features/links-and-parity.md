# Links and budget parity

## Sub-features

- **`entire.com` architecture link validation:** extracts every
  `https://github.com/bajor/unpolar-architecture/blob/main/<relpath>` (or
  transitional `https://entire.com/et/unpolar/unpolar-architecture/files/<relpath>`
  until card `M04` completes) URL in
  `unpolar-performance/src/*.html` and verifies `<arch-root>/<relpath>` exists.
- **Plan card path validation:** checks every card path in
  `unpolar-performance/data/plan.json` against `unpolar-architecture`.
- **YAML-to-HTML parity assertions:** parses
  `docs/specs/budgets.example.yaml` with Ruby YAML and cross-checks
  `storage_char_limit` (`1200`), `item_text_byte_cap` (`2400`),
  `questions_max_ios` (`3`), `questions_max_macos` (`9`), peak memory caps
  (`130`, `730`), model file caps (`600`, `900`), and `item_latency_p95_max_ms`
  (`5000`) against `src/*.html` and `data/charts.json`, rejecting known stale
  wording (`item_text_byte_cap: 1400`, `wartość finalna pozostaje null`).

## How to get to it (user POV)

An agent checking whether `unpolar-performance` drifted in file names, locked
storage bounds, question limits, or memory/latency numbers gets an immediate
mismatch list pointing to the exact HTML/JSON file.

## Driving it with `verify_performance_sync.py`

```sh
python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py links
python3 .agents/skills/verify-performance-sync/scripts/verify_performance_sync.py parity
```

## Gotchas

- **Thin spaces (`&#8239;`) in Polish numbers:** Polish pages render numbers like
  `1&#8239;200`, `2&#8239;400`, and `5&#8239;000`; parity checks accept plain,
  space, comma, and `&#8239;` forms.
- **Anchor-only renames vs. file renames:** `links` checks file existence inside
  `unpolar-architecture`; when renaming headings inside an existing file, run
  `verify-unpolar-architecture` and review changed headings during `refresh-limits`.
