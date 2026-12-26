# Links and budget parity

## Sub-features

- **GitHub architecture link validation:** extracts every
  `https://github.com/bajor/unpolar-architecture/blob/main/<relpath>` URL in
  `unpolar-performance/src/*.html`, verifies `<arch-root>/<relpath>` exists,
  and rejects legacy `https://entire.com/et/unpolar/` URLs (`ADR-0070`, `M04`).
- **Plan card path validation:** checks every card path in
  `unpolar-performance/data/plan.json` against `unpolar-architecture`.
- **YAML-to-HTML parity assertions:** parses
  `docs/specs/budgets.example.yaml`, `docs/specs/hardware-tcb.example.yaml`, and
  `docs/specs/engine-perf-matrix.example.yaml` with Ruby YAML and cross-checks
  R1 `storage_char_limit` (`1200`), `item_text_byte_cap` (`2400`),
  `questions_max_ios` (`3`), `questions_max_macos` (`9`), peak memory caps
  (`124`, `730`), model file caps (`572`, `858`), and `item_latency_p95_max_ms`
  (`5000`), plus R2 `ios-decision` `real_load_gate_mib` (`115`),
  `profile_cap_mib` (`124`), `jetsam_limit_mib` (`180`), `total_tcb_mib` (`44`),
  `product_reserve_mib` (`2`), measured TCB sum (`41.61`), `macos-decision`
  `total_tcb_mib` (`153.5`), `measured_iterations` (`N >= 20`), and
  `PhaseTimingsUs` against `src/*.html` (`silnik-r2.html`,
  `bezpieczenstwo-r2.html`) and `data/charts.json` (`arena-tcb-split`),
  rejecting known stale wording (`item_text_byte_cap: 1400`,
  `wartość finalna pozostaje null`, `unpolar_ffi_abi_version`).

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
